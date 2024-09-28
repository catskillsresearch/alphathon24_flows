# region imports
from AlgorithmImports import *
from io import StringIO
from fund_flow import FundFlow
from FlowStrat import FlowStrat
from CalmarAlgorithm import CalmarAlgorithm
# endregion

class ETFAlgorithm(CalmarAlgorithm):

    def get_etf_industry(self):
        fn = 'ericson_df_etf_industry.csv'  
        S = self.object_store.read(fn)
        self.df_etf_industry = pd.read_csv(StringIO(S))

    def boilerplate(self, strategy, yyyy, mm, dd):
        self.set_start_date(2022, 1, 1)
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
        self.set_name(str(self.strategy))

    def __init__(self):
        super().__init__()

class ETFGFundFlowsAlgorithm(ETFAlgorithm):

    def initialize(self):
        self.boilerplate(FlowStrat.TOP10_NAV_LONG, 2022, 1, 17)
        if self.strategy == FlowStrat.TOP10_NAV_LONG_FLOWS_POS_STOP5:
            self.stop_loss_percentage = 0.05

    def _select_assets(self, data):
        current_date = self.Time.date()
        self.debug(f'select_assets: {str(current_date)} strategy {str(self.strategy)}')
        etfs = list(sorted([etf for etf in data if etf.symbol in self.restrict_to and etf.nav > 0], key=lambda etf: etf.nav))
        if self.strategy == FlowStrat.TOP10_NAV_LONG_FLOWS_POS:
            etfs = [etf for etf in etfs if etf.fund_flow > 0]
        elif self.strategy == FlowStrat.TOP10_NAV_LONG_FLOWS_NEG:
            etfs = [etf for etf in etfs if etf.fund_flow < 0]
        elif self.strategy == FlowStrat.TOP10_NAV_LONG_FLOWS_NEG_STOP5:
            etfs = [etf for etf in etfs if etf.fund_flow < 0]
        symbols = [etf.symbol for etf in etfs][-10:]
        self.debug(f'{len(symbols)} symbols for {str(current_date)} uni {data[0].symbol} restr {self.restrict_to[0]}')
        pf = ' '.join([str(x) for x in symbols])
        self.debug(pf)
        return symbols

    def _rebalance(self):
        if not self._universe.selected:
            return
        symbols = [symbol for symbol in self._universe.selected if self.securities[symbol].price]
        if not symbols:
            return
        weight = 0.9 / len(symbols)
        for symbol in symbols:
            self.set_holdings(symbol, weight, True)

    def set_stop_loss(self, data):
        for symbol, security in self.securities.items():
            if security.invested:
                stop_price = security.price * 0.95
                self.stop_market_order(symbol, -security.holdings.quantity, stop_price)

    def on_data(self, data):
        CalmarAlgorithm.on_data(self, data)
        if self.strategy == FlowStrat.TOP10_NAV_LONG_FLOWS_NEG_STOP5:
            self.set_stop_loss(data)

    def __init__(self):
        super().__init__()
