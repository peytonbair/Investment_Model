from __future__ import annotations

from datetime import datetime, timedelta
from typing import Dict, Tuple

import pandas as pd
import plotly.graph_objects as go
from flask import Flask, render_template, request
import yfinance as yf

app = Flask(__name__)

BENCHMARK_SYMBOL = "^GSPC"
PERIOD_OPTIONS: Dict[str, Tuple[str, int]] = {
    "1M": ("1 Month", 30),
    "3M": ("3 Months", 90),
    "6M": ("6 Months", 180),
    "1Y": ("1 Year", 365),
    "2Y": ("2 Years", 730),
}
DEFAULT_PERIOD = "1Y"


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


def calculate_metrics(history: pd.DataFrame) -> Dict[str, float]:
    prices = history["Close"].copy()
    daily_returns = prices.pct_change().dropna()

    cumulative_return = (prices.iloc[-1] / prices.iloc[0]) - 1
    if not daily_returns.empty:
        annualized_return = (1 + daily_returns.mean()) ** 252 - 1
        volatility = daily_returns.std() * (252 ** 0.5)
    else:
        annualized_return = 0.0
        volatility = 0.0

    running_max = prices.cummax()
    drawdowns = (prices / running_max) - 1
    max_drawdown = float(drawdowns.min()) if not drawdowns.empty else 0.0

    return {
        "cumulative_return": cumulative_return,
        "annualized_return": annualized_return,
        "volatility": volatility,
        "max_drawdown": max_drawdown,
    }


@app.route("/", methods=["GET", "POST"])
def index():
    symbol = request.form.get("symbol", "AAPL").upper().strip()
    period_key = request.form.get("period", DEFAULT_PERIOD)
    if period_key not in PERIOD_OPTIONS:
        period_key = DEFAULT_PERIOD
    _, days = PERIOD_OPTIONS[period_key]

    if not symbol:
        symbol = "AAPL"

    end = datetime.utcnow()
    start = end - timedelta(days=days)

    error = None
    plot_html = ""
    stats = {}
    benchmark_stats = {}
    comparison_stats = {}

    user_history = pd.DataFrame()
    try:
        user_history = fetch_price_history(symbol, start, end)
        benchmark_history = fetch_price_history(BENCHMARK_SYMBOL, start, end)
        plot_html = build_figure(symbol, user_history, benchmark_history)

        stats = calculate_metrics(user_history)
        benchmark_stats = calculate_metrics(benchmark_history)
        comparison_stats = {
            "excess_return": stats["cumulative_return"] - benchmark_stats["cumulative_return"],
            "vol_ratio": (
                stats["volatility"] / benchmark_stats["volatility"]
                if benchmark_stats["volatility"]
                else None
            ),
            "drawdown_gap": stats["max_drawdown"] - benchmark_stats["max_drawdown"],
        }
    except ValueError as exc:
        error = str(exc)

    return render_template(
        "index.html",
        symbol=symbol,
        period_key=period_key,
        period_options=PERIOD_OPTIONS,
        range_label=PERIOD_OPTIONS[period_key][0],
        start_date=start.date(),
        end_date=end.date(),
        error=error,
        plot_html=plot_html,
        stats=stats,
        benchmark_stats=benchmark_stats,
        comparison_stats=comparison_stats,
        start_price=user_history["Close"].iloc[0] if not error and not user_history.empty else None,
        end_price=user_history["Close"].iloc[-1] if not error and not user_history.empty else None,
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
