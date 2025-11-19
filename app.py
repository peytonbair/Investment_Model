from __future__ import annotations

from datetime import datetime, timedelta
from typing import Tuple

import pandas as pd
import plotly.graph_objects as go
from flask import Flask, render_template, request
import yfinance as yf

app = Flask(__name__)


def fetch_price_history(ticker: str, start: datetime, end: datetime) -> pd.DataFrame:
    """Download historical prices for a ticker between start and end dates."""
    data = yf.download(ticker, start=start, end=end, progress=False)
    if data.empty:
        raise ValueError(f"No data returned for ticker {ticker}.")
    return data


def normalize_series(series: pd.Series) -> pd.Series:
    """Normalize a price series to start at 100 for easier comparison."""
    return (series / series.iloc[0]) * 100


def build_figure(
    user_symbol: str,
    user_history: pd.DataFrame,
    benchmark_history: pd.DataFrame,
) -> str:
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=user_history.index,
            y=normalize_series(user_history["Close"]),
            mode="lines",
            name=user_symbol.upper(),
            line=dict(width=3),
        )
    )
    fig.add_trace(
        go.Scatter(
            x=benchmark_history.index,
            y=normalize_series(benchmark_history["Close"]),
            mode="lines",
            name="S&P 500",
            line=dict(width=3, dash="dash"),
        )
    )
    fig.update_layout(
        title=f"{user_symbol.upper()} vs S&P 500",
        xaxis_title="Date",
        yaxis_title="Indexed Price (Start = 100)",
        template="plotly_white",
        hovermode="x unified",
    )
    return fig.to_html(full_html=False, include_plotlyjs="cdn")


def calculate_metrics(history: pd.DataFrame) -> Tuple[float, float]:
    cumulative_return = (history["Close"].iloc[-1] / history["Close"].iloc[0]) - 1
    volatility = history["Close"].pct_change().std() * (252 ** 0.5)
    return cumulative_return, volatility


@app.route("/", methods=["GET", "POST"])
def index():
    symbol = request.form.get("symbol", "AAPL").upper()
    days = 365
    end = datetime.utcnow()
    start = end - timedelta(days=days)

    error = None
    plot_html = ""
    stats = {}
    benchmark_stats = {}

    try:
        user_history = fetch_price_history(symbol, start, end)
        benchmark_history = fetch_price_history("^GSPC", start, end)
        plot_html = build_figure(symbol, user_history, benchmark_history)

        user_return, user_vol = calculate_metrics(user_history)
        bench_return, bench_vol = calculate_metrics(benchmark_history)

        stats = {
            "return": user_return,
            "volatility": user_vol,
        }
        benchmark_stats = {
            "return": bench_return,
            "volatility": bench_vol,
        }
    except ValueError as exc:
        error = str(exc)

    return render_template(
        "index.html",
        symbol=symbol,
        error=error,
        plot_html=plot_html,
        stats=stats,
        benchmark_stats=benchmark_stats,
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
