from AlgorithmImports import *

class ETFCalmarOptimizer(QCAlgorithm):

    def Initialize(self):
        self.set_start_date(2023, 4, 29)
        self.set_cash(3000)
        
        # Start with top equity ETFs by AUM
        self.etfs = ['SPY', 'IVV', 'VOO', 'VTI', 'QQQ', 'VUG', 'VEA', 'VTV', 'IEFA', 'IWF', 'IJH', 
                     'IJR', 'VIG', 'VWO', 'IEMG', 'VGT', 'GLD', 'VXUS', 'XLK', 'VO', 'IWM', 'RSP', 
                     'SCHD', 'ITOT', 'VB', 'IWD']        
        
        self.symbols = [self.add_equity(etf, Resolution.Minute).symbol for etf in self.etfs]

        self.SetBenchmark("SPY")
        self.SetBrokerageModel(BrokerageName.InteractiveBrokersBrokerage, AccountType.Margin)
        
        self.Schedule.On(self.DateRules.EveryDay(), self.TimeRules.At(9, 31), self.Rebalance)
        
        self.lookback = 252  # Trading days in a year
        self.rebalance_period = 30  # Rebalance every 30 days
        self.last_rebalance = None

        # Add stop loss 5%
        # Do algo hyperparameter search for best stop loss and best initial screen
        # Eliminate any IR funds that have baked in Calmar
        # Add Calmar calc to algorithm

    def Rebalance(self):
        if self.last_rebalance is None or (self.Time - self.last_rebalance).days >= self.rebalance_period:
            self.last_rebalance = self.Time
            
            calmar_ratios = {}
            for symbol in self.symbols:
                history = self.History(symbol, self.lookback, Resolution.Daily)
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
                self.Liquidate()
                self.SetHoldings(best_etf, 1)

    def calculate_max_drawdown(self, prices):
        peak = prices.iloc[0]
        max_drawdown = 0
        
        for price in prices:
            if price > peak:
                peak = price
            drawdown = (peak - price) / peak
            max_drawdown = max(max_drawdown, drawdown)
        
        return max_drawdown

    def OnData(self, data):
        pass
	
