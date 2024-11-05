# region imports
from AlgorithmImports import *
# endregion

# Your New Python File
class TrailingStopRMModel(RiskManagementModel):
    def __init__(self, maximum_drawdown_percent: float = 0.05) -> None:
        self.maximum_drawdown_percent = abs(maximum_drawdown_percent)
        self.trailing_absolute_holdings_state: dict = {}

    def manage_risk(self, algorithm, targets):
        risk_adjusted_targets = list()
        for kvp in algorithm.securities:
            symbol = kvp.key
            security = kvp.value

            if not security.invested:
                self.trailing_absolute_holdings_state.pop(symbol, None)
                continue

            position = PositionSide.LONG if security.holdings.is_long else PositionSide.SHORT
            absolute_holdings_value = security.holdings.absolute_holdings_value
            trailing_absolute_holdings_state = self.trailing_absolute_holdings_state.get(symbol)

            if trailing_absolute_holdings_state is None or position != trailing_absolute_holdings_state.position:
                self.trailing_absolute_holdings_state[symbol] = trailing_absolute_holdings_state = self.HoldingsState(position, security.holdings.absolute_holdings_cost)

            trailing_absolute_holdings_value = trailing_absolute_holdings_state.absolute_holdings_value

            if ((position == PositionSide.LONG and trailing_absolute_holdings_value < absolute_holdings_value) or
                (position == PositionSide.SHORT and trailing_absolute_holdings_value > absolute_holdings_value)):
                self.trailing_absolute_holdings_state[symbol].absolute_holdings_value = absolute_holdings_value
                continue

            drawdown = abs((trailing_absolute_holdings_value - absolute_holdings_value) / trailing_absolute_holdings_value)
            if self.maximum_drawdown_percent < drawdown:
                algorithm.insights.cancel([symbol])
                self.trailing_absolute_holdings_state.pop(symbol, None)
                risk_adjusted_targets.append(PortfolioTarget(symbol, 0))

                # Reset last_rebalance to None when a trailing stop is executed
                algorithm.last_rebalance = None

        return risk_adjusted_targets

    class HoldingsState:
        def __init__(self, position, absolute_holdings_value):
            self.position = position
            self.absolute_holdings_value = absolute_holdings_value
