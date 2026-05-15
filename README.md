# Financial Markets Analytics Dashboard

2-page interactive Plotly/Dash dashboard for stock market analysis.

## Pages
- **Page 1 — Market Overview**: Candlestick chart, volume bars, indexed price comparison, 1Y returns, sector pie
- **Page 2 — Risk & Fundamentals**: Risk vs return bubble, correlation matrix, drawdown analysis, revenue bars, market cap ranking

## Charts (10 total)
Candlestick (OHLC), Bar, Scatter (bubble), Heatmap, Donut, Multi-line, Horizontal Bar, Area (drawdown fill)

## Run
```
pip install -r requirements.txt
python app.py   # runs on port 8051
```
Open: http://127.0.0.1:8051

## Screenshots

![Market Overview](Dashboard_screenshots/Screenshot%202026-05-14%20at%207.40.47%E2%80%AFPM.png)

![Risk Analysis 1](Dashboard_screenshots/Screenshot%202026-05-14%20at%207.41.01%E2%80%AFPM.png)

![Risk Analysis 2](Dashboard_screenshots/Screenshot%202026-05-14%20at%207.41.17%E2%80%AFPM.png)
