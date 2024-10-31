# region imports
from AlgorithmImports import *
# endregion
from typing import List
from Algorithm.framework.selection import ETFConstituentsUniverseSelectionModel
from Algorithm import QCAlgorithm
from datetime import timedelta
from QuantConnect.Data.universe_selection import universe_settings
class MultiETFConstituentsUniverseSelectionModel(ETFConstituentsUniverseSelectionModel):
    def __init__(self, etf_symbols: List[str], universe_settings: universe_settings = None) -> None:
        self.etf_symbols = etf_symbols
        self.universe_settings = universe_settings
        self.universe_filter_func = lambda constituents: [c.symbol for c in constituents]
        self.universes = [ETFConstituentsUniverseSelectionModel(symbol, universe_settings, self.universe_filter_func) for symbol in etf_symbols]
    def get_universes(self):
        return self.universes
class TacticalMomentumRankAlgorithm(QCAlgorithm):
    def initialize(self):
        self.set_start_date(2023, 3, 1)
        self.set_end_date(2024, 3, 1) 
        self.set_cash(1_000_000)
        self.set_brokerage_model(BrokerageName.INTERACTIVE_BROKERS_BROKERAGE, AccountType.MARGIN)
        self.settings.minimum_order_margin_portfolio_percentage = 0
        self.universe_settings.data_normalization_mode = DataNormalizationMode.RAW
        etf_symbols = ["SPY", "DIA", "IWM", "QQQ", "JPST", "VIX"]
        self.add_universe_selection(MultiETFConstituentsUniverseSelectionModel(etf_symbols, self.universe_settings))
        self.add_alpha(MomentumQuantilesAlphaModel(
            int(self.get_parameter("quantiles")),
            int(self.get_parameter("lookback_months"))
        ))
        self.settings.rebalance_portfolio_on_security_changes = False
        self.settings.rebalance_portfolio_on_insight_changes = False
        self.day = -1
        self.set_portfolio_construction(InsightWeightingPortfolioConstructionModel(self._rebalance_func))
        self.add_risk_management(NullRiskManagementModel())
        self.set_execution(ImmediateExecutionModel())
        self.set_warm_up(timedelta(7))
    def _rebalance_func(self, time):
        if self.day != self.time.day and not self.is_warming_up and self.current_slice.quote_bars.count > 0:
            self.day = self.time.day
            return time
        return None
