
import pandas as pd


def moving_average(data, short_window=20, long_window=50):
    if not 0 < short_window < long_window:
        raise ValueError("Invalid moving average windows")

    short_ma = data["Close"].rolling(short_window).mean()
    long_ma = data["Close"].rolling(long_window).mean()

    signals = (short_ma > long_ma).astype(int)

    return signals


def momentum(data, window=20):
    if window < 1:
        raise ValueError("Window must be positive")

    returns = data["Close"].pct_change(window)

    signals = (returns > 0).astype(int)

    return signals


def mean_reversion(data, window=20, threshold=2):
    if window < 2 or threshold <= 0:
        raise ValueError("Invalid mean reversion parameters")

    average = data["Close"].rolling(window).mean()
    std = data["Close"].rolling(window).std()

    lower_band = average - threshold * std

    signals = pd.Series(0, index=data.index)
    position = 0

    for i in range(len(data)):
        price = data["Close"].iloc[i]

        if price < lower_band.iloc[i]:
            position = 1
        elif price >= average.iloc[i]:
            position = 0

        signals.iloc[i] = position

    return signals


def buy_and_hold(data):
    return pd.Series(1, index=data.index)
