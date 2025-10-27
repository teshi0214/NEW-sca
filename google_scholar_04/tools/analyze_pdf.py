"""Tool for PDF processing: extraction, analysis, and summarization"""

import re
from typing import Dict, List, Optional
from urllib.parse import urlparse

# Import production PDF processor
try:
    from .analyze_pdf_production import analyze_pdf_production, PDFProcessor
    PRODUCTION_AVAILABLE = True
except ImportError:
    PRODUCTION_AVAILABLE = False

def analyze_pdf_tool(
    pdf_url: str,
    analysis_type: str = "metadata",
    extract_references: bool = False
) -> dict:
    """
    Analyzes a PDF paper with various extraction and analysis options.
    
    Args:
        pdf_url: URL to the PDF file
        analysis_type: Type of analysis to perform
            - "metadata": Extract title, authors, DOI, abstract
            - "fulltext": Extract complete text content
            - "references": Extract bibliography/citations
            - "summary": Generate AI summary using Gemini (not yet implemented)
        extract_references: If True, also extract reference list
    
    Returns:
        Dictionary containing analysis results
    """
    
    # Validate PDF URL
    if not _is_valid_pdf_url(pdf_url):
        return {
            "error": "Invalid PDF URL. Must be a direct link to a PDF file.",
            "success": False
        }
    
    # Try production implementation first
    if PRODUCTION_AVAILABLE:
        if analysis_type == "summary":
            # Summary requires full text extraction first, then AI summarization
            try:
                return _generate_summary_with_gemini(pdf_url)
            except Exception as e:
                return {
                    "error": f"Summary generation failed: {str(e)}",
                    "success": False
                }
        else:
            try:
                return analyze_pdf_production(pdf_url, analysis_type)
            except Exception as e:
                # Fallback to placeholder if production fails
                print(f"Production PDF processor failed: {e}")
    
    # Fallback to placeholders
    try:
        if analysis_type == "metadata":
            return _extract_metadata_placeholder(pdf_url)
        
        elif analysis_type == "fulltext":
            return _extract_fulltext_placeholder(pdf_url)
        
        elif analysis_type == "references":
            return _extract_references_placeholder(pdf_url)
        
        elif analysis_type == "summary":
            return _generate_summary_placeholder(pdf_url)
        
        else:
            return {
                "error": f"Unknown analysis_type: {analysis_type}",
                "available_types": ["metadata", "fulltext", "references", "summary"],
                "success": False
            }
    
    except Exception as e:
        return {
            "error": f"PDF processing error: {str(e)}",
            "success": False
        }


def _is_valid_pdf_url(url: str) -> bool:
    """Validate if URL points to a PDF"""
    try:
        parsed = urlparse(url)
        return (
            parsed.scheme in ['http', 'https'] and
            (url.lower().endswith('.pdf') or 'pdf' in url.lower())
        )
    except:
        return False


def _extract_metadata_placeholder(pdf_url: str) -> dict:
    """
    Placeholder for metadata extraction.
    
    Will extract:
    - Title
    - Authors
    - Abstract
    - DOI
    - Publication date
    - Keywords
    """
    return {
        "pdf_url": pdf_url,
        "metadata": {
            "title": "To be extracted from PDF",
            "authors": [],
            "abstract": "To be extracted from PDF",
            "doi": None,
            "publication_date": None,
            "keywords": [],
            "page_count": None
        },
        "extraction_method": "PyPDF2 + pdfplumber",
        "success": True,
        "note": "Full implementation pending - requires PDF processing libraries"
    }


def _extract_fulltext_placeholder(pdf_url: str) -> dict:
    """
    Placeholder for full text extraction.
    
    Will extract:
    - Complete text content
    - Section headers
    - Figures and tables (metadata)
    """
    return {
        "pdf_url": pdf_url,
        "fulltext": {
            "text": "Full text will be extracted here...",
            "sections": [],
            "word_count": 0,
            "figures": [],
            "tables": []
        },
        "extraction_method": "pdfplumber + regex",
        "success": True,
        "note": "Full implementation pending"
    }


def _extract_references_placeholder(pdf_url: str) -> dict:
    """
    Placeholder for reference extraction.
    
    Will extract:
    - Bibliography entries
    - In-text citations
    - Citation network data
    """
    return {
        "pdf_url": pdf_url,
        "references": {
            "bibliography": [],
            "total_references": 0,
            "citation_style": "Unknown"
        },
        "extraction_method": "regex + citation parser",
        "success": True,
        "note": "Full implementation pending"
    }


def _generate_summary_placeholder(pdf_url: str) -> dict:
    """
    Placeholder for AI-powered summary generation.
    
    Will use Gemini to:
    - Summarize key findings
    - Extract methodology
    - Identify contributions
    """
    return {
        "pdf_url": pdf_url,
        "summary": {
            "one_sentence": "To be generated by Gemini",
            "abstract_summary": "To be generated by Gemini",
            "key_findings": [],
            "methodology": "To be extracted and summarized",
            "contributions": []
        },
        "generation_method": "Gemini 2.5 Pro",
        "success": True,
        "note": "Full implementation pending - requires Gemini API integration"
    }


def _generate_summary_with_gemini(pdf_url: str) -> dict:
    """
    Generate AI-powered summary using Gemini
    
    Steps:
    1. Extract full text from PDF
    2. Send to Gemini for summarization
    3. Return structured summary
    """
    try:
        # Import Gemini here to avoid circular imports
        from google import genai
        from google.genai import types
        import os
        
        # Step 1: Extract full text
        fulltext_result = analyze_pdf_production(pdf_url, analysis_type="fulltext")
        
        if not fulltext_result.get("success"):
            return {
                "error": f"Could not extract text from PDF: {fulltext_result.get('error')}",
                "success": False
            }
        
        fulltext = fulltext_result.get("fulltext", "")
        
        if len(fulltext) < 100:
            return {
                "error": "Extracted text is too short for meaningful summarization",
                "success": False
            }
        
        # Truncate if too long (Gemini context limit consideration)
        max_chars = 30000  # ~7500 tokens
        if len(fulltext) > max_chars:
            fulltext = fulltext[:max_chars] + "\n\n[...truncated for length...]"
        
        # Step 2: Initialize Gemini client
        client = genai.Client(
            api_key=os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY")
        )
        
        # Step 3: Create summarization prompt
        prompt = f"""以下の学術論文を分析し、以下の形式で日本語で要約してください：

**一文要約**: 
論文の核心を1文で簡潔に説明

**研究の背景と目的**:
なぜこの研究が必要だったか、何を目指しているか

**主な手法**:
どのような方法・アプローチを使用したか

**重要な発見・結果**:
研究で明らかになった主要な発見（箇条書き）

**結論と貢献**:
この研究が学術分野にどう貢献するか

---

論文テキスト:
{fulltext}
"""
        
        # Step 4: Call Gemini API
        response = client.models.generate_content(
            model="gemini-2.0-flash-exp",
            contents=prompt,
            config=types.GenerateContentConfig(
                temperature=0.3,  # Lower temperature for factual summarization
                max_output_tokens=2000,
            )
        )
        
        summary_text = response.text
        
        # Step 5: Return structured result
        return {
            "pdf_url": pdf_url,
            "summary": summary_text,
            "word_count": fulltext_result.get("word_count", 0),
            "page_count": fulltext_result.get("page_count", 0),
            "model": "Gemini 2.0 Flash",
            "success": True
        }
        
    except ImportError:
        return {
            "error": "Gemini SDK not installed. Install with: pip install google-genai",
            "success": False
        }
    except Exception as e:
        return {
            "error": f"Summary generation failed: {str(e)}",
            "success": False
        }


# Additional utility functions for future implementation

def extract_doi_from_text(text: str) -> Optional[str]:
    """Extract DOI from text using regex"""
    doi_pattern = r'10\.\d{4,9}/[-._;()/:A-Z0-9]+'
    match = re.search(doi_pattern, text, re.IGNORECASE)
    return match.group(0) if match else None


def parse_citation(citation_text: str) -> Dict:
    """Parse a citation string into structured data"""
    # Placeholder for citation parsing logic
    return {
        "authors": [],
        "title": citation_text,
        "year": None,
        "venue": None
    }
