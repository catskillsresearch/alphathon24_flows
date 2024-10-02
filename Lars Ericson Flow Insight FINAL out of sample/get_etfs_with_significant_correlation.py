# region imports
from AlgorithmImports import *
# endregion

from significant_correlations_for_lag import significant_correlations_for_lag

def get_etfs_with_significant_correlation(qb, fn, df_etf_industry, df_ret, df_fund_flow):
    dfsc = []
    for lag in [1,2,7,14,30]:
        df = significant_correlations_for_lag(lag, df_etf_industry, df_ret, df_fund_flow)
        plt.show()
        display(df)
        dfsc.append(df)
    df_etfs_significant_correlation = pd.concat(dfsc).sort_values(by=['ticker', 'lag']).sort_values(by='correlation')
    str = df_etfs_significant_correlation.to_csv()
    qb.object_store.save(fn, str)
    return df_etfs_significant_correlation
