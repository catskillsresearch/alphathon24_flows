# region imports
from AlgorithmImports import *
from FlowStrat import FlowStrat
from ETFAlgorithm import ETFAlgorithm
# endregion

class ETFGFundFlowsAlgorithm(ETFAlgorithm):

    def initialize(self):
        strat = FlowStrat.TOP10_NAV_LONG
        finish = (2022,1,17)
        self.boilerplate(strat, *finish)
        self.set_stop_percentage(strat)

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
        super().on_data(data)
        if self.strategy == FlowStrat.TOP10_NAV_LONG_FLOWS_NEG_STOP5:
            self.set_stop_loss(data)

    def __init__(self):
        super().__init__()

    def set_stop_percentage(self, strat):
        if strat in [FlowStrat.TOP10_NAV_LONG_FLOWS_NEG_STOP5, FlowStrat.TOP10_NAV_LONG_FLOWS_POS_STOP5]:
            pct = 0.05
        elif strat in [FlowStrat.TOP10_NAV_LS_FLOWS_POSNEG_STOP2, FlowStrat.TOP10_NAV_LS_FLOWS_NEGPOS_STOP2]:
            pct = 0.02
        else:
            return
        self.stop_loss_percentage = pct
