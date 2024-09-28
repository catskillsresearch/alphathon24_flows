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

    def boilerplate(self, strategy, yyyy, mm, dd):
        self.set_start_date(2022,1,1)
        self.set_end_date(yyyy, mm, dd) # 4/1 for full scenario
        self.starting_cash = 1_000_000_000
        self.set_cash(self.starting_cash)
        self.set_security_initializer(
            BrokerageModelSecurityInitializer(self.brokerage_model, FuncSecuritySeeder(self.get_last_known_prices))
        )
        self.universe_settings.resolution = Resolution.DAILY
        self.get_etf_industry()
        self.restrict_to = self.df_etf_industry.symbol.values
        self.strategy = strategy
        ss = str(self.strategy)
        sd = str(self.start_date)[0:10].replace('-','')
        se = str(self.end_date)[0:10].replace('-','')
        self.set_name(f"{ss} {sd}-{se}")

    def __init__(self):
        super().__init__()
