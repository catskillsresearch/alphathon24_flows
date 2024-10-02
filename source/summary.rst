Summary
=======

The strategy assesses the correlation over the prior 20 days from the trading day between the fund's flows and it's 1 day returns.  For practical reasons (backtesting is slow on QC as assets increase), we limit ourselves to 10 funds.  We take the 5 funds with highest AUM that have a positive correlation and the 5 funds with highest AUM that have a negative correlation and which have fund flows on that day.  We go long funds with positive correlation and positive flows or negative correlation and negative flows, and short funds with negative correlation and positive flows or positive correlation and negative flows.
