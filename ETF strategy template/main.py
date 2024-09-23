# region imports
from AlgorithmImports import *

from etf_return import ETFReturn
# endregion

class PrincipalETFReturnUniverseAlgorithm(QCAlgorithm):

    def initialize(self):
        self.set_start_date(2022, 1, 1)
        self.set_end_date(2022, 1, 14) # quick test
        self.set_cash(100_000_000)
        self.settings.minimum_order_margin_portfolio_percentage = 0
        self.universe_settings.resolution = Resolution.HOUR
        self.universe_settings.asynchronous = True
        self.set_security_initializer(BrokerageModelSecurityInitializer(self.brokerage_model, FuncSecuritySeeder(self.get_last_known_prices)))
        self._universe = self.add_universe(ETFReturn, 'ETFReturn', Resolution.DAILY, self._select_assets)
        spy = Symbol.create('SPY', SecurityType.EQUITY, Market.USA)
        self.schedule.on(self.date_rules.month_start(spy), self.time_rules.after_market_open(spy, 30), self._rebalance)

    def _select_assets(self, data):
        return [
            etf.symbol 
            for etf in sorted(
                [x for x in data if len(x.symbol.value) <= 3], 
                key=lambda etf: etf.trailing_1d_return
            )[-5:]
        ]

    def _rebalance(self):
        if not self._universe.selected:
            return
        symbols = [symbol for symbol in self._universe.selected if self.securities[symbol].price]
        if not symbols:
            return
        weight = 1 / len(symbols)
        self.set_holdings([PortfolioTarget(symbol, weight) for symbol in symbols], True)
