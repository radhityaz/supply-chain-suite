"""Supply Chain Decision Suite — Streamlit App."""

import streamlit as st
import pandas as pd
import numpy as np

st.set_page_config(page_title="Supply Chain Decision Suite", page_icon="📦", layout="wide")

st.markdown("""
<style>
    .stApp { font-family: 'IBM Plex Sans', sans-serif; }
    h1 { color: #1a5f3f; }
    .metric-box {
        background: #f4f4f4; border-left: 3px solid #1a5f3f;
        padding: 12px 16px; margin-bottom: 8px; border-radius: 4px;
    }
    .metric-box label { font-size: 10px; text-transform: uppercase; letter-spacing: 0.1em; color: #8a8a8a; }
    .metric-box .value { font-size: 18px; font-weight: 700; color: #0d0d0d; }
</style>
""", unsafe_allow_html=True)

st.sidebar.title("📦 Supply Chain Suite")
page = st.sidebar.radio(
    "Module",
    ["Demand Forecasting", "Inventory Optimization", "DRP Cascading", "AHP Supplier Selection", "Warehouse Sizing"],
)

# ── Demand Forecasting ──
if page == "Demand Forecasting":
    st.header("Demand Forecasting")
    st.caption("Time-Series Decomposition Multiplicative")

    uploaded = st.file_uploader("Upload CSV (date + demand columns)", type=["csv"])
    if uploaded:
        df = pd.read_csv(uploaded)
        st.dataframe(df.head(), use_container_width=True)

        cols = df.columns.tolist()
        date_col = st.selectbox("Date column", cols, index=0)
        demand_col = st.selectbox("Demand column", cols, index=min(1, len(cols) - 1))
        freq = st.number_input("Seasonal period (e.g. 12 for monthly/yearly)", min_value=2, value=12)
        periods = st.slider("Forecast periods ahead", 3, 24, 6)

        if st.button("Run Forecast"):
            from forecasting import run_forecast

            with st.spinner("Decomposing..."):
                result = run_forecast(df, date_col, demand_col, freq, periods)

            c1, c2 = st.columns(2)
            with c1:
                st.metric("MAPE", f"{result['mape']}%")
            with c2:
                st.metric("Seasonal Periods Detected", freq)

            st.plotly_chart(result["fig"], use_container_width=True)
            st.subheader("Forecast")
            st.dataframe(result["forecast_df"], use_container_width=True)
            st.plotly_chart(result["forecast_fig"], use_container_width=True)
    else:
        st.info("Upload a CSV with date and demand columns to begin. The file should have monthly observations.")

        # Demo data
        if st.button("Use demo data"):
            dates = pd.date_range("2024-01-01", periods=36, freq="M")
            np.random.seed(42)
            trend = np.linspace(200, 350, 36)
            seasonal = 1 + 0.15 * np.sin(2 * np.pi * np.arange(36) / 12)
            noise = np.random.normal(1, 0.05, 36)
            demo = pd.DataFrame({"date": dates, "demand": (trend * seasonal * noise).round(0)})
            st.dataframe(demo, use_container_width=True)
            st.caption("Demo: 36 months with upward trend + seasonal pattern. Upload your own CSV to replace.")

# ── Inventory Optimization ──
elif page == "Inventory Optimization":
    st.header("Inventory Optimization")
    st.caption("EOQ, ROP, and Safety Stock")

    c1, c2, c3 = st.columns(3)
    with c1:
        D = st.number_input("Annual Demand (D)", min_value=1, value=12000)
        d_avg = st.number_input("Avg Daily Demand", min_value=1.0, value=D / 365, format="%.1f")
    with c2:
        S = st.number_input("Ordering Cost (S)", min_value=1.0, value=500.0, format="%.1f")
        LT = st.number_input("Lead Time (days)", min_value=1, value=7)
    with c3:
        H = st.number_input("Holding Cost/unit/yr (H)", min_value=0.01, value=8.0, format="%.2f")
        sigma_d = st.number_input("Daily Demand Std Dev", min_value=0.0, value=d_avg * 0.2, format="%.1f")

    sl = st.slider("Service Level", 0.80, 0.99, 0.95, 0.01)

    if st.button("Compute"):
        from inventory import compute_all

        result = compute_all(D, S, H, d_avg, LT, sigma_d, sl)

        c1, c2, c3, c4 = st.columns(4)
        with c1:
            st.markdown(f'<div class="metric-box"><label>EOQ</label><div class="value">{result["Q"]:.0f} units</div></div>', unsafe_allow_html=True)
        with c2:
            st.markdown(f'<div class="metric-box"><label>ROP</label><div class="value">{result["ROP"]:.0f} units</div></div>', unsafe_allow_html=True)
        with c3:
            st.markdown(f'<div class="metric-box"><label>Safety Stock</label><div class="value">{result["safety_stock"]:.0f} units</div></div>', unsafe_allow_html=True)
        with c4:
            st.markdown(f'<div class="metric-box"><label>Total Annual Cost</label><div class="value">${result["total_cost"]:,.0f}</div></div>', unsafe_allow_html=True)

        c1, c2, c3 = st.columns(3)
        with c1:
            st.metric("Orders / Year", f'{result["n_orders"]:.1f}')
        with c2:
            st.metric("Cycle (days)", f'{result["cycle_days"]:.0f}')
        with c3:
            st.metric("Z-score", f'{result["z_score"]:.3f}')

        st.plotly_chart(result["fig"], use_container_width=True)

# ── DRP Cascading ──
elif page == "DRP Cascading":
    st.header("DRP Cascading")
    st.caption("Distribution Resource Planning across 3 tiers")

    periods = st.slider("Planning Horizon (periods)", 4, 24, 12)

    with st.expander("Tier 1 — DC (closest to customer)", expanded=True):
        dc_demand = [st.number_input(f"DC Period {i+1}", min_value=0, value=50 + (i % 3) * 20, key=f"dc_{i}") for i in range(periods)]
        dc_lt = st.number_input("DC Lead Time", 1, 4, 1, key="dc_lt")
        dc_oh = st.number_input("DC On Hand Start", 0, 200, 80, key="dc_oh")
        dc_lot = st.selectbox("DC Lot Sizing", ["L4L", 50, 100, 200], index=2, key="dc_lot")

    with st.expander("Tier 2 — Regional DC"):
        regional_lt = st.number_input("Regional Lead Time", 1, 6, 2, key="r_lt")
        regional_oh = st.number_input("Regional On Hand Start", 0, 500, 150, key="r_oh")
        regional_lot = st.selectbox("Regional Lot Sizing", ["L4L", 100, 200, 500], index=2, key="r_lot")

    with st.expander("Tier 3 — Central Warehouse / Plant"):
        central_lt = st.number_input("Central Lead Time", 1, 8, 3, key="c_lt")
        central_oh = st.number_input("Central On Hand Start", 0, 1000, 300, key="c_oh")
        central_lot = st.selectbox("Central Lot Sizing", ["L4L", 200, 500, 1000], index=2, key="c_lot")

    if st.button("Run DRP"):
        from drp import drp_explosion, make_drp_figure

        # Tier 1: DC
        dc = drp_explosion(dc_demand, dc_lt, dc_lot if dc_lot == "L4L" else int(dc_lot), dc_oh)
        st.subheader("Tier 1 — DC")
        st.dataframe(dc, use_container_width=True)

        # Tier 2: Regional (gross = DC PORL)
        reg = drp_explosion(
            dc["PORL"].tolist(), regional_lt,
            regional_lot if regional_lot == "L4L" else int(regional_lot), regional_oh,
        )
        st.subheader("Tier 2 — Regional DC")
        st.dataframe(reg, use_container_width=True)

        # Tier 3: Central
        cen = drp_explosion(
            reg["PORL"].tolist(), central_lt,
            central_lot if central_lot == "L4L" else int(central_lot), central_oh,
        )
        st.subheader("Tier 3 — Central Warehouse")
        st.dataframe(cen, use_container_width=True)

        results = {"DC": dc, "Regional": reg, "Central": cen}
        st.plotly_chart(make_drp_figure(results), use_container_width=True)

# ── AHP Supplier Selection ──
elif page == "AHP Supplier Selection":
    st.header("AHP Supplier Selection")
    st.caption("Analytic Hierarchy Process — Eigenvector Method")

    criteria = st.text_input("Criteria (comma-separated)", "Lead Time, Price, Quality, Delivery Reliability")
    suppliers = st.text_input("Suppliers (comma-separated)", "PT Andalan, PT Plasindo, PT Mitra Jaya")

    criteria_list = [c.strip() for c in criteria.split(",")]
    suppliers_list = [s.strip() for s in suppliers.split(",")]
    n = len(criteria_list)
    m = len(suppliers_list)

    saaty_scale = {"1—Equal": 1, "3—Moderate": 3, "5—Strong": 5, "7—Very Strong": 7, "9—Extreme": 9}

    st.subheader("Criteria Pairwise Comparison")
    st.caption("How much more important is criterion A vs. B?")

    crit_matrix = np.ones((n, n))
    for i in range(n):
        for j in range(i + 1, n):
            val = st.selectbox(
                f"{criteria_list[i]} vs {criteria_list[j]}",
                list(saaty_scale.keys()),
                index=1, key=f"c_{i}_{j}",
            )
            crit_matrix[i][j] = saaty_scale[val]
            crit_matrix[j][i] = 1 / saaty_scale[val]

    st.subheader("Supplier Scores per Criterion")
    st.caption("How much better is supplier A vs. B on each criterion?")

    supplier_matrices = {}
    for k, crit in enumerate(criteria_list):
        st.write(f"**{crit}**")
        sup_matrix = np.ones((m, m))
        for i in range(m):
            for j in range(i + 1, m):
                val = st.selectbox(
                    f"{suppliers_list[i]} vs {suppliers_list[j]} — {crit}",
                    list(saaty_scale.keys()),
                    index=1, key=f"s_{k}_{i}_{j}",
                )
                sup_matrix[i][j] = saaty_scale[val]
                sup_matrix[j][i] = 1 / saaty_scale[val]
        supplier_matrices[crit] = sup_matrix

    if st.button("Compute AHP"):
        from ahp import ahp_weights, score_suppliers, make_ahp_figures

        crit_w, crit_cr, crit_ci, crit_lmax = ahp_weights(crit_matrix)

        st.subheader("Criteria Weights")
        for name, w in zip(criteria_list, crit_w):
            st.write(f"- **{name}**: {w:.4f}")

        col1, col2, col3 = st.columns(3)
        col1.metric("λ max", f"{crit_lmax:.4f}")
        col2.metric("CI", f"{crit_ci:.4f}")
        col3.metric("CR", f"{crit_cr:.4f}", delta="OK" if crit_cr < 0.1 else "HIGH", delta_color="normal" if crit_cr < 0.1 else "inverse")

        # Supplier scores per criterion
        supplier_scores = np.zeros((m, n))
        for k, crit in enumerate(criteria_list):
            w, cr, _, _ = ahp_weights(supplier_matrices[crit])
            supplier_scores[:, k] = w

        total_scores = score_suppliers(crit_w, supplier_scores)

        st.subheader("Supplier Rankings")
        ranking = sorted(zip(suppliers_list, total_scores), key=lambda x: x[1], reverse=True)
        for rank, (name, score) in enumerate(ranking, 1):
            medal = ["🥇", "🥈", "🥉"][rank - 1] if rank <= 3 else f"{rank}."
            st.write(f"{medal} **{name}**: {score:.4f}")

        fig, radar = make_ahp_figures(criteria_list, crit_w, crit_cr, suppliers_list, supplier_scores, total_scores)
        st.plotly_chart(fig, use_container_width=True)
        st.plotly_chart(radar, use_container_width=True)

# ── Warehouse Sizing ──
elif page == "Warehouse Sizing":
    st.header("Warehouse Sizing")
    st.caption("Suprayogi Formula")

    c1, c2, c3 = st.columns(3)
    with c1:
        max_inv = st.number_input("Max Inventory (units)", min_value=1, value=5000)
        space_per_unit = st.number_input("Space per Unit (m²)", min_value=0.01, value=0.5, format="%.2f")
    with c2:
        utilization = st.slider("Space Utilization", 0.1, 1.0, 0.7, 0.05)
        stacking = st.number_input("Stacking Factor", min_value=1, value=2)
    with c3:
        aisles = st.slider("Aisle Allowance (%)", 5, 30, 15)
        office = st.slider("Office Area (%)", 5, 25, 10)

    if st.button("Calculate"):
        from warehouse import suprayogi, make_warehouse_fig

        result = suprayogi(max_inv, space_per_unit, utilization, aisles, office, stacking)

        c1, c2, c3 = st.columns(3)
        c1.metric("Storage Area", f'{result["base_area_m2"]:.1f} m²')
        c2.metric("Aisle Area", f'{result["aisle_area_m2"]:.1f} m²')
        c3.metric("Office Area", f'{result["office_area_m2"]:.1f} m²')

        st.markdown(f"""
        <div style="background:#1a5f3f;color:white;padding:20px;border-radius:8px;text-align:center;margin:16px 0;">
            <div style="font-size:11px;text-transform:uppercase;letter-spacing:0.1em;opacity:0.7;">Total Warehouse Area</div>
            <div style="font-size:36px;font-weight:700;">{result['total_area_m2']:.0f} m²</div>
        </div>
        """, unsafe_allow_html=True)

        st.plotly_chart(make_warehouse_fig(result), use_container_width=True)

st.sidebar.caption("Built with Python · Streamlit · Plotly")
