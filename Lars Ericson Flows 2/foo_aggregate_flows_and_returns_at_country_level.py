# region imports
from AlgorithmImports import *
# endregion

from tqdm import tqdm

def aggregate_flows_and_returns_at_country_level(etf_country, df_ret, df_fund_flow):
    df_ret.columns = ['Date', 'Ticker', 'Ret2D', 'Close']
    df_ret_flow = pd.merge(df_fund_flow, df_ret, on = ['Date', 'Ticker'])
    countries = []
    for key in etf_country:
        countries.extend([country for country in etf_country[key]])
    countries = list(set(countries))
    countries.sort()

    df_country_ret_flow = []
    print("Step 1")
    for ticker in tqdm(df_ret.Ticker):
        for country, factor in etf_country[ticker].items():
            flows = df_ret_flow[df_ret_flow.Ticker == ticker]
            for i, row in flows.iterrows():
                df_country_ret_flow.append((row.Date, 
                                            country,
                                            row.FundSharesOutstanding * factor,
                                            row.NAV,
                                            row.NetDailyFlow * factor,
                                            row.Ret2D,
                                            row.Close))

    df_country_ret_flow = pd.DataFrame(df_country_ret_flow, 
            columns = ['Date', 'Country', 'FundSharesOutstanding', 'NAV', 'NetDailyFlow', 'Ret2D', 'Close'])
    rows = []
    print("Step 2")
    for country in tqdm(countries):
        df = df_country_ret_flow[df_country_ret_flow.Country == country].copy()
        dates = df.Date.unique()
        for date in dates:
            df1 = df[df.Date == date].copy()
            df1['sharenav'] = df1['FundSharesOutstanding'] * df1.NAV
            sumsharenav = df1['sharenav'].sum()
            df1['Ret'] = df1.Ret2D * df1['sharenav'] / sumsharenav
            df1 = df1[['Date', 'Country', 'NetDailyFlow', 'Ret']]
            df2 = df1.groupby(['Date', 'Country']).agg({
                    'NetDailyFlow': 'sum',
                    'Ret': 'sum'}).reset_index()
            rows.extend(df2.values.tolist())
    df_country_flow = pd.DataFrame(rows, columns = ['Date', 'Country', 'Flow', 'Ret'])
    return df_country_flow
