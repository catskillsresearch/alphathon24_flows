# region imports
from AlgorithmImports import *
from io import StringIO 
from etf_industry import ETFIndustry
# endregion

def get_tickers_in_scope(qb, fn):
    """
    * Get ETF industry data
    * Exclude smaller, less relevant ETFs, such as the bottom 10% by NAV. This approach helps narrow the focus to more significant and impactful data. 
    * Exclude funds unlikely to have predictive value for institutional flows (e.g., thematic or highly leveraged ETFs).
    """
    etf_industry = qb.add_data(ETFIndustry, 'ETFIndustry').symbol
    df_etf_industry = qb.history(etf_industry, datetime(2022, 1, 2), datetime(2022, 1, 4), Resolution.DAILY)
    df_etf_industry = df_etf_industry[df_etf_industry.asset_class == 'Equity'].reset_index()
    df_etf_industry = df_etf_industry[["symbol", "asset_class","aum","avg_daily_trading_volume","bid_ask_spread","category","currency_exposure",
        "description","development_class","focus","geographic_exposure","inception_date","industry_exposure","industry_group_exposure",
        "is_active","is_etn","is_levered","issuer","lead_market_maker","levered_amount","listing_exchange","management_fee","maturity_exposure",
        "net_expenses","num_holdings","options_available","options_volume","other_expenses","portfolio_manager","primary_benchmark","put_call_ratio",
        "put_volume","region","sector_exposure","short_interest","subadvisor","subindustry_exposure","tax_classification","total_expenses",
        "transfer_agent","trustee"]]
    df_etf_industry = df_etf_industry[df_etf_industry.avg_daily_trading_volume.notna()]
    df_etf_industry = df_etf_industry[["symbol", "asset_class","aum","avg_daily_trading_volume","bid_ask_spread","category","currency_exposure","description",
        "development_class","focus","geographic_exposure","inception_date","industry_group_exposure","is_etn","levered_amount","management_fee",
        "maturity_exposure","net_expenses","num_holdings","options_available","options_volume","other_expenses","primary_benchmark",
        "put_call_ratio","put_volume","region","sector_exposure","short_interest","subindustry_exposure","total_expenses"]]
    df_etf_industry = df_etf_industry[df_etf_industry["options_available"].notna()]
    df_etf_industry = df_etf_industry[["symbol","aum","avg_daily_trading_volume","bid_ask_spread","category","currency_exposure","description",
        "development_class","focus","geographic_exposure","industry_group_exposure","is_etn","levered_amount","management_fee",
        "maturity_exposure","net_expenses","num_holdings","options_volume","other_expenses","primary_benchmark","put_call_ratio",
        "put_volume","region","sector_exposure","short_interest","subindustry_exposure","total_expenses"]]
    df_etf_industry = df_etf_industry[df_etf_industry.put_call_ratio.notna()]
    ### Exclude bottom 10% by NAV
    aum = df_etf_industry['aum'].values
    aum.sort()
    pct10 = aum[int(len(aum)*.1)]
    aum = aum[int(len(aum)*.1):]
    plt.plot(aum)
    df_etf_industry = df_etf_industry[df_etf_industry.aum > pct10]
    df_etf_industry = df_etf_industry.sort_values(by='aum').reset_index()
    ### Exclude thematic or highly leveraged ETFs
    df_etf_industry = df_etf_industry[df_etf_industry.levered_amount.isnull()]
    syms = df_etf_industry.to_csv()
    qb.object_store.save(fn, syms)
    return df_etf_industry
