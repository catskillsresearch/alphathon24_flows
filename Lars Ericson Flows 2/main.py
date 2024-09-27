# region imports
from AlgorithmImports import *
from collections import defaultdict
from fund_flow import FundFlow
from sortedcontainers import SortedDict
from io import StringIO
# endregion

class ETFGFundFlowsAlgorithm(QCAlgorithm):
    def initialize(self):
        self.set_start_date(2022, 1, 1)
        self.set_end_date(2022, 4, 1)
        self.starting_cash = 1_000_000_000
        self.set_cash(self.starting_cash)
        self.set_security_initializer(
            BrokerageModelSecurityInitializer(self.brokerage_model, FuncSecuritySeeder(self.get_last_known_prices))
        )
        self.universe_settings.resolution = Resolution.DAILY
        self._universe = self.add_universe(FundFlow, 'FundFlow', Resolution.DAILY, self._select_assets)
        spy = Symbol.create('SPY', SecurityType.EQUITY, Market.USA)
        fn = 'ericson_df_etf_industry.csv'  
        str = self.object_store.read(fn)
        self.df_etf_industry = pd.read_csv(StringIO(str))
        # self.df_etf_industry['symbol'] = self.df_etf_industry['symbol'].apply(lambda x: x.split(' ')[0])
        self.restrict_to = self.df_etf_industry.symbol.values
        self.schedule.on(
            self.date_rules.every_day(spy),
            self.time_rules.before_market_open(spy, 10), self._rebalance)
        self.equity_over_time = defaultdict(float)

    def _select_assets(self, data):
        current_date = self.Time.date()
        etfs = [etf for etf in data if etf.fund_flow != 0 and etf.symbol in self.restrict_to]
        symbols = [etf.symbol for etf in sorted(etfs, key=lambda etf: etf.fund_flow / etf.nav)[-5:]]
        self.debug(f'{len(symbols)} symbols for {str(current_date)} uni {data[0].symbol} restr {self.restrict_to[0]}')
        return symbols

    def _rebalance(self):
        if not self._universe.selected:
            return
        symbols = [symbol for symbol in self._universe.selected if self.securities[symbol].price]
        if not symbols:
            return
        weight = 0.95 / len(symbols)
        for symbol in symbols:
            self.set_holdings(symbol, weight, True)

    def on_data(self, data):
        self.equity_over_time[self.time] = self.portfolio.total_portfolio_value

    def on_end_of_algorithm(self):
        annualized_return = self.calculate_annualized_return()
        max_drawdown = self.calculate_max_drawdown()
        calmar_ratio = annualized_return / abs(max_drawdown)
        self.set_runtime_statistic("Calmar Ratio", calmar_ratio)
        self.debug(f'Calmar Ratio: {calmar_ratio}')

    def calculate_annualized_return(self) -> float:
        starting_capital = self.starting_cash
        final_capital = self.portfolio.total_portfolio_value
        years = (self.end_date - self.start_date).days / 365.25
        return ((final_capital / starting_capital) ** (1 / years)) - 1

    def calculate_max_drawdown(self) -> float:
        peak = -float('inf')
        max_drawdown = 0.001
        for time, value in self.equity_over_time.items():
            if value > peak:
                peak = value
            drawdown = (peak - value) / peak
            if drawdown > max_drawdown:
                max_drawdown = drawdown
        return max_drawdown
