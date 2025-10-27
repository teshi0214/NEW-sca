"""Tool to search Google Scholar for papers on a given topic with enhanced interactivity"""

import requests
from typing import Optional
import os

def find_papers_tool(query: str, num_results: int = 5, year_from: Optional[int] = 2000) -> dict:
    """
    Performs an enhanced Google Scholar search with interactive follow-up suggestions.
    
    Args:
        query: Search query for papers
        num_results: Number of results to return (default: 5, max: 20)
        year_from: Filter papers from this year onwards (default: 2000)
    
    Returns:
        Dictionary containing:
        - articles: List of paper details
        - metadata: Search metadata and statistics
        - suggestions: Interactive follow-up suggestions
    """

    # Get API key from environment variable
    SERPAPI_API_KEY = os.getenv("SERPAPI_API_KEY")

    if not SERPAPI_API_KEY:
        return {
            "error": "SERPAPI_API_KEY not found in environment variables.",
            "suggestion": "Please set SERPAPI_API_KEY in your .env file",
            "success": False
        }

    # Limit num_results to reasonable maximum
    num_results = min(num_results, 20)

    base_url = "https://serpapi.com/search.json"
    params = {
        "engine": "google_scholar",
        "q": query,
        "api_key": SERPAPI_API_KEY,
        "as_ylo": year_from,
        "num": num_results,
    }

    try:
        response = requests.get(base_url, params=params, timeout=10)
        response.raise_for_status()
        search_results = response.json()

        processed_articles = []
        total_citations = 0
        unique_authors = set()
        years = []
        
        if "organic_results" in search_results:
            for idx, result in enumerate(search_results["organic_results"], 1):
                author_names, author_ids = [], []
                pub = result.get("publication_info", {})
                
                # Extract author information
                if isinstance(pub, dict):
                    if "authors" in pub:
                        for author in pub["authors"]:
                            name = author.get("name", "N/A")
                            author_names.append(name)
                            author_ids.append(author.get("author_id", "N/A"))
                            if name != "N/A":
                                unique_authors.add(name)
                    elif "summary" in pub:
                        author_names.append(pub.get("summary", "N/A"))
                
                # Extract citation count
                inline_links = result.get("inline_links", {})
                cited_by = inline_links.get("cited_by", {})
                citation_count = cited_by.get("total", 0)
                total_citations += citation_count
                
                # Extract year
                year = pub.get("year") if isinstance(pub, dict) else None
                if year:
                    years.append(int(year))
                
                # Extract related papers link for "similar articles" feature
                related_link = inline_links.get("related_pages_link")
                
                # Extract PDF link if available
                pdf_link = None
                resources = result.get("resources", [])
                for resource in resources:
                    if resource.get("file_format") == "PDF":
                        pdf_link = resource.get("link")
                        break
                
                article_data = {
                    "index": idx,  # For easy reference: "論文1について教えて"
                    "title": result.get("title", "N/A"),
                    "link": result.get("link", "N/A"),
                    "pdf_link": pdf_link,  # PDF link if available
                    "snippet": result.get("snippet", "N/A"),
                    "author_names": author_names,
                    "author_ids": author_ids,
                    "citation_count": citation_count,
                    "year": year,
                    "related_link": related_link,  # For finding similar papers
                }
                
                processed_articles.append(article_data)

        # Generate metadata and statistics
        metadata = {
            "query": query,
            "total_results": len(processed_articles),
            "total_citations": total_citations,
            "unique_authors_count": len(unique_authors),
            "year_range": f"{min(years)}-{max(years)}" if years else "N/A",
            "avg_citations": round(total_citations / len(processed_articles), 1) if processed_articles else 0,
        }
        
        # Generate intelligent follow-up suggestions based on results
        suggestions = []
        
        if processed_articles:
            # Suggest exploring highly cited papers
            highly_cited = [a for a in processed_articles if a["citation_count"] > 100]
            if highly_cited:
                suggestions.append({
                    "action": "explore_highly_cited",
                    "description": f"この中で引用数が100以上の論文が{len(highly_cited)}件あります。詳しく見ますか？",
                    "command_hint": "「最も引用されている論文を教えて」"
                })
            
            # Suggest author exploration
            if len(unique_authors) > 0:
                top_authors = list(unique_authors)[:3]
                suggestions.append({
                    "action": "explore_authors",
                    "description": f"この分野の主要な著者: {', '.join(top_authors)}",
                    "command_hint": f"「{top_authors[0]}の他の研究を見せて」"
                })
            
            # Suggest finding related papers
            if any(a.get("related_link") for a in processed_articles):
                suggestions.append({
                    "action": "find_related",
                    "description": "関連論文を探すこともできます",
                    "command_hint": "「論文1に関連する研究を見せて」"
                })
            
            # Suggest news search
            suggestions.append({
                "action": "search_news",
                "description": "この研究テーマの最新ニュースを探す",
                "command_hint": f"「{query}の最新ニュースは？」"
            })
            
            # Suggest filtering by year
            if years and (max(years) - min(years)) > 5:
                suggestions.append({
                    "action": "filter_by_year",
                    "description": f"年代でフィルタリング可能（{min(years)}-{max(years)}）",
                    "command_hint": "「2020年以降の論文だけ見せて」"
                })

        return {
            "articles": processed_articles,
            "metadata": metadata,
            "suggestions": suggestions,
            "success": True
        }

    except requests.exceptions.RequestException as e:
        return {"error": f"Request error: {e}", "success": False}
    except Exception as e:
        return {"error": f"Unexpected error: {e}", "success": False}
