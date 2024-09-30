Strategy based on prediction of 1 day returns from today fund flows
===================================================================

Our investable universe is 53 funds with material correlation to flows 130 business days prior to the trading period.

Our strategy measures the correlation over the prior 20 days from the trading day between the fund's flows and it's 1 day returns, for each day in the trading period.

We test two trading periods, JUL-OCT 22 and OCT-DEC 22. 

For backtesting speed reasons we limit ourselves at each time step to 10 funds.

We take

* 5 funds with highest AUM that have a positive correlation
* 5 funds with highest AUM that have a negative correlation and which have fund flows on that day.

We go

* Long funds with positive correlation and positive flows or negative correlation and negative flows
* Short funds with negative correlation and positive flows or positive correlation and negative flows.
