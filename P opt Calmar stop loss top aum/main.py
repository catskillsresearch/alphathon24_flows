from AlgorithmImports import *

class TrailingStopRiskManagementModel1(RiskManagementModel):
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

class ETFCalmarOptimizer(QCAlgorithm):

    def initialize(self):
        self.rebalance_period = self.get_parameter('rebalance_period', 1)
        self.stop_loss_factor = self.get_parameter('stop_loss_factor', 0.05)
        self.lookback = self.get_parameter('lookback', 120)
        self.set_start_date(2024, 10, 1)
        #self.set_end_date(2024, 10, 30)
        self.set_cash(2100)

        self.etfs = ['SPY', 'IVV', 'VOO', 'VTI', 'QQQ', 'VUG', 'VEA', 'VTV', 'IEFA', 'IWF', 'IJH', 
                     'IJR', 'VIG', 'VWO', 'IEMG', 'VGT', 'GLD', 'VXUS', 'XLK', 'VO', 'IWM', 'RSP', 
                     'SCHD', 'ITOT', 'VB', 'IWD']       
        self.symbols = [self.add_equity(etf, Resolution.MINUTE).symbol for etf in self.etfs]
        self.set_benchmark("SPY")
        self.set_brokerage_model(BrokerageName.TD_AMERITRADE, AccountType.MARGIN)
        self.schedule.on(self.date_rules.every_day(), self.time_rules.at(9, 31), self.rebalance)
        self.last_rebalance = None
        self.add_risk_management(TrailingStopRiskManagementModel1(self.stop_loss_factor))

    def rebalance(self):
        if self.last_rebalance is None or (self.time - self.last_rebalance).days >= self.rebalance_period:
            self.last_rebalance = self.time
            calmar_ratios = {}
            for symbol in self.symbols:
                history = self.history(symbol, self.lookback, Resolution.DAILY)
                if len(history) < self.lookback:
                    continue
                returns = history["close"].pct_change().dropna()
                cagr = (1 + returns.mean()) ** 252 - 1
                max_drawdown = self.calculate_max_drawdown(history["close"])
                if max_drawdown != 0:
                    calmar_ratio = cagr / abs(max_drawdown)
                    calmar_ratios[symbol] = calmar_ratio
            if calmar_ratios:
                best_etf = max(calmar_ratios, key=calmar_ratios.get)
                self.liquidate()
                self.set_holdings(best_etf, 1)

    def calculate_max_drawdown(self, prices):
        peak = prices.iloc[0]
        max_drawdown = 0
        for price in prices:
            if price > peak:
                peak = price
            drawdown = (peak - price) / peak
            max_drawdown = max(max_drawdown, drawdown)
        return max_drawdown

    def on_data(self, data):
        pass
