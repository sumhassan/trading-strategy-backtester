
import numpy as np


def total_return(portfolio, initial_capital):
    return portfolio.iloc[-1] / initial_capital - 1


def annualised_return(portfolio, initial_capital):
    years = (portfolio.index[-1] - portfolio.index[0]).days / 365.25

    if years <= 0:
        return np.nan

    return (portfolio.iloc[-1] / initial_capital) ** (1 / years) - 1


def annualised_volatility(returns):
    return returns.std() * np.sqrt(252)


def sharpe_ratio(returns, risk_free_rate=0):
    daily_risk_free = (1 + risk_free_rate) ** (1 / 252) - 1

    excess_returns = returns - daily_risk_free
    volatility = excess_returns.std()

    if volatility == 0 or np.isnan(volatility):
        return np.nan

    return excess_returns.mean() / volatility * np.sqrt(252)


def maximum_drawdown(portfolio, initial_capital):
    running_max = portfolio.cummax().clip(lower=initial_capital)
    drawdown = portfolio / running_max - 1

    return -drawdown.min()


def calculate_metrics(results, initial_capital):
    portfolio = results["Portfolio"]
    returns = results["Returns"].iloc[1:]

    return {
        "Final Portfolio": portfolio.iloc[-1],
        "Total Return": total_return(portfolio, initial_capital),
        "Annualised Return": annualised_return(portfolio, initial_capital),
        "Volatility": annualised_volatility(returns),
        "Sharpe Ratio": sharpe_ratio(returns),
        "Maximum Drawdown": maximum_drawdown(portfolio, initial_capital)
    }
