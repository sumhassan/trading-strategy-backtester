
import pandas as pd
import matplotlib.pyplot as plt

from data import get_data
from strategies import moving_average, momentum, mean_reversion, buy_and_hold
from backtester import Backtester
from metrics import calculate_metrics


def main():
    ticker = "AAPL"
    start = "2020-01-01"
    end = "2025-01-01"

    initial_capital = 10000
    fee_rate = 0.001

    data = get_data(ticker, start, end)

    strategies = {
        "Moving Average": moving_average(data),
        "Momentum": momentum(data),
        "Mean Reversion": mean_reversion(data),
        "Buy and Hold": buy_and_hold(data)
    }

    all_results = {}
    all_metrics = {}

    for name, signals in strategies.items():
        engine = Backtester(initial_capital, fee_rate)

        results = engine.run(data, signals)
        metrics = calculate_metrics(results, initial_capital)

        metrics["Trades"] = len(engine.trades)
        metrics["Total Fees"] = engine.trades["Fee"].sum()

        all_results[name] = results
        all_metrics[name] = metrics

        filename = name.lower().replace(" ", "_")

        results.to_csv(f"{filename}_results.csv")
        engine.trades.to_csv(f"{filename}_trades.csv", index=False)

    summary = pd.DataFrame(all_metrics).T

    print("\nBACKTEST RESULTS\n")

    for name, row in summary.iterrows():
        print(name)
        print(f"Final Portfolio: ${row['Final Portfolio']:,.2f}")
        print(f"Total Return: {row['Total Return']:.2%}")
        print(f"Annualised Return: {row['Annualised Return']:.2%}")
        print(f"Volatility: {row['Volatility']:.2%}")
        print(f"Sharpe Ratio: {row['Sharpe Ratio']:.2f}")
        print(f"Maximum Drawdown: {row['Maximum Drawdown']:.2%}")
        print(f"Trades: {int(row['Trades'])}")
        print(f"Total Fees: ${row['Total Fees']:,.2f}")
        print()

    summary.to_csv("summary.csv")

    plt.figure(figsize=(12, 6))

    for name, results in all_results.items():
        plt.plot(
            results.index,
            results["Portfolio"],
            label=name
        )

    plt.title(f"Trading Strategy Backtest - {ticker}")
    plt.xlabel("Date")
    plt.ylabel("Portfolio Value ($)")
    plt.legend()
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig("performance.png")
    plt.show()


if __name__ == "__main__":
    main()
