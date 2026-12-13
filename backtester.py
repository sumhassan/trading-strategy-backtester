
import pandas as pd


class Backtester:
    def __init__(self, initial_capital=10000, fee_rate=0.001):
        if initial_capital <= 0:
            raise ValueError("Capital must be positive")

        if not 0 <= fee_rate < 1:
            raise ValueError("Invalid fee rate")

        self.initial_capital = initial_capital
        self.fee_rate = fee_rate
        self.trades = pd.DataFrame()

    def run(self, data, signals):
        if data.empty:
            raise ValueError("Market data is empty")

        if not data.index.is_monotonic_increasing:
            raise ValueError("Market data must be chronological")

        if not data.index.is_unique:
            raise ValueError("Duplicate market dates")

        if not signals.index.equals(data.index):
            raise ValueError("Signals and prices must have matching dates")

        if not signals.isin([0, 1]).all():
            raise ValueError("Signals must be 0 or 1")

        if (data[["Open", "Close"]] <= 0).any().any():
            raise ValueError("Prices must be positive")

        cash = self.initial_capital
        shares = 0.0

        positions = signals.shift(1, fill_value=0)

        records = []
        trades = []

        for date, row in data.iterrows():
            open_price = float(row["Open"])
            close_price = float(row["Close"])
            target = positions.loc[date]

            if target == 1 and shares == 0:
                trade_value = cash / (1 + self.fee_rate)
                fee = trade_value * self.fee_rate
                shares = trade_value / open_price
                cash = 0.0

                trades.append({
                    "Date": date,
                    "Action": "BUY",
                    "Price": open_price,
                    "Shares": shares,
                    "Fee": fee
                })

            elif target == 0 and shares > 0:
                trade_value = shares * open_price
                fee = trade_value * self.fee_rate
                cash += trade_value - fee

                trades.append({
                    "Date": date,
                    "Action": "SELL",
                    "Price": open_price,
                    "Shares": shares,
                    "Fee": fee
                })

                shares = 0.0

            portfolio_value = cash + shares * close_price

            records.append({
                "Date": date,
                "Cash": cash,
                "Shares": shares,
                "Close": close_price,
                "Portfolio": portfolio_value
            })

        results = pd.DataFrame(records).set_index("Date")

        results["Returns"] = results["Portfolio"].pct_change().fillna(0)

        self.trades = pd.DataFrame(
            trades,
            columns=["Date", "Action", "Price", "Shares", "Fee"]
        )

        return results
