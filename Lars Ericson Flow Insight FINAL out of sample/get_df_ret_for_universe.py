# region imports
from AlgorithmImports import *
# endregion

def get_df_ret_for_universe(qb, symbols, fn):
    ret_2022 = qb.object_store.read('etf_returns_2022.txt')
    df_ret_2022 = pd.read_csv(StringIO(ret_2022), sep='|')
    ret_2023 = qb.object_store.read('etf_returns_2023.txt')
    df_ret_2023 = pd.read_csv(StringIO(ret_2023), sep='|')
    ret_2024 = qb.object_store.read('etf_returns_2024.txt')
    df_ret_2024 = pd.read_csv(StringIO(ret_2024), sep='|')
    df_ret = pd.concat([df_ret_2022, df_ret_2023, df_ret_2024])
    df_ret = df_ret[df_ret.TICKER.isin(symbols)]
    rets = df_ret.to_csv()
    qb.object_store.save(fn, rets)
    return df_ret
