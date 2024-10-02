# region imports
from AlgorithmImports import *
# endregion

from tqdm import tqdm

def aggregate_flows_and_returns_at_sector_level(etf_sector, df_ret, df_fund_flow):
    df_ret.columns = ['Date', 'Ticker', 'Ret2D', 'Close']
    df_ret_flow = pd.merge(df_fund_flow, df_ret, on = ['Date', 'Ticker'])
    sectors = []
    for key in etf_sector:
        sectors.extend([sector for sector in etf_sector[key]])
    sectors = list(set(sectors))
    sectors.sort()

    df_sector_ret_flow = []
    for ticker in tqdm(df_terms_correlated.symbol):
        for sector, factor in etf_sector[ticker].items():
            flows = df_ret_flow[df_ret_flow.Ticker == ticker]
            for i, row in flows.iterrows():
                df_sector_ret_flow.append((row.Date, 
                                            sector,
                                            row.FundSharesOutstanding * factor,
                                            row.NAV,
                                            row.NetDailyFlow * factor,
                                            row.Ret2D,
                                            row.Close))

    df_sector_ret_flow = pd.DataFrame(df_sector_ret_flow, 
            columns = ['Date', 'Sector', 'FundSharesOutstanding', 'NAV', 'NetDailyFlow', 'Ret2D', 'Close'])
    rows = []
    for sector in tqdm(sectors):
        df = df_sector_ret_flow[df_sector_ret_flow.Sector == sector].copy()
        dates = df.Date.unique()
        for date in dates:
            df1 = df[df.Date == date].copy()
            df1['sharenav'] = df1['FundSharesOutstanding'] * df1.NAV
            sumsharenav = df1['sharenav'].sum()
            df1['Ret'] = df1.Ret2D * df1['sharenav'] / sumsharenav
            df1 = df1[['Date', 'Sector', 'NetDailyFlow', 'Ret']]
            df2 = df1.groupby(['Date', 'Sector']).agg({
                    'NetDailyFlow': 'sum',
                    'Ret': 'sum'}).reset_index()
            rows.extend(df2.values.tolist())
    df_sector_flow = pd.DataFrame(rows, columns = ['Date', 'Sector', 'Flow', 'Ret'])
    return df_sector_flow
