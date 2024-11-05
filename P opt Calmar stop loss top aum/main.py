from AlgorithmImports import *
from TrailingStopRMModel import TrailingStopRMModel

class ETFCalmarOptimizer(QCAlgorithm):
    def initialize(self):
        self.rebalance_period = self.get_parameter('rebalance_period', 1)
        self.stop_loss_factor = self.get_parameter('stop_loss_factor', 0.02)
        self.lookback = self.get_parameter('lookback', 120)
        if 0:
            self.set_start_date(2023, 10, 30)
            self.set_end_date(2024, 10, 30)
        else:
            self.set_start_date(2022, 11, 30)
            self.set_end_date(2023, 11, 30) 
        self.set_cash(2100)
        self.etfs = ['SPY', 'IVV', 'VOO', 'VTI', 'QQQ', 'VUG', 'VEA', 'VTV', 'IEFA', 'IWF', 'IJH', 
                     'IJR', 'VIG', 'VWO', 'IEMG', 'VGT', 'GLD', 'VXUS', 'XLK', 'VO', 'IWM', 'RSP', 
                     'SCHD', 'ITOT', 'VB', 'IWD']       
        self.symbols = [self.add_equity(etf, Resolution.MINUTE).symbol for etf in self.etfs]
        self.set_benchmark("SPY")
        self.set_brokerage_model(BrokerageName.TD_AMERITRADE, AccountType.MARGIN)
        self.schedule.on(self.date_rules.every_day(), self.time_rules.at(9, 31), self.rebalance)
        self.last_rebalance = None
        self.add_risk_management(TrailingStopRMModel(self.stop_loss_factor))
        self.set_strategy_name()
        self.starting_portfolio_value = self.portfolio.total_portfolio_value
        self.portfolio_values = []  # List to store portfolio values over time

    def set_strategy_name(self):
        sd = str(self.start_date)[0:10].replace('-','')
        se = str(self.end_date)[0:10].replace('-','')
        self.set_name(f"{sd}-{se}; {self.rebalance_period} days; stop loss {self.stop_loss_factor*100:.0f}%; lookback {self.lookback} days")

    def rebalance(self):
        if self.last_rebalance is None or (self.time - self.last_rebalance).days >= self.rebalance_period:
            self.last_rebalance = self.time
            calmar_ratios = {}
            for symbol in self.symbols:
                history = self.history(symbol, self.lookback, Resolution.DAILY)
                n_history = len(history)
                if n_history < self.lookback:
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
        self.portfolio_values.append(self.portfolio.total_portfolio_value)

    def calculate_max_drawdown_pf(self):
        peak = self.portfolio_values[0]
        max_drawdown = 0
        for value in self.portfolio_values:
            if value > peak:
                peak = value
            drawdown = (peak - value) / peak
            max_drawdown = max(max_drawdown, drawdown)
        return max_drawdown

    def on_end_of_algorithm(self):
        ending_value = self.portfolio.total_portfolio_value
        years = (self.end_date - self.start_date).days / 365.25
        cagr = (ending_value / self.starting_portfolio_value) ** (1 / years) - 1
        max_drawdown = self.calculate_max_drawdown_pf()
        if max_drawdown != 0:
            calmar_ratio = cagr / abs(max_drawdown)
            self.set_summary_statistic("Calmar Ratio", f"{calmar_ratio:.2f}")
            self.set_runtime_statistic("Calmar Ratio", f"{calmar_ratio:.2f}")
