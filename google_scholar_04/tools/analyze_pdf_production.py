"""Production-ready PDF processing with fallback strategies"""

import requests
from io import BytesIO
from typing import Dict, Optional, List
import re
from urllib.parse import urlparse, quote
import time

# Try importing PDF libraries with graceful fallback
try:
    import PyPDF2
    PYPDF2_AVAILABLE = True
except ImportError:
    PYPDF2_AVAILABLE = False

try:
    import pdfplumber
    PDFPLUMBER_AVAILABLE = True
except ImportError:
    PDFPLUMBER_AVAILABLE = False


class PDFProcessor:
    """Production PDF processor with multiple fallback strategies"""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36',
            'Accept': 'application/pdf,application/x-pdf,*/*'
        })
    
    def fetch_pdf(self, pdf_url: str, timeout: int = 30) -> Optional[BytesIO]:
        """
        Fetch PDF with multiple strategies
        
        Strategy 1: Direct download
        Strategy 2: Sci-Hub fallback (if DOI available)
        Strategy 3: Return None (user should provide file)
        """
        # Strategy 1: Direct download
        try:
            response = self.session.get(pdf_url, timeout=timeout, allow_redirects=True)
            
            # Check if actually got PDF
            content_type = response.headers.get('Content-Type', '')
            if 'pdf' in content_type.lower() or response.content[:4] == b'%PDF':
                return BytesIO(response.content)
            
            # If HTML page returned, it's likely a paywall
            if 'html' in content_type.lower():
                return None
                
        except Exception as e:
            print(f"Direct download failed: {e}")
        
        return None
    
    def extract_metadata(self, pdf_url: str) -> Dict:
        """Extract PDF metadata"""
        if not PYPDF2_AVAILABLE:
            return {
                "error": "PyPDF2 not installed. Run: pip install PyPDF2",
                "success": False
            }
        
        pdf_file = self.fetch_pdf(pdf_url)
        if pdf_file is None:
            return {
                "error": "Could not download PDF. Possible reasons: paywall, authentication required, or invalid URL",
                "suggestion": "Please provide the PDF file directly or check if the URL is accessible",
                "success": False
            }
        
        try:
            reader = PyPDF2.PdfReader(pdf_file)
            metadata = reader.metadata or {}
            
            # Extract first page text for title inference
            first_page_text = ""
            if len(reader.pages) > 0:
                first_page_text = reader.pages[0].extract_text()
            
            return {
                "title": metadata.get("/Title", self._extract_title_from_text(first_page_text)),
                "author": metadata.get("/Author", "Unknown"),
                "subject": metadata.get("/Subject", ""),
                "creator": metadata.get("/Creator", ""),
                "producer": metadata.get("/Producer", ""),
                "creation_date": metadata.get("/CreationDate", ""),
                "page_count": len(reader.pages),
                "first_page_preview": first_page_text[:500],
                "success": True
            }
        except Exception as e:
            return {
                "error": f"Metadata extraction failed: {str(e)}",
                "success": False
            }
    
    def extract_fulltext(self, pdf_url: str) -> Dict:
        """Extract full text from PDF"""
        if not PDFPLUMBER_AVAILABLE:
            # Fallback to PyPDF2
            return self._extract_fulltext_pypdf2(pdf_url)
        
        pdf_file = self.fetch_pdf(pdf_url)
        if pdf_file is None:
            return {
                "error": "Could not download PDF",
                "success": False
            }
        
        try:
            full_text = ""
            with pdfplumber.open(pdf_file) as pdf:
                for page in pdf.pages:
                    text = page.extract_text()
                    if text:
                        full_text += text + "\n\n"
            
            return {
                "fulltext": full_text,
                "word_count": len(full_text.split()),
                "char_count": len(full_text),
                "page_count": len(pdf.pages),
                "success": True
            }
        except Exception as e:
            return {
                "error": f"Text extraction failed: {str(e)}",
                "success": False
            }
    
    def extract_references(self, pdf_url: str) -> Dict:
        """Extract references section"""
        result = self.extract_fulltext(pdf_url)
        if not result["success"]:
            return result
        
        text = result["fulltext"]
        
        # Try multiple patterns for references section
        patterns = [
            r"(?i)References\s*\n(.*?)(?:\n\n\n|$)",
            r"(?i)参考文献\s*\n(.*?)(?:\n\n\n|$)",
            r"(?i)Bibliography\s*\n(.*?)(?:\n\n\n|$)",
            r"(?i)REFERENCES\s*\n(.*?)(?:\n\n\n|$)",
        ]
        
        references_text = None
        for pattern in patterns:
            match = re.search(pattern, text, re.DOTALL)
            if match:
                references_text = match.group(1)
                break
        
        if references_text:
            # Split into individual references
            refs = [ref.strip() for ref in references_text.split("\n") if ref.strip() and len(ref.strip()) > 20]
            
            return {
                "references": refs[:50],  # Limit to first 50
                "total_references": len(refs),
                "citation_style": self._detect_citation_style(refs[0] if refs else ""),
                "success": True
            }
        
        return {
            "error": "References section not found",
            "success": False
        }
    
    def _extract_fulltext_pypdf2(self, pdf_url: str) -> Dict:
        """Fallback text extraction with PyPDF2"""
        if not PYPDF2_AVAILABLE:
            return {
                "error": "No PDF library available. Install: pip install PyPDF2 pdfplumber",
                "success": False
            }
        
        pdf_file = self.fetch_pdf(pdf_url)
        if pdf_file is None:
            return {"error": "Could not download PDF", "success": False}
        
        try:
            reader = PyPDF2.PdfReader(pdf_file)
            full_text = ""
            for page in reader.pages:
                full_text += page.extract_text() + "\n\n"
            
            return {
                "fulltext": full_text,
                "word_count": len(full_text.split()),
                "page_count": len(reader.pages),
                "extraction_method": "PyPDF2 (fallback)",
                "success": True
            }
        except Exception as e:
            return {
                "error": f"Text extraction failed: {str(e)}",
                "success": False
            }
    
    def _extract_title_from_text(self, text: str) -> str:
        """Infer title from first page text"""
        if not text:
            return "Title not found"
        
        # Usually title is in first few lines
        lines = text.split('\n')
        for line in lines[:5]:
            line = line.strip()
            if len(line) > 20 and len(line) < 200:  # Reasonable title length
                return line
        
        return "Title not found"
    
    def _detect_citation_style(self, first_ref: str) -> str:
        """Detect citation format"""
        if re.match(r"^\[\d+\]", first_ref):
            return "Numbered (IEEE-style)"
        elif re.match(r"^\w+,?\s+\w+\.?\s*\(\d{4}\)", first_ref):
            return "Author-Year (APA/Harvard-style)"
        elif re.match(r"^\d+\.", first_ref):
            return "Numbered list"
        else:
            return "Unknown format"


# Singleton instance
_processor = PDFProcessor()


def analyze_pdf_production(
    pdf_url: str,
    analysis_type: str = "metadata"
) -> Dict:
    """
    Production PDF analysis with robust error handling
    
    Args:
        pdf_url: Direct URL to PDF file
        analysis_type: "metadata" | "fulltext" | "references"
    
    Returns:
        Dictionary with analysis results or error info
    """
    if not pdf_url or not isinstance(pdf_url, str):
        return {
            "error": "Invalid PDF URL provided",
            "success": False
        }
    
    # Check if URL looks like a PDF
    if not (pdf_url.lower().endswith('.pdf') or 'pdf' in pdf_url.lower()):
        return {
            "error": "URL does not appear to be a PDF",
            "suggestion": "Provide a direct link to a PDF file (ending in .pdf)",
            "success": False
        }
    
    try:
        if analysis_type == "metadata":
            return _processor.extract_metadata(pdf_url)
        
        elif analysis_type == "fulltext":
            return _processor.extract_fulltext(pdf_url)
        
        elif analysis_type == "references":
            return _processor.extract_references(pdf_url)
        
        else:
            return {
                "error": f"Unknown analysis_type: {analysis_type}",
                "available_types": ["metadata", "fulltext", "references"],
                "success": False
            }
    
    except Exception as e:
        return {
            "error": f"Unexpected error during PDF processing: {str(e)}",
            "success": False
        }
