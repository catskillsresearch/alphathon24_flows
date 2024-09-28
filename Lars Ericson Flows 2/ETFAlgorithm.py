# region imports
from AlgorithmImports import *
from CalmarAlgorithm import CalmarAlgorithm
from fund_flow import FundFlow
from io import StringIO
# endregion

class ETFAlgorithm(CalmarAlgorithm):

    def get_etf_industry(self):
        fn = 'ericson_df_etf_industry.csv'  
        S = self.object_store.read(fn)
        self.df_etf_industry = pd.read_csv(StringIO(S))

    def boilerplate(self, strategy, yyyy, mm, dd):
        self.set_start_date(2022,1,1)
        self.set_end_date(yyyy, mm, dd) # 4/1 for full scenario
        self.starting_cash = 1_000_000_000
        self.set_cash(self.starting_cash)
        self.set_security_initializer(
            BrokerageModelSecurityInitializer(self.brokerage_model, FuncSecuritySeeder(self.get_last_known_prices))
        )
        self.universe_settings.resolution = Resolution.DAILY
        self._universe = self.add_universe(FundFlow, 'FundFlow', Resolution.DAILY, self._select_assets)
        spy = Symbol.create('SPY', SecurityType.EQUITY, Market.USA)
        self.get_etf_industry()
        self.restrict_to = self.df_etf_industry.symbol.values
        self.schedule.on(
            self.date_rules.every_day(spy),
            self.time_rules.before_market_open(spy, 10), self._rebalance)
        self.strategy = strategy
        self.set_name(f'{str(self.strategy)} {str(self.start_date)[0:10]}-{str(self.end_date)[0:10]}')

    def __init__(self):
        super().__init__()
