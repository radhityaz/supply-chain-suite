"""Distribution Resource Planning cascading logic."""

import pandas as pd
import numpy as np
import plotly.graph_objects as go


def drp_explosion(gross_demand, lead_time, lot_size, on_hand_start, safety_stock=0):
    """Run DRP explosion for one SKU at one tier.

    Args:
        gross_demand: list/array of demand per period.
        lead_time: int, replenishment lead time in periods.
        lot_size: int or "L4L", ordering lot size.
        on_hand_start: starting on-hand inventory.
        safety_stock: minimum safety stock level.

    Returns:
        DataFrame with columns: Period, GrossReq, ScheduledReceipt, ProjectedOH,
        NetReq, PlannedOrderReceipt, PlannedOrderRelease.
    """
    n = len(gross_demand)
    periods = list(range(1, n + 1))

    gross_req = list(gross_demand)
    scheduled_receipt = [0] * n
    projected_oh = [0.0] * n
    net_req = [0.0] * n
    planned_order_receipt = [0.0] * n
    planned_order_release = [0] * n

    oh = on_hand_start

    for t in range(n):
        if t == 0:
            avail = oh + scheduled_receipt[t]
        else:
            avail = projected_oh[t - 1] + scheduled_receipt[t]

        net = gross_req[t] - avail
        if net > 0:
            net_req[t] = net
        else:
            net_req[t] = 0

        # Lot sizing
        if net_req[t] > 0:
            if lot_size == "L4L":
                por = net_req[t]
            else:
                por = np.ceil(net_req[t] / lot_size) * lot_size
            planned_order_receipt[t] = por

            # Planned order release
            release_idx = t - lead_time
            if release_idx >= 0:
                planned_order_release[release_idx] += por
        else:
            planned_order_receipt[t] = 0

        projected_oh[t] = avail + planned_order_receipt[t] - gross_req[t]

    df = pd.DataFrame({
        "Period": periods,
        "GrossReq": gross_req,
        "SchedReceipt": scheduled_receipt,
        "ProjectedOH": projected_oh,
        "NetReq": net_req,
        "POR": planned_order_receipt,
        "PORL": planned_order_release,
    })

    return df


def run_cascade(demand_matrix, lead_times, lot_sizes, on_hand_starts):
    """Run DRP across 3 tiers.

    Args:
        demand_matrix: dict {tier: [demand per period]}
        lead_times: dict {tier: int}
        lot_sizes: dict {tier: int or "L4L"}
        on_hand_starts: dict {tier: int}

    Returns:
        dict {tier: DataFrame}
    """
    results = {}
    prev_releases = None
    for tier in ["DC", "Regional", "Central"]:
        if tier not in demand_matrix and prev_releases is not None:
            gross = prev_releases
        else:
            gross = demand_matrix.get(tier, [0] * 12)
        if prev_releases is not None:
            gross = prev_releases
        df = drp_explosion(
            gross, lead_times.get(tier, 1),
            lot_sizes.get(tier, "L4L"), on_hand_starts.get(tier, 0),
        )
        results[tier] = df
        prev_releases = df["PORL"].tolist()
    return results


def make_drp_figure(results):
    """Build multi-tier DRP visualization."""
    fig = go.Figure()
    colors = {"DC": "#1a5f3f", "Regional": "#2d7a55", "Central": "#8a8a8a"}
    for tier, df in results.items():
        fig.add_trace(go.Bar(
            x=df["Period"], y=df["PORL"], name=f"{tier} PORL",
            marker_color=colors.get(tier, "#333"),
        ))
    fig.update_layout(
        height=350, barmode="group", margin=dict(t=20, l=40, r=20, b=20),
        xaxis_title="Period", yaxis_title="Planned Order Release",
    )
    return fig
