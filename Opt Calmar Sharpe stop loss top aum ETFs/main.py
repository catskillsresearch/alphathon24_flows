from AlgorithmImports import *
from TrailingStopRMModel import TrailingStopRMModel
import numpy as np
from scipy.optimize import minimize

class AdaptiveETFOptimizer(QCAlgorithm):
    def initialize(self):
        self.rebalance_period = self.get_parameter('rebalance_period', 1)
        self.stop_loss_factor = self.get_parameter('stop_loss_factor', 0.01)
        self.lookback = self.get_parameter('lookback', 7)
        self.risk_free_rate = 0.04
        self.max_allocation = 1 # Maximum allocation to any single ETF
        self.calmar_weight = 0
        self.sharpe_weight = 0
        self.value_weight = 0
        self.trend_weight = 1 - (self.calmar_weight + self.sharpe_weight + self.value_weight)
        if 0:
            self.set_start_date(2023, 10, 30)
            self.set_end_date(2024, 10, 30)
        else:
            self.set_start_date(2021, 4, 1)
            self.set_end_date(2022, 4, 1) 

        self.set_cash(2100)
        self.etfs = ['SPY', 'IVV', 'VOO', 'VTI', 'QQQ', 'VUG', 'VEA', 'VTV', 'IEFA', 'IWF', 'IJH', 
                     'IJR', 'VIG', 'VWO', 'IEMG', 'VGT', 'GLD', 'VXUS', 'XLK', 'VO', 'IWM', 'RSP', 
                     'SCHD', 'ITOT', 'VB', 'IWD', 'XLE', 'XLV', 'XLF', 'XLP']  # Added some sector ETFs
        self.symbols = [self.add_equity(etf, Resolution.MINUTE).symbol for etf in self.etfs]
        self.spy = self.symbols[0]
        self.set_benchmark("SPY")
        self.set_brokerage_model(BrokerageName.TD_AMERITRADE, AccountType.MARGIN)
        self.schedule.on(self.date_rules.every_day(), self.time_rules.at(9, 31), self.rebalance)
        self.last_rebalance = None
        self.add_risk_management(TrailingStopRMModel(self.stop_loss_factor))
        self.set_strategy_name()
        self.starting_portfolio_value = self.portfolio.total_portfolio_value
        self.portfolio_values = []

    def set_strategy_name(self):
        sd = str(self.start_date)[0:10].replace('-','')
        se = str(self.end_date)[0:10].replace('-','')
        self.set_name(f"{sd}-{se}; {self.rebalance_period} days; stop loss {self.stop_loss_factor*100:.0f}%; lookback {self.lookback} days")

    def rebalance(self):
        if self.last_rebalance is None or (self.time - self.last_rebalance).days >= self.rebalance_period:
            self.last_rebalance = self.time
            
            returns = {}
            max_drawdowns = {}
            volatilities = {}
            pe_ratios = {}
            market_trends = {}
            spy_history = self.history(self.spy, self.lookback, Resolution.DAILY)
            n_spy = len(spy_history)
            if n_spy < self.lookback:
                return
            market_trend = (spy_history["close"].iloc[-1] / spy_history["close"].iloc[0]) - 1
            for symbol in self.symbols:
                history = self.history(symbol, self.lookback, Resolution.DAILY)
                if len(history) < self.lookback:
                    continue
                
                prices = history["close"].values
                daily_returns = np.diff(prices) / prices[:-1]
                
                returns[symbol] = (prices[-1] / prices[0]) - 1
                max_drawdowns[symbol] = self.calculate_max_drawdown(history["close"])
                volatilities[symbol] = np.std(daily_returns) * np.sqrt(252)
                pe_ratios[symbol] = self.get_pe_ratio(symbol)
                market_trends[symbol] = market_trend

            if returns:
                def objective(weights):
                    portfolio_return = sum(weights[i] * returns[symbol] for i, symbol in enumerate(returns))
                    portfolio_max_drawdown = sum(weights[i] * max_drawdowns[symbol] for i, symbol in enumerate(max_drawdowns))
                    portfolio_volatility = np.sqrt(sum(weights[i]**2 * volatilities[symbol]**2 for i, symbol in enumerate(volatilities)))
                    
                    calmar_ratio = portfolio_return / portfolio_max_drawdown if portfolio_max_drawdown != 0 else 0
                    sharpe_ratio = (portfolio_return - self.risk_free_rate) / portfolio_volatility if portfolio_volatility != 0 else 0
                    
                    value_score = sum(weights[i] * (1 / pe_ratios[symbol]) for i, symbol in enumerate(pe_ratios) if pe_ratios[symbol] > 0)
                    trend_score = sum(weights[i] * market_trends[symbol] for i, symbol in enumerate(market_trends))
                    return -(self.calmar_weight * calmar_ratio + self.sharpe_weight * sharpe_ratio + self.value_weight * value_score + self.trend_weight * trend_score)

                constraints = ({'type': 'eq', 'fun': lambda x: np.sum(x) - 1})
                bounds = tuple((0, self.max_allocation) for _ in range(len(returns)))
                initial_weights = np.array([1/len(returns)] * len(returns))

                result = minimize(objective, initial_weights, method='SLSQP', bounds=bounds, constraints=constraints)
                optimal_weights = result.x

                self.liquidate()
                
                total_portfolio_value = self.portfolio.total_portfolio_value
                for i, symbol in enumerate(returns.keys()):
                    weight = optimal_weights[i]
                    price = self.securities[symbol].price
                    shares = (total_portfolio_value * weight) / price
                    rounded_shares = round(shares)
                    
                    if rounded_shares >= 1:
                        self.set_holdings(symbol, weight)
                    else:
                        self.log(f"Skipping {symbol} due to insufficient shares: {shares}")

    def calculate_max_drawdown(self, prices):
        peak = prices.iloc[0]
        max_drawdown = 0
        for price in prices:
            if price > peak:
                peak = price
            drawdown = (peak - price) / peak
            max_drawdown = max(max_drawdown, drawdown)
        return max_drawdown

    def get_pe_ratio(self, symbol):
        try:
            return self.fundamental.pe_ratio(symbol)
        except:
            return float('inf')  # Return a high value if P/E ratio is not available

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
        
        returns = np.diff(self.portfolio_values) / self.portfolio_values[:-1]
        sharpe_ratio = (np.mean(returns) - self.risk_free_rate / 252) / np.std(returns) * np.sqrt(252)
        self.set_summary_statistic("Sharpe Ratio", f"{sharpe_ratio:.2f}")
        self.set_runtime_statistic("Sharpe Ratio", f"{sharpe_ratio:.2f}")
