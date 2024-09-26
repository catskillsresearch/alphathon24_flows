# region imports
from AlgorithmImports import *
# endregion

from list_csv_files_in_object_store import list_csv_files_in_object_store
from io import StringIO

def get_df_fund_flows(qb, symbols, fn):
    fns = list_csv_files_in_object_store(qb, 'etfg_fundflow_us/')
    flow_dfs = []
    for fn in fns:
        flows = qb.object_store.read(fn)
        df = pd.read_csv(StringIO(flows), header=None)
        df.columns=['ETFGDate', 'Date', 'Ticker', 'FundSharesOutstanding', 'NAV', 'NetDailyFlow']
        flow_dfs.append(df)
    df_fund_flow = pd.concat(flow_dfs)
    df_fund_flow = df_fund_flow[df_fund_flow.Ticker.isin(symbols)]
    fn = 'df_fund_flow_ericson.csv'
    sdf = df_fund_flow.to_csv()
    qb.object_store.save(fn, sdf)
    return df_fund_flow
