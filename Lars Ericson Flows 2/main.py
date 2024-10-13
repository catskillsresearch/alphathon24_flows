# region imports
from AlgorithmImports import *
from FlowStrat import FlowStrat, stop_percentage_of
from ETFAlgorithm import ETFAlgorithm
from fund_flow import FundFlow
# endregion

class ETFGFundFlowsAlgorithm(ETFAlgorithm):

    def initialize(self):
        strat = FlowStrat.TOP10_NAV_LONG
        self.historical_cutoff = 20220701  # FYI
        start = (2023,1,1)
        finish = (2023,1,10)
        self.boilerplate(strat, start, finish)
        self._universe = self.add_universe(FundFlow, 'FundFlow', Resolution.DAILY, self._select_assets)
        self.set_stop_percentage(strat)
        spy = Symbol.create('SPY', SecurityType.EQUITY, Market.USA)
        self.schedule.on(
            self.date_rules.every_day(spy),
            self.time_rules.before_market_open(spy, 10), self._rebalance)

    def _select_assets(self, data):
        current_date = self.Time.date()
        self.debug(f'select_assets: {str(current_date)[0:10]} strategy {str(self.strategy)}')
        # self.etfs = list(sorted([etf for etf in data if etf.symbol.split(' ')[0] in self.restrict_to and etf.nav > 0], key=lambda etf: etf.nav))
        self.etfs = [x for x in data][0:4]
        foo = ' '.join([x.symbol.value for x in self.etfs])
        self.debug(f'foo {foo} bar {len(self.restrict_to)}')
        if self.strategy in [FlowStrat.TOP10_NAV_LONG_FLOWS_NEG, FlowStrat.TOP10_NAV_LONG_FLOWS_NEG_STOP5]:
            self.etfs = [etf for etf in self.etfs if etf.fund_flow < 0]
        elif self.strategy in [FlowStrat.TOP10_NAV_LONG_FLOWS_POS_STOP5, FlowStrat.TOP10_NAV_LONG_FLOWS_POS]:
            self.etfs = [etf for etf in self.etfs if etf.fund_flow > 0]
        elif self.strategy in [FlowStrat.TOP10_NAV_LS_FLOWS_POSNEG_STOP5, FlowStrat.TOP10_NAV_LS_FLOWS_NEGPOS_STOP5]:
            top_5_positive_flow = [etf for etf in self.etfs if etf.fund_flow > 0][-5:]
            top_5_negative_flow = [etf for etf in self.etfs if etf.fund_flow < 0][-5:]
            self.etfs = top_5_positive_flow + top_5_negative_flow
        self.etfs = self.etfs[-10:]
        symbols = [etf.symbol for etf in self.etfs]
        self.debug(f'{len(symbols)} symbols for {str(current_date)} uni {data[0].symbol} restr {self.restrict_to[0]}')
        pf = ' '.join([str(x) for x in symbols])
        self.debug(pf)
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

    def __init__(self):
        super().__init__()
