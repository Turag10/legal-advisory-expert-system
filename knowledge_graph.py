"""
Knowledge Graph & Semantic Network Module.
Uses NetworkX to model legal concepts and relationships from SQLite,
and renders interactive Plotly + static Matplotlib visualizations in the
cyber-legal obsidian & neon-cyan theme.
"""

from typing import Any, Dict, List
import io
import matplotlib.pyplot as plt
import networkx as nx
import plotly.graph_objects as go


NODE_COLOR_MAP = {
    "Entity": "#67E8F9",        # Bright Aqua Cyan
    "Object": "#A5B4FC",        # Luminous Periwinkle
    "LegalConcept": "#22D3EE",  # Vivid Cyan
    "Evidence": "#6EE7B7",      # Bright Mint
    "Issue": "#F9A8D4",         # Bright Rose
    "Action": "#FDE047",        # Bright Gold
    "Institution": "#93C5FD",   # Sky Blue
    "Legislation": "#C4B5FD",   # Bright Lavender
}


def build_semantic_graph(relations: List[Dict[str, Any]]) -> nx.DiGraph:
    """Construct a directed NetworkX graph from semantic_relations rows."""
    G = nx.DiGraph()
    for rel in relations:
        src = rel["source"]
        tgt = rel["target"]
        G.add_node(src, node_type=rel.get("source_type", "LegalConcept"))
        G.add_node(tgt, node_type=rel.get("target_type", "LegalConcept"))
        G.add_edge(src, tgt, label=rel["relation"])
    return G


def render_plotly_knowledge_graph(
    relations: List[Dict[str, Any]], highlight_nodes: List[str] = None
) -> go.Figure:
    """Create an interactive Plotly semantic network figure with a glowing dark-HUD aesthetic."""
    G = build_semantic_graph(relations)
    if len(G.nodes) == 0:
        return go.Figure()

    pos = nx.spring_layout(G, k=1.35, iterations=80, seed=42)
    highlight_set = set(highlight_nodes or [])

    edge_x, edge_y = [], []
    edge_label_x, edge_label_y, edge_labels = [], [], []

    for u, v, data in G.edges(data=True):
        x0, y0 = pos[u]
        x1, y1 = pos[v]
        edge_x.extend([x0, x1, None])
        edge_y.extend([y0, y1, None])
        edge_label_x.append((x0 + x1) / 2)
        edge_label_y.append((y0 + y1) / 2)
        edge_labels.append(data.get("label", ""))

    # Glowing edge lines
    edge_trace = go.Scatter(
        x=edge_x,
        y=edge_y,
        line=dict(width=1.8, color="rgba(103, 232, 249, 0.6)"),
        hoverinfo="none",
        mode="lines",
    )

    # Edge relationship labels
    edge_text_trace = go.Scatter(
        x=edge_label_x,
        y=edge_label_y,
        mode="text",
        text=edge_labels,
        textfont=dict(size=9.5, color="#BAE6FD", family="JetBrains Mono, monospace"),
        hoverinfo="none",
    )

    node_x, node_y, node_text, node_hover, node_colors, node_sizes = [], [], [], [], [], []
    for node, attrs in G.nodes(data=True):
        x, y = pos[node]
        node_x.append(x)
        node_y.append(y)
        ntype = attrs.get("node_type", "LegalConcept")
        deg = G.degree(node)
        is_hl = node in highlight_set
        node_text.append(node)
        node_hover.append(f"<b>{node}</b><br>Type: {ntype}<br>Connections: {deg}")
        node_colors.append("#FFFFFF" if is_hl else NODE_COLOR_MAP.get(ntype, "#38BDF8"))
        node_sizes.append(28 + deg * 3 if is_hl else 20 + deg * 2.5)

    # Outer glow halo
    halo_trace = go.Scatter(
        x=node_x,
        y=node_y,
        mode="markers",
        hoverinfo="none",
        marker=dict(
            size=[s + 14 for s in node_sizes],
            color="rgba(56, 189, 248, 0.14)",
            line=dict(width=1, color="rgba(56, 189, 248, 0.35)"),
        ),
    )

    node_trace = go.Scatter(
        x=node_x,
        y=node_y,
        mode="markers+text",
        text=node_text,
        textposition="top center",
        textfont=dict(size=11, color="#E0F2FE", family="Inter, sans-serif"),
        hovertext=node_hover,
        hoverinfo="text",
        marker=dict(
            size=node_sizes,
            color=node_colors,
            line=dict(width=2, color="#0EA5E9"),
        ),
    )

    fig = go.Figure(
        data=[edge_trace, edge_text_trace, halo_trace, node_trace],
        layout=go.Layout(
            showlegend=False,
            hovermode="closest",
            margin=dict(b=15, l=15, r=15, t=25),
            paper_bgcolor="#132957",
            plot_bgcolor="#132957",
            xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
            yaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
            height=560,
        ),
    )
    return fig


def render_matplotlib_knowledge_graph(relations: List[Dict[str, Any]]) -> bytes:
    """Render a high-DPI bright-sapphire Matplotlib semantic network image (PNG bytes)."""
    G = build_semantic_graph(relations)
    fig, ax = plt.subplots(figsize=(11, 7), facecolor="#132957")
    ax.set_facecolor("#132957")

    pos = nx.spring_layout(G, k=1.4, iterations=80, seed=42)
    colors = [NODE_COLOR_MAP.get(G.nodes[n].get("node_type", "LegalConcept"), "#38BDF8") for n in G.nodes]

    nx.draw_networkx_edges(
        G,
        pos,
        ax=ax,
        edge_color="#38BDF8",
        alpha=0.45,
        width=1.6,
        arrows=True,
        arrowsize=14,
        connectionstyle="arc3,rad=0.08",
    )
    nx.draw_networkx_nodes(
        G,
        pos,
        ax=ax,
        node_color=colors,
        node_size=900,
        edgecolors="#E0F2FE",
        linewidths=1.5,
        alpha=0.92,
    )
    nx.draw_networkx_labels(
        G,
        pos,
        ax=ax,
        font_size=8.5,
        font_color="#F0F9FF",
        font_weight="bold",
    )
    edge_labels = nx.get_edge_attributes(G, "label")
    nx.draw_networkx_edge_labels(
        G,
        pos,
        edge_labels=edge_labels,
        ax=ax,
        font_size=7,
        font_color="#7DD3FC",
        bbox=dict(boxstyle="round,pad=0.2", fc="#071124", ec="none", alpha=0.8),
    )

    ax.set_title(
        "Bangladesh Consumer Law — Semantic Knowledge Network",
        color="#7DD3FC",
        fontsize=13,
        fontweight="bold",
        pad=14,
    )
    ax.axis("off")

    buf = io.BytesIO()
    plt.tight_layout()
    fig.savefig(buf, format="png", dpi=180, facecolor="#132957")
    plt.close(fig)
    buf.seek(0)
    return buf.getvalue()
