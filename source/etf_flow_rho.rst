ETFs with statistically significant correlation of flows to expected forward returns
====================================================================================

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

