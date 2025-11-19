# Investment Model

This project is a small Flask web app that compares any stock to the S&P 500 using historical price data retrieved from Yahoo Finance via `yfinance`. It renders a dark, data-dense dashboard inspired by modern portfolio tools: a fixed control sidebar, responsive stat cards, and a Plotly chart that tracks normalized performance, return, volatility, and drawdown gaps against the benchmark.

## Getting started

1. Create and activate a virtual environment (optional but recommended).
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the web application:
   ```bash
   python app.py
   ```
4. Open your browser to `http://localhost:5000` and enter the ticker you want to compare.

Use the **Lookback window** dropdown to choose between 1 month and 2 years of history. The page updates with the comparison chart, feature cards for the selected stock and the S&P 500, and a relative performance table that surfaces excess return, volatility ratio, and drawdown gap versus the benchmark.
