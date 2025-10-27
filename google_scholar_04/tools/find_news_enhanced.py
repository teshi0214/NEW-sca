"""Enhanced tool to search Google News with advanced filtering options"""

import os
import requests
from typing import Optional, Literal, Union
from datetime import datetime, timedelta

def find_news_tool(
    query: str,
    num_results: int = 5,
    time_period: Optional[Literal["hour", "day", "week", "month", "year"]] = None,
    custom_date_range: Optional[dict] = None,
    sort_by: Optional[Literal["relevance", "date"]] = "relevance",
    language: str = "ja",
    region: Optional[str] = None,
    min_popularity: Optional[int] = None
) -> dict:
    """
    Performs an enhanced Google News search with advanced filtering options.

    Args:
        query: Search query string
        num_results: Number of results to return (default: 5, max: 20)
        time_period: Quick filter by time period
            - "hour": Past hour
            - "day": Past 24 hours
            - "week": Past week
            - "month": Past month
            - "year": Past year
            - None: All time (default)
        custom_date_range: Custom date range filter (overrides time_period if provided)
            Format: {"start": "YYYY-MM-DD", "end": "YYYY-MM-DD"}
            Example: {"start": "2024-01-01", "end": "2024-03-31"}
        sort_by: Sort results by
            - "relevance": Most relevant (default)
            - "date": Most recent
        language: Language code (default: "ja" for Japanese)
        region: Geographic region code for news filtering
            Examples: "jp" (Japan), "us" (USA), "uk" (UK), "au" (Australia)
            Default: "jp" when language is "ja"
        min_popularity: Minimum popularity threshold (1-100)
            Filter out articles below this popularity score
            Note: Popularity is estimated based on source reputation and engagement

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
    num_results = min(num_results, 20)

    # Set default region based on language
    if region is None:
        region = "jp" if language == "ja" else "us"

    base_url = "https://serpapi.com/search.json"
    params = {
        "engine": "google_news",
        "q": query,
        "api_key": SERPAPI_API_KEY,
        "num": num_results,
        "gl": region,  # Geographic location
        "hl": language,  # Language
    }

    # Handle custom date range (priority over time_period)
    if custom_date_range:
        try:
            start_date = datetime.strptime(custom_date_range["start"], "%Y-%m-%d")
            end_date = datetime.strptime(custom_date_range["end"], "%Y-%m-%d")
            
            # Google News uses 'after' and 'before' date format in query
            # Format: after:YYYY-MM-DD before:YYYY-MM-DD
            date_filter = f"after:{start_date.strftime('%Y-%m-%d')} before:{end_date.strftime('%Y-%m-%d')}"
            params["q"] = f"{query} {date_filter}"
            
        except (KeyError, ValueError) as e:
            return {
                "error": f"Invalid date range format: {str(e)}",
                "suggestion": "Use format: {'start': 'YYYY-MM-DD', 'end': 'YYYY-MM-DD'}",
                "success": False
            }
    # Add time period filter if no custom range
    elif time_period:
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
                
                # Calculate popularity score (based on source and position)
                # This is an estimation since Google News API doesn't provide explicit popularity
                popularity_score = _estimate_popularity(result, idx, len(search_results.get("news_results", [])))
                
                # Apply popularity filter if specified
                if min_popularity is not None and popularity_score < min_popularity:
                    continue
                
                article_info = {
                    "index": idx,
                    "title": result.get("title", "N/A"),
                    "link": result.get("link", "N/A"),
                    "source": source_name,
                    "date": date_str,
                    "snippet": snippet,
                    "thumbnail": thumbnail,
                    "popularity_score": popularity_score,
                }
                
                processed_articles.append(article_info)

        # Generate metadata
        date_filter_info = "custom range" if custom_date_range else (time_period or "all")
        
        metadata = {
            "query": query,
            "total_results": len(processed_articles),
            "time_period": date_filter_info,
            "custom_date_range": custom_date_range,
            "sort_by": sort_by,
            "language": language,
            "region": region,
            "min_popularity": min_popularity,
            "filtered_by_popularity": min_popularity is not None,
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


def _estimate_popularity(article: dict, position: int, total_results: int) -> int:
    """
    Estimate popularity score for a news article (1-100).
    
    Based on multiple factors:
    - Search result position (higher = more popular)
    - Source reputation (known sources get bonus)
    - Story highlights (featured stories get bonus)
    
    Args:
        article: Article dictionary from API
        position: Position in search results (1-based)
        total_results: Total number of results
        
    Returns:
        Popularity score (1-100)
    """
    # Base score from position (top results = higher score)
    position_score = max(0, 100 - (position - 1) * (100 / max(total_results, 1)))
    
    # Source reputation bonus
    source = article.get("source", {})
    source_name = source.get("name", "").lower() if isinstance(source, dict) else ""
    
    # Major news sources get a bonus
    major_sources = [
        "nhk", "asahi", "yomiuri", "mainichi", "nikkei", "kyodo", "jiji",
        "bbc", "cnn", "reuters", "ap", "bloomberg", "guardian", "nytimes"
    ]
    source_bonus = 15 if any(major in source_name for major in major_sources) else 0
    
    # Story highlights bonus (these appear at the top in Google News)
    highlight_bonus = 10 if article.get("highlight", False) else 0
    
    # Calculate final score
    final_score = min(100, int(position_score + source_bonus + highlight_bonus))
    
    return max(1, final_score)  # Ensure score is at least 1


def find_trending_news_tool(
    topic: Optional[str] = None,
    num_results: int = 5,
    region: Optional[str] = "jp"
) -> dict:
    """
    Find trending/popular news articles.
    
    Args:
        topic: Optional topic to filter trending news (e.g., "technology", "science")
        num_results: Number of results to return (default: 5, max: 20)
        region: Geographic region for trending news (default: "jp")
    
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
    num_results = min(num_results, 20)
    
    base_url = "https://serpapi.com/search.json"
    
    # Construct query for trending news
    query = f"{topic} trending" if topic else "trending"
    
    params = {
        "engine": "google_news",
        "q": query,
        "api_key": SERPAPI_API_KEY,
        "num": num_results,
        "gl": region,
        "hl": "ja" if region == "jp" else "en",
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
                popularity_score = _estimate_popularity(result, idx, len(search_results["news_results"]))
                
                article_info = {
                    "index": idx,
                    "title": result.get("title", "N/A"),
                    "link": result.get("link", "N/A"),
                    "source": result.get("source", {}).get("name", "N/A") if isinstance(result.get("source"), dict) else "N/A",
                    "date": result.get("date", "N/A"),
                    "snippet": result.get("snippet", "N/A"),
                    "popularity_score": popularity_score,
                }
                processed_articles.append(article_info)
        
        return {
            "articles": processed_articles,
            "metadata": {
                "query": query,
                "total_results": len(processed_articles),
                "trending": True,
                "time_period": "day",
                "region": region
            },
            "success": True
        }
    
    except Exception as e:
        return {
            "error": f"Error fetching trending news: {str(e)}",
            "success": False
        }


def find_news_by_region_tool(
    query: str,
    regions: list[str],
    num_results_per_region: int = 3,
    time_period: Optional[Literal["hour", "day", "week", "month"]] = "day"
) -> dict:
    """
    Search news across multiple regions and compare results.
    
    Args:
        query: Search query string
        regions: List of region codes (e.g., ["jp", "us", "uk"])
        num_results_per_region: Results per region (default: 3)
        time_period: Time filter (default: "day")
        
    Returns:
        Dictionary with results grouped by region
    """
    
    results_by_region = {}
    
    for region in regions:
        result = find_news_tool(
            query=query,
            num_results=num_results_per_region,
            time_period=time_period,
            region=region,
            language="en" if region != "jp" else "ja"
        )
        
        if result.get("success"):
            results_by_region[region] = result["articles"]
        else:
            results_by_region[region] = {"error": result.get("error", "Unknown error")}
    
    return {
        "results_by_region": results_by_region,
        "metadata": {
            "query": query,
            "regions": regions,
            "time_period": time_period,
            "num_results_per_region": num_results_per_region
        },
        "success": True
    }


# Example usage and documentation
if __name__ == "__main__":
    print("=== Google News Search Tool - Enhanced Edition ===\n")
    
    # Example 1: Basic search with time period
    print("Example 1: Recent AI news")
    result1 = find_news_tool(
        query="artificial intelligence",
        num_results=3,
        time_period="week"
    )
    print(f"Found {result1['metadata']['total_results']} articles\n")
    
    # Example 2: Custom date range search
    print("Example 2: News from Q1 2024")
    result2 = find_news_tool(
        query="climate change",
        num_results=5,
        custom_date_range={"start": "2024-01-01", "end": "2024-03-31"}
    )
    print(f"Found {result2['metadata']['total_results']} articles\n")
    
    # Example 3: High popularity filter
    print("Example 3: Popular tech news (popularity > 70)")
    result3 = find_news_tool(
        query="technology",
        num_results=10,
        time_period="day",
        min_popularity=70,
        sort_by="date"
    )
    print(f"Found {result3['metadata']['total_results']} high-popularity articles\n")
    
    # Example 4: Multi-region comparison
    print("Example 4: Compare news across regions")
    result4 = find_news_by_region_tool(
        query="cryptocurrency",
        regions=["jp", "us", "uk"],
        num_results_per_region=2
    )
    print(f"Searched {len(result4['metadata']['regions'])} regions\n")
    
    # Example 5: Trending news
    print("Example 5: Trending science news")
    result5 = find_trending_news_tool(
        topic="science",
        num_results=5,
        region="jp"
    )
    print(f"Found {result5['metadata']['total_results']} trending articles")
