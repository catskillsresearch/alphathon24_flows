Executive Summary
=================


We are given data on ETF fund flows and 1 day returns.  The question is whether fund flows predict forward returns.  We find that most funds do not have a statistically significant correlation with returns.  Those that do have a somewhat persistent correlation over periods of 1 day, 7 days and 2 weeks.

If we aggregate fund notionals by country, only a few countries have statistically significant correlation of flows and forward returns.  The bulk of fund notional, by 2 orders of magnitude, resides in the US. Hence we see little benefit in country diversification.

If we aggregate fund notional by sector, we find no statistically significant correlation between flows and forward returns by sector.

Looking back on the period 2020-mid 2022, we assess that 53 ETFs have historically statistically significant correlation (positive or negative) with flows.  Many funds have negative correlation.  We propose a strategy forward of mid-2022 using those 53 ETFs as the investable universe.

The strategy assesses the correlation over the prior 20 days from the trading day between the fund's flows and it's 1 day returns.  For practical reasons (backtesting is slow on QC as assets increase), we limit ourselves to 10 funds.  We take the 5 funds with highest AUM that have a positive correlation and the 5 funds with highest AUM that have a negative correlation and which have fund flows on that day.  We go long funds with positive correlation and positive flows or negative correlation and negative flows, and short funds with negative correlation and positive flows or positive correlation and negative flows.

As a risk management strategy, we seek to optimize the Calmar Ratio. For this we add a 5% stop loss which is revised each day.  The stop loss worsens performance including Calmar Ratio.

We assessed the strategy on two periods, 01JUL22-01OCT22 and 01OCT22-31DEC22.  On the first period we do well and on the second we do poorly.  For comparison we include the return on SPY as a benchmark.  The strategy appears to have negative beta to SPY.

The results are as follows, on notional of $1B:

.. csv-table:: Top 10 Highest NAV Flow Predicts Returns Strategy Results
   :file: flows.csv
   :header: "Time Period","Stop Loss","Sharpe Ratio","Calmar Ratio","Orders","Transaction Cost","P&L","Strat Return","SPY Return"

All code and results are available in QuantConnect project https://www.quantconnect.com/project/19651769.
