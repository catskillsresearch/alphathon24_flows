# region imports
from AlgorithmImports import *
from CalmarAlgorithm import CalmarAlgorithm
from io import StringIO
# endregion

class ETFAlgorithm(CalmarAlgorithm):

    def get_etf_industry(self):
        fn = 'ericson_df_etf_industry.csv'  
        S = self.object_store.read(fn)
        self.df_etf_industry = pd.read_csv(StringIO(S))

    def get_flow_ret_corr(self):
        fn = 'df_flow_ret_corr_ericson.csv'
        str = self.object_store.read(fn)
        self.df_flow_ret_corr = pd.read_csv(StringIO(str))

    def boilerplate(self, strategy, start, finish):
        self.set_start_date(2022, 1, 1)
        self.set_end_date(2022, 2, 1)
        self.starting_cash = 1_000_000_000
        self.set_cash(self.starting_cash)
        self.set_security_initializer(
            BrokerageModelSecurityInitializer(self.brokerage_model, FuncSecuritySeeder(self.get_last_known_prices))
        )
        self.universe_settings.resolution = Resolution.DAILY
        self.get_etf_industry()
        self.get_flow_ret_corr()
        self.restrict_to = self.df_flow_ret_corr.Ticker.unique()
        self.strategy = strategy
        ss = str(self.strategy)
        sd = str(self.start_date)[0:10].replace('-','')
        se = str(self.end_date)[0:10].replace('-','')
        self.set_name(f"{ss} {sd}-{se}")

    def __init__(self):
        super().__init__()
