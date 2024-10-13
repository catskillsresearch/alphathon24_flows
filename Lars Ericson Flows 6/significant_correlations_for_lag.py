# region imports
from AlgorithmImports import *
# endregion

# Your New Python File
from tqdm import tqdm
import numpy as np
from scipy.stats import pearsonr
from plot_empirical_distribution import plot_empirical_distribution

def significant_correlations_for_lag(lag, df_etf_industry, df_ret, df_fund_flow):
    # Calculate correlations and p-values
    tickers = []
    correlations = []
    p_values = []
    for ticker in tqdm(df_etf_industry.symbol):
        rets = df_ret[df_ret.TICKER==ticker]
        flows = df_fund_flow[df_fund_flow.Ticker == ticker].reset_index(drop=True)
        flows = flows[flows.Date.isin(rets.DATE)]
        rets = rets[rets.DATE.isin(flows.Date)]
        flows_rets = pd.merge(rets, flows, left_on = 'DATE', right_on = 'Date')
        F = flows_rets.NetDailyFlow.values[0:-lag]
        R = flows_rets.TRAILING_1D_RET.values[lag:]
        if np.any(np.isnan(F)) or np.any(np.isnan(R)):
            continue
        if len(F) == 0:
            continue

        rho, p_value = pearsonr(F, R)
        tickers.append(ticker)
        correlations.append(rho)
        p_values.append(p_value)

    # Determine significance
    significance_level = 0.05
    significant_correlations = [(ticker, lag, rho, p) for ticker, rho, p in zip(tickers, correlations, p_values) if p < significance_level]

    # Output results
    correlations.sort()
    print(f"Number of significant correlations (p < {significance_level}):", len(significant_correlations), 'out of', len(correlations))
    A = np.array([x for x in correlations if np.isfinite(x)])
    plot_empirical_distribution(A, f'ETF correlation of 0D flow with {lag}D return', 'Correlation')
    df = pd.DataFrame(significant_correlations, columns = ['ticker', 'lag', 'correlation', 'p-value']).sort_values('correlation')
    return df
