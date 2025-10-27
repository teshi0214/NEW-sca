"""Tool for creating visualizations: charts, graphs, and network diagrams"""

from typing import List, Dict, Optional, Any
import json

# Try to import v2 (image-based) implementation
try:
    from .visualize_research_v2 import visualize_research_tool_v2
    V2_AVAILABLE = True
except ImportError:
    V2_AVAILABLE = False

def visualize_research_tool(
    data: List[Dict[str, Any]],
    viz_type: str,
    options: Optional[Dict[str, Any]] = None
) -> dict:
    """
    Creates interactive visualizations for research data.
    
    Args:
        data: List of articles or analysis results
        viz_type: Type of visualization
            - "citation_timeline": Citation counts over time
            - "citation_network": Network graph of paper citations
            - "author_network": Co-authorship network
            - "trend_analysis": Research trends over years
            - "impact_comparison": Compare papers by metrics
        options: Additional visualization options
    
    Returns:
        Dictionary containing visualization data and HTML/JSON for rendering
    """
    
    # Prefer V2 (image-based) implementation
    if V2_AVAILABLE:
        try:
            result = visualize_research_tool_v2(data, viz_type, options)
            if result.get("success"):
                return result
        except Exception as e:
            print(f"V2 visualization failed, falling back to V1: {e}")
    
    # Fallback to V1 (JSON-based)
    options = options or {}
    
    try:
        if viz_type == "citation_timeline":
            return _create_citation_timeline(data, options)
        
        elif viz_type == "citation_network":
            return _create_citation_network(data, options)
        
        elif viz_type == "author_network":
            return _create_author_network(data, options)
        
        elif viz_type == "trend_analysis":
            return _create_trend_analysis(data, options)
        
        elif viz_type == "impact_comparison":
            return _create_impact_comparison(data, options)
        
        else:
            return {
                "error": f"Unknown viz_type: {viz_type}",
                "available_types": [
                    "citation_timeline",
                    "citation_network", 
                    "author_network",
                    "trend_analysis",
                    "impact_comparison"
                ],
                "success": False
            }
    
    except Exception as e:
        return {
            "error": f"Visualization error: {str(e)}",
            "success": False
        }


def _create_citation_timeline(data: List[Dict], options: Dict) -> dict:
    """
    Create timeline showing citation growth over years.
    
    Output: Plotly line chart
    """
    # Extract year and citation data
    timeline_data = []
    for article in data:
        year = article.get("year")
        citations = article.get("citation_count", 0)
        if year:
            timeline_data.append({
                "year": int(year),
                "citations": citations,
                "title": article.get("title", "Unknown")
            })
    
    # Sort by year
    timeline_data.sort(key=lambda x: x["year"])
    
    # Generate Plotly JSON
    plotly_data = {
        "data": [
            {
                "x": [item["year"] for item in timeline_data],
                "y": [item["citations"] for item in timeline_data],
                "type": "scatter",
                "mode": "lines+markers",
                "name": "Citations Over Time",
                "text": [item["title"][:50] + "..." for item in timeline_data],
                "hovertemplate": "<b>%{text}</b><br>Year: %{x}<br>Citations: %{y}<extra></extra>"
            }
        ],
        "layout": {
            "title": "Citation Timeline",
            "xaxis": {"title": "Publication Year"},
            "yaxis": {"title": "Citation Count"},
            "hovermode": "closest"
        }
    }
    
    return {
        "viz_type": "citation_timeline",
        "plotly_json": plotly_data,
        "summary": f"Analyzed {len(timeline_data)} papers from {timeline_data[0]['year'] if timeline_data else 'N/A'} to {timeline_data[-1]['year'] if timeline_data else 'N/A'}",
        "success": True
    }


def _create_citation_network(data: List[Dict], options: Dict) -> dict:
    """
    Create network graph showing citation relationships.
    
    Output: Network graph (nodes = papers, edges = citations)
    """
    # Build network structure
    nodes = []
    edges = []
    
    for idx, article in enumerate(data):
        nodes.append({
            "id": idx,
            "label": article.get("title", "Unknown")[:40] + "...",
            "citations": article.get("citation_count", 0),
            "year": article.get("year"),
            "size": min(article.get("citation_count", 100) / 100, 50)  # Scale node size
        })
    
    # Create edges based on citation relationships
    # (Simplified - in real implementation, would parse citation links)
    
    # Prepare network visualization data
    network_data = {
        "nodes": nodes,
        "edges": edges,
        "options": {
            "nodes": {
                "shape": "dot",
                "scaling": {
                    "min": 10,
                    "max": 50
                },
                "font": {"size": 12}
            },
            "edges": {
                "arrows": "to",
                "smooth": {"type": "continuous"}
            },
            "physics": {
                "enabled": True,
                "stabilization": {"iterations": 100}
            }
        }
    }
    
    return {
        "viz_type": "citation_network",
        "network_json": network_data,
        "summary": f"Network with {len(nodes)} papers",
        "format": "vis.js compatible",
        "success": True,
        "note": "Full citation link extraction requires PDF parsing"
    }


def _create_author_network(data: List[Dict], options: Dict) -> dict:
    """
    Create co-authorship network graph.
    
    Output: Network graph (nodes = authors, edges = collaborations)
    """
    # Extract all authors and their collaborations
    author_collaborations = {}
    
    for article in data:
        authors = article.get("author_names", [])
        for i, author1 in enumerate(authors):
            if author1 not in author_collaborations:
                author_collaborations[author1] = {
                    "collaborators": set(),
                    "papers": 0,
                    "total_citations": 0
                }
            
            author_collaborations[author1]["papers"] += 1
            author_collaborations[author1]["total_citations"] += article.get("citation_count", 0)
            
            # Add collaborators
            for author2 in authors[i+1:]:
                author_collaborations[author1]["collaborators"].add(author2)
    
    # Build network
    nodes = []
    edges = []
    author_to_id = {}
    
    for idx, (author, data) in enumerate(author_collaborations.items()):
        author_to_id[author] = idx
        nodes.append({
            "id": idx,
            "label": author,
            "papers": data["papers"],
            "citations": data["total_citations"],
            "size": min(data["papers"] * 10, 50)
        })
    
    # Create edges for collaborations
    processed_pairs = set()
    for author1, data in author_collaborations.items():
        for author2 in data["collaborators"]:
            pair = tuple(sorted([author1, author2]))
            if pair not in processed_pairs:
                processed_pairs.add(pair)
                edges.append({
                    "from": author_to_id[author1],
                    "to": author_to_id[author2],
                    "value": 1  # Can be weighted by number of co-authored papers
                })
    
    network_data = {
        "nodes": nodes,
        "edges": edges,
        "options": {
            "nodes": {
                "shape": "dot",
                "font": {"size": 14}
            },
            "edges": {
                "smooth": {"type": "continuous"}
            }
        }
    }
    
    # Convert sets to lists for JSON serialization
    top_collaborators_list = []
    for author, author_data in sorted(
        author_collaborations.items(),
        key=lambda x: len(x[1]["collaborators"]),
        reverse=True
    )[:5]:
        top_collaborators_list.append({
            "author": author,
            "papers": author_data["papers"],
            "citations": author_data["total_citations"],
            "collaborators": list(author_data["collaborators"])  # Convert set to list
        })
    
    return {
        "viz_type": "author_network",
        "network_json": network_data,
        "summary": f"Network with {len(nodes)} authors and {len(edges)} collaborations",
        "top_collaborators": top_collaborators_list,
        "success": True
    }


def _create_trend_analysis(data: List[Dict], options: Dict) -> dict:
    """
    Analyze research trends over time.
    
    Output: Multi-line chart showing trends
    """
    # Group papers by year
    year_data = {}
    for article in data:
        year = article.get("year")
        if year:
            year = int(year)
            if year not in year_data:
                year_data[year] = {
                    "count": 0,
                    "total_citations": 0,
                    "papers": []
                }
            year_data[year]["count"] += 1
            year_data[year]["total_citations"] += article.get("citation_count", 0)
            year_data[year]["papers"].append(article.get("title", "Unknown"))
    
    # Calculate trends
    years_sorted = sorted(year_data.keys())
    
    plotly_data = {
        "data": [
            {
                "x": years_sorted,
                "y": [year_data[y]["count"] for y in years_sorted],
                "type": "bar",
                "name": "Publications",
                "yaxis": "y"
            },
            {
                "x": years_sorted,
                "y": [year_data[y]["total_citations"] / year_data[y]["count"] 
                      for y in years_sorted],
                "type": "scatter",
                "mode": "lines+markers",
                "name": "Avg Citations",
                "yaxis": "y2"
            }
        ],
        "layout": {
            "title": "Research Trend Analysis",
            "xaxis": {"title": "Year"},
            "yaxis": {"title": "Number of Papers"},
            "yaxis2": {
                "title": "Average Citations",
                "overlaying": "y",
                "side": "right"
            }
        }
    }
    
    return {
        "viz_type": "trend_analysis",
        "plotly_json": plotly_data,
        "insights": {
            "peak_year": max(year_data.items(), key=lambda x: x[1]["count"])[0],
            "total_years": len(years_sorted),
            "growth_rate": _calculate_growth_rate(year_data)
        },
        "success": True
    }


def _create_impact_comparison(data: List[Dict], options: Dict) -> dict:
    """
    Compare papers by multiple impact metrics.
    
    Output: Radar chart or bar chart comparison
    """
    # Sort by citations
    sorted_papers = sorted(
        data,
        key=lambda x: x.get("citation_count", 0),
        reverse=True
    )[:10]  # Top 10
    
    plotly_data = {
        "data": [
            {
                "x": [p.get("title", "Unknown")[:30] + "..." for p in sorted_papers],
                "y": [p.get("citation_count", 0) for p in sorted_papers],
                "type": "bar",
                "marker": {
                    "color": [p.get("citation_count", 0) for p in sorted_papers],
                    "colorscale": "Viridis"
                },
                "text": [p.get("year") for p in sorted_papers],
                "hovertemplate": "<b>%{x}</b><br>Citations: %{y}<br>Year: %{text}<extra></extra>"
            }
        ],
        "layout": {
            "title": "Top Papers by Citation Impact",
            "xaxis": {"title": "Paper", "tickangle": -45},
            "yaxis": {"title": "Citation Count"},
            "margin": {"b": 150}
        }
    }
    
    return {
        "viz_type": "impact_comparison",
        "plotly_json": plotly_data,
        "top_papers": [
            {
                "title": p.get("title"),
                "citations": p.get("citation_count"),
                "year": p.get("year")
            }
            for p in sorted_papers
        ],
        "success": True
    }


def _calculate_growth_rate(year_data: Dict) -> float:
    """Calculate average year-over-year growth rate"""
    years = sorted(year_data.keys())
    if len(years) < 2:
        return 0.0
    
    growth_rates = []
    for i in range(1, len(years)):
        prev_count = year_data[years[i-1]]["count"]
        curr_count = year_data[years[i]]["count"]
        if prev_count > 0:
            growth = ((curr_count - prev_count) / prev_count) * 100
            growth_rates.append(growth)
    
    return round(sum(growth_rates) / len(growth_rates), 2) if growth_rates else 0.0
