"""Time-Series Decomposition Multiplicative forecasting module."""

import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from statsmodels.tsa.seasonal import seasonal_decompose
from sklearn.linear_model import LinearRegression


def run_forecast(df, date_col, demand_col, freq, periods_ahead):
    """Decompose demand series and produce forecast periods ahead.

    Args:
        df: DataFrame with date and demand columns.
        date_col: name of date column.
        demand_col: name of demand column.
        freq: int, observations per seasonal cycle (e.g. 12 for monthly data with yearly seasonality).
        periods_ahead: int, forecast horizon.

    Returns:
        dict with data, fig, and metrics.
    """
    series = df.set_index(date_col)[demand_col].asfreq("MS").interpolate()

    decomp = seasonal_decompose(series, model="multiplicative", period=freq, extrapolate_trend="freq")

    trend = decomp.trend.dropna()
    seasonal = decomp.seasonal.dropna()
    residual = decomp.resid.dropna()
    observed = decomp.observed.dropna()

    # Forecast: trend extrapolation via linear regression on trend component
    t = np.arange(len(trend)).reshape(-1, 1)
    y = trend.values
    lr = LinearRegression()
    lr.fit(t, y)
    last_t = len(trend)
    future_t = np.arange(last_t, last_t + periods_ahead).reshape(-1, 1)
    trend_forecast = lr.predict(future_t)

    # Seasonal indices: average per position within cycle
    si = decomp.seasonal
    seasonal_idx = si.groupby(si.index.month).mean().values

    forecast = []
    for i in range(periods_ahead):
        month_pos = (len(trend) + i) % freq
        forecast.append(trend_forecast[i] * seasonal_idx[month_pos])

    # Metrics
    mape = np.mean(np.abs((observed - (trend * seasonal).reindex(observed.index)) / observed)) * 100
    # Drop NaN from alignment before computing MAPE
    aligned_seasonal = seasonal.reindex(observed.index).fillna(method="bfill").fillna(method="ffill")
    aligned_trend = trend.reindex(observed.index).fillna(method="bfill").fillna(method="ffill")
    fitted = aligned_trend * aligned_seasonal
    mape = np.mean(np.abs((observed - fitted) / observed)) * 100

    # Build date range for forecast
    last_date = series.index[-1]
    forecast_dates = pd.date_range(start=last_date + pd.offsets.MonthEnd(), periods=periods_ahead, freq="M")

    # Build figure
    fig = make_subplots(
        rows=4, cols=1, shared_xaxes=False,
        subplot_titles=("Observed", "Trend", "Seasonal", "Residual"),
        vertical_spacing=0.08,
        row_heights=[0.35, 0.25, 0.2, 0.2],
    )

    fig.add_trace(go.Scatter(x=observed.index, y=observed.values, mode="lines", name="Observed", line=dict(color="#1a5f3f")), row=1, col=1)
    fig.add_trace(go.Scatter(x=trend.index, y=trend.values, mode="lines", name="Trend", line=dict(color="#2d7a55")), row=2, col=1)
    fig.add_trace(go.Scatter(x=seasonal.index, y=seasonal.values, mode="lines", name="Seasonal", line=dict(color="#8a8a8a")), row=3, col=1)
    fig.add_trace(go.Scatter(x=residual.index, y=residual.values, mode="markers", name="Residual", marker=dict(color="#c0392b", size=3)), row=4, col=1)

    fig.update_layout(height=750, showlegend=False, margin=dict(t=40, l=40, r=20, b=20))
    fig.update_xaxes(title_text="", row=1, col=1)
    fig.update_xaxes(title_text="", row=2, col=1)
    fig.update_xaxes(title_text="", row=3, col=1)
    fig.update_xaxes(title_text="", row=4, col=1)

    forecast_fig = go.Figure()
    forecast_fig.add_trace(go.Scatter(
        x=observed.index[-freq * 2:], y=observed.values[-freq * 2:],
        mode="lines+markers", name="Historical", line=dict(color="#1a5f3f"),
    ))
    forecast_fig.add_trace(go.Scatter(
        x=forecast_dates, y=forecast,
        mode="lines+markers", name="Forecast", line=dict(color="#2ecc71", dash="dash"),
    ))
    forecast_fig.update_layout(height=350, margin=dict(t=20, l=40, r=20, b=20))
    forecast_fig.update_xaxes(title_text="")

    forecast_df = pd.DataFrame({"Date": forecast_dates, "Forecast": np.round(forecast, 1)})

    return {
        "fig": fig,
        "forecast_fig": forecast_fig,
        "forecast_df": forecast_df,
        "mape": round(mape, 2),
        "trend": trend.values,
        "seasonal_idx": seasonal_idx,
    }
