# Investment Model

This project is a small Flask web app that compares any stock to the S&P 500 using historical price data retrieved from Yahoo Finance via `yfinance`. It plots normalized performance, displays cumulative return/annualized volatility metrics for both tickers, and highlights the stock's excess return relative to the benchmark across a configurable lookback window.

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

Use the **Lookback window** dropdown to choose between 1 month and 2 years of history. The page updates with the comparison chart, cards for the selected stock and the S&P 500, plus a relative performance card that summarizes excess return and the volatility ratio versus the benchmark.
