Process including manual steps
==============================

The process involves the following steps. Steps currently manual are marked:

* **Form the Investable Universe**
  * *Coarse filter*. Filter ETFs by AUM, then exclude leveraged or derivative product ETFs [Manual]
  * *Fine filter*.  Obtain flows and returns for the historical period.  Filter to funds with statistically significant correlation in the historical period
* **Compute the 20 day flow to 1D forward return correlation.**  [Manual]  We precomputed this for the backtesting period and saved it in the Object STore as a dataframe. This could be replaced by in-algo computation of this correlation assuming 20 bars of prior data available and accessible.  We didn't know QuantConnect well enough to implement this

* **Backtesting.**  (Automatic.)  Remaining elements of the strategy are computed bar by bar in main.py.
