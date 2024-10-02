ETFs with statistically significant correlation of flows to expected forward returns
====================================================================================

Question
--------
We are given data on ETF fund flows and 1 day returns.  The question is whether fund flows predict forward returns.

Investigation
-------------

We compute ETF correlation of 1D forward returns to 0D flows for flow data from 31DEC21 (the earliest we have available) to 01JUL22.  This gives us 130 rows per ticker.

By statistically significant, we mean a Pearson correlation coefficient with a :math:`p`-value of 0.05 or less. The correlations tend to stay in range of [-0.3,0.3].

The following table shows the number of ETFs out of 186 that have statistically significant correlation for given time lags tested for 130 business days of data

.. csv-table:: Statistically significant ETF correlations of flow to return for different return periods
   :file: etf_corrs.csv
   :header: "Number of Exchange Traded Funds", "Return period(days)"

The following displays give details for different return periods.

.. image:: etfs_corr_1d.png
   :width: 400

.. image:: etfs_corr_2d.png
   :width: 400

.. image:: etfs_corr_7d.png
   :width: 400

.. image:: etfs_corr_14d.png
   :width: 400

.. image:: etfs_corr_30d.png
   :width: 400

Conclusions
-----------

We find that most funds do not have a statistically significant correlation with returns.  Those that do have a somewhat persistent correlation over periods of 1 day, 7 days and 2 weeks.

If we aggregate fund notionals by country, only a few countries have statistically significant correlation of flows and forward returns.  The bulk of fund notional, by 2 orders of magnitude, resides in the US. Hence we see little benefit in country diversification.

If we aggregate fund notional by sector, we find no statistically significant correlation between flows and forward returns by sector.

Looking back on the period 2020-mid 2022, we assess that 53 ETFs have historically statistically significant correlation (positive or negative) with flows.  Many funds have negative correlation.  We propose a strategy forward of mid-2022 using those 53 ETFs as the investable universe.

