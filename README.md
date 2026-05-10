# Supply Chain Decision Suite

Interactive web application for supply chain analytics, built with Python and Streamlit.

## Modules

- **Demand Forecasting** — Time-Series Decomposition Multiplicative with trend + seasonal + residual analysis
- **Inventory Optimization** — EOQ, ROP, Safety Stock calculation with total cost curve
- **DRP Cascading** — Distribution Resource Planning across 3 tiers (DC → Regional → Central)
- **AHP Supplier Selection** — Analytic Hierarchy Process with eigenvector method and consistency ratio
- **Warehouse Sizing** — Suprayogi formula for warehouse area estimation

## Quick Start

```bash
pip install -r requirements.txt
streamlit run app.py
```

Then upload a CSV or use the demo data to explore.

## Tech Stack

Python · Streamlit · Pandas · NumPy · Statsmodels · Plotly · SciPy

## Relevance

Covers the complete PPIC cycle relevant to automotive component manufacturing — from demand planning through inventory policy, supplier selection, and warehouse design.
