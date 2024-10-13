# region imports
from AlgorithmImports import *
from FlowStrat import FlowStrat, stop_percentage_of
from CalmarAlgorithm import CalmarAlgorithm
from io import StringIO
from fund_flow import FundFlow
# endregion

class ETFGFundFlowsAlgorithm(CalmarAlgorithm):

    def initialize(self):
        self.strategy = FlowStrat.TOP10_NAV_LONG
        # historical_cutoff for universe calibration was 20220701, so don't trade before that to avoid future information
        self.set_start_date(2022, 7, 1)
        self.set_end_date(2022, 8, 1)
        self.starting_cash = 1_000_000_000
        self.set_cash(self.starting_cash)
        self.set_security_initializer(
            BrokerageModelSecurityInitializer(self.brokerage_model, FuncSecuritySeeder(self.get_last_known_prices))
        )
        self.universe_settings.resolution = Resolution.DAILY
        self._universe = self.add_universe(FundFlow, 'FundFlow', Resolution.DAILY, self._select_assets)
        spy = Symbol.create('SPY', SecurityType.EQUITY, Market.USA)
        self.schedule.on(
            self.date_rules.every_day(spy),
            self.time_rules.before_market_open(spy, 10), self._rebalance)
        self.get_etf_industry()
        self.get_flow_ret_corr()
        self.restrict_to = self.df_flow_ret_corr.Ticker.unique()
        self.set_strategy_name()
        self.set_stop_percentage(self.strategy)

    def set_strategy_name(self):
        ss = str(self.strategy)
        sd = str(self.start_date)[0:10].replace('-','')
        se = str(self.end_date)[0:10].replace('-','')
        self.set_name(f"{ss} {sd}-{se}")

    def _select_assets(self, data):
        current_date = self.Time.date()
        self.etfs = list(sorted([etf for etf in data if etf.symbol.value in self.restrict_to and etf.nav > 0], key=lambda etf: etf.nav))
        #self.etfs = self.etfs[-4:]
        if self.strategy in [FlowStrat.TOP10_NAV_LONG_FLOWS_NEG, FlowStrat.TOP10_NAV_LONG_FLOWS_NEG_STOP5]:
            self.etfs = [etf for etf in self.etfs if etf.fund_flow < 0]
            self.debug(f'a {len(self.etfs)}')
        elif self.strategy in [FlowStrat.TOP10_NAV_LONG_FLOWS_POS_STOP5, FlowStrat.TOP10_NAV_LONG_FLOWS_POS]:
            self.etfs = [etf for etf in self.etfs if etf.fund_flow > 0]
            self.debug(f'b {len(self.etfs)}')
        elif self.strategy in [FlowStrat.TOP10_NAV_LS_FLOWS_POSNEG_STOP5, FlowStrat.TOP10_NAV_LS_FLOWS_NEGPOS_STOP5]:
            top_5_positive_flow = [etf for etf in self.etfs if etf.fund_flow > 0][-5:]
            top_5_negative_flow = [etf for etf in self.etfs if etf.fund_flow < 0][-5:]
            self.etfs = top_5_positive_flow + top_5_negative_flow
            self.debug(f'c {len(self.etfs)}')
        self.etfs = self.etfs[-4:]
        self.debug(f'd {len(self.etfs)}')
        symbols = [etf.symbol for etf in self.etfs]
        self.debug(f'{len(symbols)} symbols for {str(current_date)} uni {data[0].symbol} restr {self.restrict_to[0]}')
        return symbols

    def _rebalance(self):
        if not self._universe.selected:
            return
        n = len(self._universe.selected)
        symbols = [symbol for symbol in self._universe.selected if self.securities[symbol].price]
        if not symbols:
            return
        if self.strategy in [FlowStrat.TOP10_NAV_LS_FLOWS_POSNEG_STOP5, FlowStrat.TOP10_NAV_LS_FLOWS_NEGPOS_STOP5]:
            top_5_positive_flow = [etf for etf in self.etfs if etf.fund_flow > 0]
            top_5_negative_flow = [etf for etf in self.etfs if etf.fund_flow < 0]
            if self.strategy == FlowStrat.TOP10_NAV_LS_FLOWS_POSNEG_STOP5:
                pos, neg = top_5_positive_flow, top_5_negative_flow
            else:
                neg, pos = top_5_positive_flow, top_5_negative_flow
            weight = 0.9 / len(pos)
            for etf in pos:
                self.set_holdings(etf.symbol, weight, True)
            weight = 0.9 / len(neg)
            for etf in neg:
                self.set_holdings(etf.symbol, -weight, True)
        else:
            weight = 0.9 / len(symbols)
            for symbol in symbols:
                self.set_holdings(symbol, weight, True)

    def on_data(self, data):
        self.debug('on_data')
        super().on_data(data)
        self.set_stop_percentage(data)

    def set_stop_percentage(self, data):
        self.stop_loss_percentage = stop_percentage_of(self.strategy)
        if self.stop_loss_percentage is None:
            return
        for symbol, security in self.securities.items():
            if security.invested: 
                pm = -1. if security.holdings.quantity > 0 else 1.
                stop_price = security.price * (1 + pm * self.stop_loss_percentage)
                self.stop_market_order(symbol, -security.holdings.quantity, stop_price)
                self.debug(f'stop {symbol} {security.holdings.quantity} @ {stop_price}')

    def get_etf_industry(self):
        fn = 'ericson_df_etf_industry.csv'  
        S = self.object_store.read(fn)
        self.df_etf_industry = pd.read_csv(StringIO(S))

    def get_flow_ret_corr(self):
        fn = 'df_flow_ret_corr_ericson.csv'
        str = self.object_store.read(fn)
        self.df_flow_ret_corr = pd.read_csv(StringIO(str))

    def __init__(self):
        super().__init__()
