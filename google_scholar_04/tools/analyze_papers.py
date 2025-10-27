"""Interactive analysis tool for previously found papers"""

from typing import List, Dict, Optional, Any

def analyze_papers_tool(
    articles: List[Dict[str, Any]],
    analysis_type: str,
    filters: Optional[Dict[str, Any]] = None
) -> dict:
    """
    Analyzes previously retrieved papers with various interactive options.
    
    Args:
        articles: List of articles from previous search
        analysis_type: Type of analysis to perform
            - "highly_cited": Filter papers with high citation counts
            - "recent": Filter papers from recent years
            - "by_author": Filter papers by specific author
            - "summary": Generate summary statistics
            - "compare": Compare multiple papers
        filters: Additional filters (e.g., min_citations, year_from, author_name)
    
    Returns:
        Dictionary with analysis results and follow-up suggestions
    """
    
    if not articles:
        return {
            "error": "No articles provided for analysis",
            "success": False
        }
    
    filters = filters or {}
    results = []
    
    if analysis_type == "highly_cited":
        min_citations = filters.get("min_citations", 100)
        results = [
            a for a in articles 
            if a.get("citation_count", 0) >= min_citations
        ]
        results.sort(key=lambda x: x.get("citation_count", 0), reverse=True)
        
        return {
            "filtered_articles": results,
            "summary": f"{len(results)}件の高被引用論文を発見（{min_citations}回以上）",
            "avg_citations": sum(a.get("citation_count", 0) for a in results) / len(results) if results else 0,
            "suggestions": [
                "これらの論文の著者を調べる",
                "関連する最新研究を探す"
            ],
            "success": True
        }
    
    elif analysis_type == "recent":
        year_from = filters.get("year_from", 2020)
        results = [
            a for a in articles 
            if a.get("year") and int(a["year"]) >= year_from
        ]
        results.sort(key=lambda x: x.get("year", 0), reverse=True)
        
        return {
            "filtered_articles": results,
            "summary": f"{year_from}年以降の論文: {len(results)}件",
            "year_distribution": _count_by_year(results),
            "suggestions": [
                "最新の論文の著者を調べる",
                "トレンドの変化を分析する"
            ],
            "success": True
        }
    
    elif analysis_type == "by_author":
        author_name = filters.get("author_name", "")
        if not author_name:
            return {
                "error": "author_name filter required for by_author analysis",
                "success": False
            }
        
        results = [
            a for a in articles
            if any(author_name.lower() in name.lower() for name in a.get("author_names", []))
        ]
        
        return {
            "filtered_articles": results,
            "summary": f"{author_name}の論文: {len(results)}件",
            "suggestions": [
                f"{author_name}の詳細情報を取得する",
                "共著者ネットワークを調べる"
            ],
            "success": True
        }
    
    elif analysis_type == "summary":
        total_citations = sum(a.get("citation_count", 0) for a in articles)
        years = [a["year"] for a in articles if a.get("year")]
        
        # Find top cited paper
        top_paper = max(articles, key=lambda x: x.get("citation_count", 0))
        
        # Count unique authors
        all_authors = set()
        for a in articles:
            all_authors.update(a.get("author_names", []))
        
        return {
            "summary_stats": {
                "total_papers": len(articles),
                "total_citations": total_citations,
                "avg_citations_per_paper": round(total_citations / len(articles), 1),
                "year_range": f"{min(years)}-{max(years)}" if years else "N/A",
                "unique_authors": len(all_authors),
                "most_cited_paper": {
                    "title": top_paper.get("title"),
                    "citations": top_paper.get("citation_count"),
                    "year": top_paper.get("year")
                }
            },
            "suggestions": [
                "最も引用されている論文を詳しく見る",
                "年代別のトレンドを分析する",
                "主要な著者を調べる"
            ],
            "success": True
        }
    
    elif analysis_type == "compare":
        indices = filters.get("indices", [])
        if not indices or len(indices) < 2:
            return {
                "error": "At least 2 paper indices required for comparison",
                "success": False
            }
        
        papers_to_compare = [a for a in articles if a.get("index") in indices]
        
        if len(papers_to_compare) < 2:
            return {
                "error": "Could not find specified papers for comparison",
                "success": False
            }
        
        comparison = []
        for paper in papers_to_compare:
            comparison.append({
                "index": paper.get("index"),
                "title": paper.get("title"),
                "year": paper.get("year"),
                "citations": paper.get("citation_count"),
                "authors": paper.get("author_names"),
            })
        
        return {
            "comparison": comparison,
            "summary": f"{len(comparison)}件の論文を比較",
            "insights": _generate_comparison_insights(comparison),
            "suggestions": [
                "引用数の多い論文の著者を調べる",
                "これらの論文の関連研究を探す"
            ],
            "success": True
        }
    
    else:
        return {
            "error": f"Unknown analysis_type: {analysis_type}",
            "available_types": ["highly_cited", "recent", "by_author", "summary", "compare"],
            "success": False
        }


def _count_by_year(articles: List[Dict[str, Any]]) -> Dict[int, int]:
    """Count articles by publication year"""
    year_counts = {}
    for article in articles:
        year = article.get("year")
        if year:
            year_counts[year] = year_counts.get(year, 0) + 1
    return dict(sorted(year_counts.items()))


def _generate_comparison_insights(papers: List[Dict[str, Any]]) -> List[str]:
    """Generate insights from paper comparison"""
    insights = []
    
    # Citation comparison
    citations = [p.get("citations", 0) for p in papers]
    max_cited = max(citations)
    min_cited = min(citations)
    
    if max_cited > min_cited * 2:
        insights.append(f"引用数に大きな差があります（最大: {max_cited}回、最小: {min_cited}回）")
    
    # Year comparison
    years = [p.get("year") for p in papers if p.get("year")]
    if years:
        year_span = max(years) - min(years)
        if year_span > 5:
            insights.append(f"{year_span}年の時間的ギャップがあります")
    
    # Author overlap
    all_author_sets = [set(p.get("authors", [])) for p in papers]
    if len(all_author_sets) >= 2:
        common_authors = set.intersection(*all_author_sets)
        if common_authors:
            insights.append(f"共通著者: {', '.join(common_authors)}")
    
    return insights if insights else ["特筆すべき違いは見つかりませんでした"]
