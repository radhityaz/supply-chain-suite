"""Analytic Hierarchy Process supplier selection module."""

import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots

RI_TABLE = {1: 0, 2: 0, 3: 0.58, 4: 0.90, 5: 1.12, 6: 1.24, 7: 1.32, 8: 1.41, 9: 1.45, 10: 1.49}


def ahp_weights(pairwise_matrix):
    """Compute AHP weights via eigenvector method.

    Args:
        pairwise_matrix: n x n numpy array of pairwise comparisons.

    Returns:
        weights, consistency_ratio, consistency_index, lambda_max
    """
    n = pairwise_matrix.shape[0]
    eigvals, eigvecs = np.linalg.eig(pairwise_matrix)
    principal = np.abs(eigvals).argmax()
    lambda_max = np.abs(eigvals[principal]).real
    raw_weights = np.abs(eigvecs[:, principal].real)
    weights = raw_weights / raw_weights.sum()

    ci = (lambda_max - n) / (n - 1) if n > 1 else 0
    ri = RI_TABLE.get(n, 1.49)
    cr = ci / ri if ri > 0 else 0

    return weights, cr, ci, lambda_max


def score_suppliers(criteria_weights, supplier_scores):
    """Weighted sum of supplier scores per criterion.

    Args:
        criteria_weights: (n_criteria,) numpy array.
        supplier_scores: (n_suppliers, n_criteria) numpy array.

    Returns:
        (n_suppliers,) numpy array of total scores.
    """
    return supplier_scores @ criteria_weights


def make_ahp_figures(criteria_names, criteria_weights, cr, supplier_names, supplier_scores, total_scores):
    """Build AHP visualization."""
    fig = make_subplots(
        rows=1, cols=2,
        subplot_titles=("Criteria Weights", "Supplier Scores"),
        specs=[[{"type": "bar"}, {"type": "bar"}]],
    )

    fig.add_trace(
        go.Bar(x=criteria_names, y=criteria_weights, marker_color="#1a5f3f", name="Weights", text=[f"{w:.3f}" for w in criteria_weights], textposition="outside"),
        row=1, col=1,
    )
    fig.add_trace(
        go.Bar(x=supplier_names, y=total_scores, marker_color="#2d7a55", name="Total Score", text=[f"{s:.3f}" for s in total_scores], textposition="outside"),
        row=1, col=2,
    )

    fig.update_layout(height=400, margin=dict(t=40, l=40, r=20, b=20), showlegend=False)

    # Radar chart for supplier scores
    radar = go.Figure()
    for i, name in enumerate(supplier_names):
        radar.add_trace(go.Scatterpolar(
            r=supplier_scores[i].tolist(),
            theta=criteria_names,
            fill="toself",
            name=name,
        ))
    radar.update_layout(height=400, margin=dict(t=40, l=60, r=60, b=40))

    return fig, radar
