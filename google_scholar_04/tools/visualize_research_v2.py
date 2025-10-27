"""Tool for creating REAL visualizations using matplotlib and networkx"""

from typing import List, Dict, Optional, Any
import os
import tempfile
from datetime import datetime

# Check for required libraries
try:
    import matplotlib
    matplotlib.use('Agg')  # Non-interactive backend
    import matplotlib.pyplot as plt
    MATPLOTLIB_AVAILABLE = True
except ImportError:
    MATPLOTLIB_AVAILABLE = False
    print("Warning: matplotlib not available")

try:
    import networkx as nx
    NETWORKX_AVAILABLE = True
except ImportError:
    NETWORKX_AVAILABLE = False
    print("Warning: networkx not available")

try:
    import seaborn as sns
    sns.set_theme(style="whitegrid")
    SEABORN_AVAILABLE = True
except ImportError:
    SEABORN_AVAILABLE = False


def visualize_research_tool_v2(
    data: List[Dict[str, Any]],
    viz_type: str,
    options: Optional[Dict[str, Any]] = None
) -> dict:
    """
    Creates REAL visualizations as image files.
    
    Args:
        data: List of articles or analysis results
        viz_type: Type of visualization
            - "citation_timeline": Citation counts over time
            - "author_network": Co-authorship network graph
            - "trend_analysis": Research trends over years
            - "impact_comparison": Compare papers by metrics
        options: Additional visualization options
    
    Returns:
        Dictionary containing image file path and description
    """
    
    if not MATPLOTLIB_AVAILABLE:
        return {
            "error": "matplotlib not installed. Run: pip install matplotlib",
            "success": False
        }
    
    options = options or {}
    
    try:
        if viz_type == "citation_timeline":
            return _create_citation_timeline_v2(data, options)
        
        elif viz_type == "author_network":
            return _create_author_network_v2(data, options)
        
        elif viz_type == "trend_analysis":
            return _create_trend_analysis_v2(data, options)
        
        elif viz_type == "impact_comparison":
            return _create_impact_comparison_v2(data, options)
        
        else:
            return {
                "error": f"Unknown viz_type: {viz_type}",
                "available_types": [
                    "citation_timeline",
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


def _create_citation_timeline_v2(data: List[Dict], options: Dict) -> dict:
    """Create timeline chart as PNG image"""
    
    # Extract data
    years = []
    citations = []
    titles = []
    
    for article in data:
        year = article.get("year")
        if year:
            years.append(int(year))
            citations.append(article.get("citation_count", 0))
            titles.append(article.get("title", "Unknown")[:30])
    
    if not years:
        return {"error": "No year data available", "success": False}
    
    # Sort by year
    sorted_data = sorted(zip(years, citations, titles), key=lambda x: x[0])
    years, citations, titles = zip(*sorted_data)
    
    # Create plot
    plt.figure(figsize=(12, 6))
    plt.plot(years, citations, marker='o', linewidth=2, markersize=8)
    
    plt.title('Citation Timeline', fontsize=16, fontweight='bold')
    plt.xlabel('Publication Year', fontsize=12)
    plt.ylabel('Citation Count', fontsize=12)
    plt.grid(True, alpha=0.3)
    
    # Save image
    filepath = _save_plot("citation_timeline")
    
    return {
        "viz_type": "citation_timeline",
        "image_path": filepath,
        "summary": f"Timeline with {len(years)} papers from {min(years)} to {max(years)}",
        "success": True
    }


def _create_author_network_v2(data: List[Dict], options: Dict) -> dict:
    """Create author co-authorship network graph as PNG image"""
    
    if not NETWORKX_AVAILABLE:
        return {
            "error": "networkx not installed. Run: pip install networkx",
            "success": False
        }
    
    # Build network
    G = nx.Graph()
    author_papers = {}
    
    for article in data:
        authors = article.get("author_names", [])
        
        # Add nodes
        for author in authors:
            if author not in author_papers:
                author_papers[author] = 0
            author_papers[author] += 1
            G.add_node(author, papers=author_papers[author])
        
        # Add edges (collaborations)
        for i, author1 in enumerate(authors):
            for author2 in authors[i+1:]:
                if G.has_edge(author1, author2):
                    G[author1][author2]['weight'] += 1
                else:
                    G.add_edge(author1, author2, weight=1)
    
    if len(G.nodes()) == 0:
        return {"error": "No author data available", "success": False}
    
    # Create visualization
    plt.figure(figsize=(14, 10))
    
    # Layout
    pos = nx.spring_layout(G, k=0.5, iterations=50)
    
    # Node sizes based on paper count
    node_sizes = [author_papers.get(node, 1) * 300 for node in G.nodes()]
    
    # Draw network
    nx.draw_networkx_nodes(G, pos, node_size=node_sizes, 
                          node_color='lightblue', alpha=0.7)
    nx.draw_networkx_edges(G, pos, alpha=0.3)
    nx.draw_networkx_labels(G, pos, font_size=8)
    
    plt.title('Author Co-authorship Network', fontsize=16, fontweight='bold')
    plt.axis('off')
    
    # Save image
    filepath = _save_plot("author_network")
    
    # Get top collaborators
    top_authors = sorted(author_papers.items(), key=lambda x: x[1], reverse=True)[:5]
    
    return {
        "viz_type": "author_network",
        "image_path": filepath,
        "summary": f"Network with {len(G.nodes())} authors and {len(G.edges())} collaborations",
        "top_collaborators": [
            {"author": author, "papers": count} for author, count in top_authors
        ],
        "success": True
    }


def _create_trend_analysis_v2(data: List[Dict], options: Dict) -> dict:
    """Create research trend chart as PNG image"""
    
    # Group by year
    year_data = {}
    for article in data:
        year = article.get("year")
        if year:
            year = int(year)
            if year not in year_data:
                year_data[year] = {"count": 0, "citations": 0}
            year_data[year]["count"] += 1
            year_data[year]["citations"] += article.get("citation_count", 0)
    
    if not year_data:
        return {"error": "No year data available", "success": False}
    
    years = sorted(year_data.keys())
    counts = [year_data[y]["count"] for y in years]
    avg_citations = [year_data[y]["citations"] / year_data[y]["count"] for y in years]
    
    # Create plot with dual y-axis
    fig, ax1 = plt.subplots(figsize=(12, 6))
    
    color = 'tab:blue'
    ax1.set_xlabel('Year', fontsize=12)
    ax1.set_ylabel('Number of Papers', color=color, fontsize=12)
    ax1.bar(years, counts, color=color, alpha=0.6)
    ax1.tick_params(axis='y', labelcolor=color)
    
    ax2 = ax1.twinx()
    color = 'tab:red'
    ax2.set_ylabel('Average Citations', color=color, fontsize=12)
    ax2.plot(years, avg_citations, color=color, marker='o', linewidth=2)
    ax2.tick_params(axis='y', labelcolor=color)
    
    plt.title('Research Trend Analysis', fontsize=16, fontweight='bold')
    fig.tight_layout()
    
    # Save image
    filepath = _save_plot("trend_analysis")
    
    return {
        "viz_type": "trend_analysis",
        "image_path": filepath,
        "summary": f"Trend analysis across {len(years)} years",
        "peak_year": max(year_data.items(), key=lambda x: x[1]["count"])[0],
        "success": True
    }


def _create_impact_comparison_v2(data: List[Dict], options: Dict) -> dict:
    """Create impact comparison bar chart as PNG image"""
    
    # Sort by citations
    sorted_papers = sorted(
        data,
        key=lambda x: x.get("citation_count", 0),
        reverse=True
    )[:10]
    
    titles = [p.get("title", "Unknown")[:40] + "..." for p in sorted_papers]
    citations = [p.get("citation_count", 0) for p in sorted_papers]
    
    # Create bar chart
    plt.figure(figsize=(12, 8))
    bars = plt.barh(range(len(titles)), citations)
    
    # Color bars by citation count
    colors = plt.cm.viridis([c/max(citations) for c in citations])
    for bar, color in zip(bars, colors):
        bar.set_color(color)
    
    plt.yticks(range(len(titles)), titles)
    plt.xlabel('Citation Count', fontsize=12)
    plt.title('Top Papers by Citation Impact', fontsize=16, fontweight='bold')
    plt.tight_layout()
    
    # Save image
    filepath = _save_plot("impact_comparison")
    
    return {
        "viz_type": "impact_comparison",
        "image_path": filepath,
        "summary": f"Top {len(sorted_papers)} papers by citations",
        "top_paper": {
            "title": sorted_papers[0].get("title"),
            "citations": sorted_papers[0].get("citation_count")
        },
        "success": True
    }


def _save_plot(name: str) -> str:
    """Save current matplotlib plot to file"""
    # Create temp directory if needed
    temp_dir = "/tmp/scholar_viz"
    os.makedirs(temp_dir, exist_ok=True)
    
    # Generate filename with timestamp
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filepath = os.path.join(temp_dir, f"{name}_{timestamp}.png")
    
    plt.savefig(filepath, dpi=150, bbox_inches='tight')
    plt.close()
    
    return filepath
