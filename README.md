# Investment Model

This project is a small Flask web app that compares any stock to the S&P 500 using historical price data retrieved from Yahoo Finance via `yfinance`.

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

The chart displays the stock and S&P 500 indexed to 100 over the last 12 months, along with cumulative return and annualized volatility metrics.
