"""Inventory optimization: EOQ, ROP, Safety Stock."""

import numpy as np
from scipy.stats import norm
import plotly.graph_objects as go


def eoq(D, S, H):
    """Economic Order Quantity — Wilson formula."""
    return np.sqrt((2 * D * S) / H)


def safety_stock(z, sigma_dlt):
    """Safety stock given z-score and demand std dev over lead time."""
    return z * sigma_dlt


def rop(d_avg, LT, z, sigma_d, sigma_lt=0):
    """Reorder Point = demand during lead time + safety stock."""
    sigma_dlt = np.sqrt(LT * sigma_d ** 2 + d_avg ** 2 * sigma_lt ** 2)
    ss = safety_stock(z, sigma_dlt)
    return d_avg * LT + ss, ss, sigma_dlt


def total_cost(Q, D, S, H, ss):
    """Total annual inventory cost: ordering + holding (incl. safety stock)."""
    ordering = (D / Q) * S
    holding = ((Q / 2) + ss) * H
    return ordering + holding, ordering, holding


def compute_all(D, S, H, d_avg, LT, sigma_d, service_level):
    """Run full EOQ+ROP analysis and return dict with figures."""
    Q = eoq(D, S, H)
    z = norm.ppf(service_level)
    rp, ss, sigma_dlt = rop(d_avg, LT, z, sigma_d)
    tc, tco, tch = total_cost(Q, D, S, H, ss)
    n_orders = D / Q

    # Cost curve
    Q_range = np.linspace(max(1, Q * 0.25), Q * 2.5, 200)
    cost_vals = [(q, *total_cost(q, D, S, H, ss)) for q in Q_range]
    qs = [c[0] for c in cost_vals]
    tcs = [c[1] for c in cost_vals]

    fig = go.Figure()
    fig.add_trace(go.Scatter(x=qs, y=tcs, mode="lines", name="Total Cost", line=dict(color="#1a5f3f", width=2)))
    fig.add_vline(x=Q, line_dash="dash", line_color="#c0392b", annotation_text=f"EOQ = {Q:.0f}")
    fig.update_layout(
        height=350, margin=dict(t=20, l=40, r=20, b=20),
        xaxis_title="Order Quantity", yaxis_title="Annual Cost",
    )

    return {
        "Q": round(Q, 1),
        "ROP": round(rp, 1),
        "safety_stock": round(ss, 1),
        "sigma_dlt": round(sigma_dlt, 2),
        "z_score": round(z, 3),
        "total_cost": round(tc, 1),
        "ordering_cost": round(tco, 1),
        "holding_cost": round(tch, 1),
        "n_orders": round(n_orders, 1),
        "cycle_days": round(365 / n_orders, 0) if n_orders > 0 else 0,
        "fig": fig,
    }
