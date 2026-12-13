Algorithmic trading strategy backtester 
-----------------------------------------
This is a modular backtesting framework written in Python. This framework allows you to evaluate algorithmic trading strategies using historic market data.

Features included
-------------------
- Historial market data retrieval
- Strategies include moving average crossover, momentum and mean reversion
- Transaction costs are modelled.
- Buy and hold benchmark comparison
- Interactive Streamlit dashboard
- CSV export of portfolio performance and trade history

Technologies used
-------------------
Python, Pandas, NumPy, Matplotlib, yfinance, Streamlit and pytest

Performance metrics
--------------------
- Total return
- Annualised return
- Annualised volatility
- Sharpe ratio
- Maximum drawdown
- Transaction costs

Limitations
------------
This model does not account for liquidity constraints, taxes or market impact. Historical prices are used and the default risk-free rate is zero. Open positions are valued at the final closing price instead of being automatically liquidated. Historical performance does not guarantee future results.