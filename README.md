# alphathon24_flows
# SQA Alphathon 2024 Fund Flows question

## Task definition

We are being asked to produce a function which measures the flows of all the ETFs and forecasts returns as a function of flow.  Your task is to 

1. Disaggregate holdings of the ETF to the country level, 
2. Then aggregate flows at the country level, 
3. Then use the aggregated flow metric by country (or sector) to construct your flow metric by chosen ETFs

## Strategy constraints

None

## Notional

$1B

## In-sample period, out of sample period

### Test/train period

Up to 31AUG24

### Validation period

SEP24

## Sample projects

lease see the demonstration code below ingesting all your data and applying basic strategies to it - 

1. Selecting Top ETFs by Returns
- [Project](https://www.quantconnect.com/project/19454436)
- [Backtest](https://www.quantconnect.com/terminal/processCache/?request=embedded_backtest_6dff47fdd37b708f3de8f9f156770e4a.html)

2. Selecting Constituents of Top ETFs by Returns
- [Project](https://www.quantconnect.com/project/19453993)
- [Backtest](https://www.quantconnect.com/terminal/processCache/?request=embedded_backtest_7c06be2e3c1ca674ed7959851d75c857.html)

3. Fund Flows
- [Project](https://www.quantconnect.com/terminal/processCache/?request=embedded_backtest_71628f62614dda8256dc32d6eaf729d3.html)

4. Fund Flows and Returns
- [Project](https://www.quantconnect.com/terminal/processCache/?request=embedded_backtest_f8aaf4a2a481017f1967cf68d7ab2115.html)

5. Import all the ETFG/Principal data available and prints data frames for you to explore. Prices for the assets found are also imported in parallel.
- [Project](https://www.quantconnect.com/terminal/processCache/?request=embedded_backtest_cac826c43ab532ef84fc5edb153c024e.html)

## Trading costs

You mention the simple linear transaction cost model.  Can you specify some parameters for that which give realistic costs for institutional trading?

A moderately more complicated trading cost model would be something non-linear, which would capture the size and volume dynamics.  An example of this may be something like the ACE cost curve.

A more complicated forecast would require a number of datapoints which are specific to the signal itself, including expected time to event realization, alpha duration and alpha decay.  Because transaction costs scale non linearly across time/volume you need to have some idea how *fast* you would like to trade your idea - speed of trading matters greatly of you need to put $50m to work by the end of the day versus the end of the week.  Further, this effect is not directly measurable, because it is not possible to measure the impact of *not* trading.  

This is very similar to the analogy of going to the supermarket and finding the cost of 5 oranges - very easy to quantify, whereas if you wanted 5 million oranges, there would be a lot more stipulation around how quickly they need to be delivered.

