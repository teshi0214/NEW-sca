"""Enhanced tool to search Google News with filtering options"""

import os
import requests
from typing import Optional, Literal
from datetime import datetime, timedelta

def find_news_tool(
    query: str,
    num_results: int = 5,
    time_period: Optional[Literal["hour", "day", "week", "month", "year"]] = None,
    sort_by: Optional[Literal["relevance", "date"]] = "relevance",
    language: str = "ja"
) -> dict:
    """
    Performs an enhanced Google News search with filtering options.

    Args:
        query: Search query string
        num_results: Number of results to return (default: 5, max: 10)
        time_period: Filter by time period
            - "hour": Past hour
            - "day": Past 24 hours
            - "week": Past week
            - "month": Past month
            - "year": Past year
            - None: All time (default)
        sort_by: Sort results by
            - "relevance": Most relevant (default)
            - "date": Most recent
        language: Language code (default: "ja" for Japanese)

    Returns:
        Dictionary containing:
        - articles: List of news articles with details
        - metadata: Search metadata and statistics
        - success: Boolean indicating success
    """

    # Get API key from environment variable
    SERPAPI_API_KEY = os.getenv("SERPAPI_API_KEY")
    
    if not SERPAPI_API_KEY:
        return {
            "error": "SERPAPI_API_KEY not found in environment variables.",
            "suggestion": "Please set SERPAPI_API_KEY in your .env file",
            "success": False
        }

    # Limit num_results
    num_results = min(num_results, 10)

    base_url = "https://serpapi.com/search.json"
    params = {
        "engine": "google_news",
        "q": query,
        "api_key": SERPAPI_API_KEY,
        "num": num_results,
        "gl": "jp",  # Geographic location: Japan
        "hl": language,  # Language
    }

    # Add time period filter
    if time_period:
        time_mapping = {
            "hour": "qdr:h",
            "day": "qdr:d",
            "week": "qdr:w",
            "month": "qdr:m",
            "year": "qdr:y"
        }
        params["tbs"] = time_mapping.get(time_period, "")

    # Add sort parameter
    if sort_by == "date":
        params["sort"] = "date"

    try:
        response = requests.get(base_url, params=params, timeout=10)
        response.raise_for_status()
        search_results = response.json()

        processed_articles = []
        
        if "news_results" in search_results:
            for idx, result in enumerate(search_results["news_results"], 1):
                # Extract date information
                date_str = result.get("date", "N/A")
                
                # Extract source information
                source = result.get("source", {})
                source_name = source.get("name", "N/A") if isinstance(source, dict) else "N/A"
                
                # Extract snippet/description
                snippet = result.get("snippet", "N/A")
                
                # Extract thumbnail if available
                thumbnail = result.get("thumbnail", "N/A")
                
                article_info = {
                    "index": idx,
                    "title": result.get("title", "N/A"),
                    "link": result.get("link", "N/A"),
                    "source": source_name,
                    "date": date_str,
                    "snippet": snippet,
                    "thumbnail": thumbnail,
                }
                
                processed_articles.append(article_info)

        # Generate metadata
        metadata = {
            "query": query,
            "total_results": len(processed_articles),
            "time_period": time_period or "all",
            "sort_by": sort_by,
            "language": language,
        }

        return {
            "articles": processed_articles,
            "metadata": metadata,
            "success": True
        }

    except requests.exceptions.RequestException as e:
        return {
            "error": f"Request error: {str(e)}",
            "success": False
        }
    except Exception as e:
        return {
            "error": f"Unexpected error: {str(e)}",
            "success": False
        }


def find_trending_news_tool(
    topic: Optional[str] = None,
    num_results: int = 5
) -> dict:
    """
    Find trending/popular news articles.
    
    Args:
        topic: Optional topic to filter trending news (e.g., "technology", "science")
        num_results: Number of results to return (default: 5, max: 10)
    
    Returns:
        Dictionary containing trending news articles
    """
    
    # Get API key from environment variable
    SERPAPI_API_KEY = os.getenv("SERPAPI_API_KEY")
    
    if not SERPAPI_API_KEY:
        return {
            "error": "SERPAPI_API_KEY not found in environment variables.",
            "success": False
        }
    
    # Limit num_results
    num_results = min(num_results, 10)
    
    base_url = "https://serpapi.com/search.json"
    
    # Construct query for trending news
    query = f"{topic} trending" if topic else "trending"
    
    params = {
        "engine": "google_news",
        "q": query,
        "api_key": SERPAPI_API_KEY,
        "num": num_results,
        "gl": "jp",
        "hl": "ja",
        "sort": "date",  # Most recent
        "tbs": "qdr:d",  # Past day
    }
    
    try:
        response = requests.get(base_url, params=params, timeout=10)
        response.raise_for_status()
        search_results = response.json()
        
        processed_articles = []
        
        if "news_results" in search_results:
            for idx, result in enumerate(search_results["news_results"], 1):
                article_info = {
                    "index": idx,
                    "title": result.get("title", "N/A"),
                    "link": result.get("link", "N/A"),
                    "source": result.get("source", {}).get("name", "N/A"),
                    "date": result.get("date", "N/A"),
                    "snippet": result.get("snippet", "N/A"),
                }
                processed_articles.append(article_info)
        
        return {
            "articles": processed_articles,
            "metadata": {
                "query": query,
                "total_results": len(processed_articles),
                "trending": True,
                "time_period": "day"
            },
            "success": True
        }
    
    except Exception as e:
        return {
            "error": f"Error fetching trending news: {str(e)}",
            "success": False
        }
