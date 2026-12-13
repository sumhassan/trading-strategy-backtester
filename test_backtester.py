
import pandas as pd
import pytest

from backtester import Backtester
from strategies import moving_average, momentum, mean_reversion
from metrics import total_return, maximum_drawdown


def sample_data():
    dates = pd.date_range("2025-01-01", periods=4)

    return pd.DataFrame({
        "Open": [100, 110, 120, 130],
        "Close": [100, 110, 120, 130]
    }, index=dates)


def test_no_trades():
    data = sample_data()
    signals = pd.Series([0, 0, 0, 0], index=data.index)

    engine = Backtester(1000, 0)
    results = engine.run(data, signals)

    assert results["Portfolio"].iloc[-1] == 1000
    assert len(engine.trades) == 0


def test_buy_and_hold():
    data = sample_data()
    signals = pd.Series([1, 1, 1, 1], index=data.index)

    engine = Backtester(1000, 0)
    results = engine.run(data, signals)

    expected = (1000 / 110) * 130

    assert results["Portfolio"].iloc[-1] == pytest.approx(expected)
    assert len(engine.trades) == 1


def test_buy_and_sell():
    data = sample_data()
    signals = pd.Series([1, 0, 0, 0], index=data.index)

    engine = Backtester(1000, 0)
    results = engine.run(data, signals)

    expected = (1000 / 110) * 120

    assert results["Portfolio"].iloc[-1] == pytest.approx(expected)
    assert results["Shares"].iloc[-1] == 0
    assert len(engine.trades) == 2


def test_transaction_fees():
    data = sample_data()
    signals = pd.Series([1, 0, 0, 0], index=data.index)

    engine = Backtester(1000, 0.01)
    results = engine.run(data, signals)

    shares = (1000 / 1.01) / 110
    expected = shares * 120 * 0.99

    assert results["Portfolio"].iloc[-1] == pytest.approx(expected)


def test_no_lookahead_bias():
    data = sample_data()
    signals = pd.Series([1, 1, 1, 1], index=data.index)

    engine = Backtester(1000, 0)
    results = engine.run(data, signals)

    assert results["Shares"].iloc[0] == 0
    assert engine.trades["Date"].iloc[0] == data.index[1]
    assert engine.trades["Price"].iloc[0] == 110


def test_repeated_signals():
    data = sample_data()
    signals = pd.Series([1, 1, 1, 1], index=data.index)

    engine = Backtester(1000, 0)
    engine.run(data, signals)

    assert len(engine.trades) == 1


def test_invalid_capital():
    with pytest.raises(ValueError):
        Backtester(-1000)


def test_invalid_fee():
    with pytest.raises(ValueError):
        Backtester(1000, -0.01)


def test_invalid_signals():
    data = sample_data()
    signals = pd.Series([0, 2, 0, 1], index=data.index)

    with pytest.raises(ValueError):
        Backtester().run(data, signals)


def test_moving_average():
    data = sample_data()
    signals = moving_average(data, 2, 3)

    assert signals.tolist() == [0, 0, 1, 1]


def test_momentum():
    data = sample_data()
    signals = momentum(data, 1)

    assert signals.tolist() == [0, 1, 1, 1]


def test_mean_reversion():
    prices = [100, 100, 80, 79, 100]

    data = pd.DataFrame({
        "Close": prices
    })

    signals = mean_reversion(data, 3, 1)

    assert signals.tolist() == [0, 0, 1, 1, 0]


def test_total_return():
    portfolio = pd.Series([1000, 1100, 1200])

    assert total_return(portfolio, 1000) == pytest.approx(0.2)


def test_maximum_drawdown():
    portfolio = pd.Series([1000, 1200, 900, 1100])

    assert maximum_drawdown(portfolio, 1000) == pytest.approx(0.25)
