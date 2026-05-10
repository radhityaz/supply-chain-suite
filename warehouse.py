"""Suprayogi warehouse sizing module."""

import plotly.graph_objects as go


def suprayogi(max_inventory, space_per_unit, utilization, aisles_pct=15, office_pct=10, stacking_factor=1):
    """Compute warehouse area via Suprayogi method.

    Args:
        max_inventory: maximum total inventory units to store.
        space_per_unit: m² per unit (footprint).
        utilization: space utilization factor (0-1).
        aisles_pct: aisle allowance percentage.
        office_pct: office/administrative area percentage.
        stacking_factor: vertical stacking multiplier.

    Returns:
        dict with area breakdown.
    """
    base_area = (max_inventory * space_per_unit) / (utilization * stacking_factor)
    aisle_area = base_area * (aisles_pct / 100)
    office_area = base_area * (office_pct / 100)
    total = base_area + aisle_area + office_area

    return {
        "base_area_m2": round(base_area, 2),
        "aisle_area_m2": round(aisle_area, 2),
        "office_area_m2": round(office_area, 2),
        "total_area_m2": round(total, 2),
        "max_inventory": max_inventory,
        "space_per_unit": space_per_unit,
        "utilization": utilization,
        "stacking_factor": stacking_factor,
    }


def make_warehouse_fig(result):
    """Build warehouse area breakdown chart."""
    labels = ["Storage", f"Aisle ({15}%)", f"Office ({10}%)"]
    values = [result["base_area_m2"], result["aisle_area_m2"], result["office_area_m2"]]
    # Dynamic labels
    total = result["total_area_m2"]
    labels = [
        f"Storage ({result['base_area_m2']/total*100:.0f}%)",
        f"Aisle ({result['aisle_area_m2']/total*100:.0f}%)",
        f"Office ({result['office_area_m2']/total*100:.0f}%)",
    ]
    fig = go.Figure(data=[go.Pie(
        labels=labels, values=values, hole=0.4,
        marker_colors=["#1a5f3f", "#2d7a55", "#8a8a8a"],
        textinfo="label+value",
    )])
    fig.update_layout(height=350, margin=dict(t=20, l=20, r=20, b=20))
    fig.add_annotation(
        text=f"<b>{total:.0f} m²</b>", x=0.5, y=0.5, showarrow=False,
        font=dict(size=18, color="#1a5f3f"),
    )
    return fig
