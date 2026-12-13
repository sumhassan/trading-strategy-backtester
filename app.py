
import streamlit as st
import pandas as pd
from datetime import date

from data import get_data
from strategies import moving_average, momentum, mean_reversion, buy_and_hold
from backtester import Backtester
from metrics import calculate_metrics


st.set_page_config(
    page_title="Trading Strategy Backtester",
    layout="wide"
)

st.title("Algorithmic Trading Strategy Backtester")

st.write(
    "Evaluate trading strategies using historical market data."
)


@st.cache_data(ttl=3600)
def load_data(ticker, start, end):
    return get_data(ticker, start, end)


with st.sidebar:
    st.header("Backtest Configuration")

    ticker = st.text_input("Stock Ticker", "AAPL").strip().upper()

    start = st.date_input(
        "Start Date",
        date(2020, 1, 1)
    )

    end = st.date_input(
        "End Date",
        date(2025, 1, 1)
    )

    capital = st.number_input(
        "Initial Capital ($)",
        min_value=100.0,
        value=10000.0,
        step=100.0
    )

    fee = st.number_input(
        "Transaction Fee (%)",
        min_value=0.0,
        max_value=5.0,
        value=0.1,
        step=0.1
    )

    selected = st.selectbox(
        "Trading Strategy",
        ["Moving Average", "Momentum", "Mean Reversion"]
    )

    if selected == "Moving Average":
        short_window = st.slider("Short Window", 5, 50, 20)
        long_window = st.slider("Long Window", 51, 250, 100)

    elif selected == "Momentum":
        window = st.slider("Momentum Window", 5, 100, 20)

    else:
        window = st.slider("Moving Average Window", 5, 100, 20)

        threshold = st.slider(
            "Standard Deviation Threshold",
            0.5,
            3.0,
            2.0,
            0.5
        )


if not ticker:
    st.error("Enter a stock ticker.")
    st.stop()


if start >= end:
    st.error("Start date must be before end date.")
    st.stop()


try:
    data = load_data(ticker, start, end)

except Exception as error:
    st.error(str(error))
    st.stop()


if len(data) < 2:
    st.error("Select a longer date range.")
    st.stop()


if selected == "Moving Average":
    signals = moving_average(
        data,
        short_window,
        long_window
    )

elif selected == "Momentum":
    signals = momentum(data, window)

else:
    signals = mean_reversion(data, window, threshold)


engine = Backtester(capital, fee / 100)
results = engine.run(data, signals)

benchmark_engine = Backtester(capital, fee / 100)
benchmark = benchmark_engine.run(data, buy_and_hold(data))

metrics = calculate_metrics(results, capital)
benchmark_metrics = calculate_metrics(benchmark, capital)

columns = st.columns(4)

columns[0].metric(
    "Final Portfolio",
    f"${metrics['Final Portfolio']:,.2f}"
)

columns[1].metric(
    "Total Return",
    f"{metrics['Total Return']:.2%}"
)

columns[2].metric(
    "Sharpe Ratio",
    f"{metrics['Sharpe Ratio']:.2f}"
)

columns[3].metric(
    "Maximum Drawdown",
    f"{metrics['Maximum Drawdown']:.2%}"
)

st.subheader("Portfolio Performance")

comparison = pd.DataFrame({
    selected: results["Portfolio"],
    "Buy and Hold": benchmark["Portfolio"]
})

st.line_chart(comparison)

st.subheader("Historical Stock Price")

st.line_chart(data["Close"])

st.subheader("Portfolio Drawdown")

running_max = results["Portfolio"].cummax().clip(lower=capital)
drawdown = results["Portfolio"] / running_max - 1

st.line_chart(drawdown * 100)

st.subheader("Performance Comparison")

summary = pd.DataFrame({
    selected: metrics,
    "Buy and Hold": benchmark_metrics
})

formatted = summary.copy().astype(object)

for metric in summary.index:
    if metric == "Final Portfolio":
        formatted.loc[metric] = summary.loc[metric].map(
            lambda value: f"${value:,.2f}"
        )

    elif metric == "Sharpe Ratio":
        formatted.loc[metric] = summary.loc[metric].map(
            lambda value: f"{value:.2f}"
        )

    else:
        formatted.loc[metric] = summary.loc[metric].map(
            lambda value: f"{value:.2%}"
        )

st.dataframe(formatted)

st.subheader("Trade History")

st.write(f"Number of transactions: {len(engine.trades)}")
st.write(f"Total fees: ${engine.trades['Fee'].sum():,.2f}")

st.dataframe(engine.trades)

st.download_button(
    "Download Backtest Results",
    results.to_csv(),
    file_name=f"{ticker}_backtest.csv",
    mime="text/csv"
)

st.download_button(
    "Download Trade History",
    engine.trades.to_csv(index=False),
    file_name=f"{ticker}_trades.csv",
    mime="text/csv"
)

st.caption(
    "Historical simulations do not guarantee future performance."
)