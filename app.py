from flask import Flask, render_template
import yfinance as yf
from ta.momentum import RSIIndicator
from ta.trend import MACD
import pandas as pd
import plotly.express as px
import plotly.io as pio

app = Flask(__name__)

@app.route("/")
def home():

    # Download crypto data
    data = yf.download("BTC-USD", period="6mo")

    # Fix multi-index columns
    if isinstance(data.columns, pd.MultiIndex):
        data.columns = data.columns.get_level_values(0)

    close = data["Close"]

    # Indicators
    data["RSI"] = RSIIndicator(close).rsi()
    macd = MACD(close)
    data["MACD"] = macd.macd()

    # Signal logic
    data["Signal"] = "HOLD"
    data.loc[data["RSI"] < 30, "Signal"] = "BUY"
    data.loc[data["RSI"] > 70, "Signal"] = "SELL"

    # Latest row values
    latest = data.iloc[-1]

    price = round(float(latest["Close"]), 2)
    rsi = round(float(latest["RSI"]), 2)
    macd_val = round(float(latest["MACD"]), 2)
    signal = str(latest["Signal"])

    # -------- BAR GRAPH (RSI Trend) --------
    bar_fig = px.bar(
        data.tail(30),
        x=data.tail(30).index,
        y="RSI",
        title="RSI Trend (Last 30 Days)"
    )

    bar_graph = pio.to_html(bar_fig, full_html=False)

    # -------- PIE CHART (Signal Distribution) --------
    signal_counts = data["Signal"].value_counts()

    pie_fig = px.pie(
        values=signal_counts.values,
        names=signal_counts.index,
        title="Buy / Sell / Hold Distribution"
    )

    pie_chart = pio.to_html(pie_fig, full_html=False)

    return render_template(
        "index.html",
        price=price,
        rsi=rsi,
        macd=macd_val,
        signal=signal,
        bar_graph=bar_graph,
        pie_chart=pie_chart
    )

if __name__ == "__main__":
    app.run(debug=True)