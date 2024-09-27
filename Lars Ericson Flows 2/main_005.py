# region imports
from AlgorithmImports import *
from collections import defaultdict
from fund_flow import FundFlow
from sortedcontainers import SortedDict
from io import StringIO
from enum import StrEnum
# endregion

class FlowStrat(StrEnum):
    TOP10_NAV_LONG = 'Highest NAV Top 10 Long'
    TOP10_NAV_LONG_FLOWS_NEG = 'Highest NAV Flows In Top 10 Long'
    TOP10_NAV_LONG_FLOWS_POS = 'Highest NAV Flows Out Top 10 Long'
    TOP10_NAV_LONG_FLOWS_NEG_STOP5 = 'Highest NAV Flows Out Top 10 Long 5% stop loss'
    TOP10_NAV_LONG_FLOWS_POS_STOP5 = 'Highest NAV Flows In Top 10 Long 5% stop loss'
    TOP10_NAV_LS_FLOWS_POSNEG_STOP2 = 'Highest NAV Top 5 Flows In Long Flows Out Short 2% stop loss'
    TOP10_NAV_LS_FLOWS_NEGPOS_STOP2 = 'Highest NAV Top 5 Flows In Long Flows Out Short 2% stop loss'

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
        self.restrict_to = self.df_etf_industry.symbol.values
        self.schedule.on(
            self.date_rules.every_day(spy),
            self.time_rules.before_market_open(spy, 10), self._rebalance)
        self.equity_over_time = defaultdict(float)
        self.opening_prices = {}
        self.strategy = self.strategies[3]
        self.set_name(self.strategy)
        if self.strategy in [FlowStrat.TOP10_NAV_LONG_FLOWS_NEG_STOP5, FlowStrat.TOP10_NAV_LONG_FLOWS_POS_STOP5]:
            self.stop_loss_percentage = 0.05
        elif self.strategy in [FlowStrat.TOP10_NAV_LS_FLOWS_POSNEG_STOP2, FlowStrat.TOP10_NAV_LS_FLOWS_NEGPOS_STOP2]:
            self.stop_loss_percentage = 0.02

    def _select_assets(self, data):
        current_date = self.Time.date()
        self.debug(f'select_assets: {str(current_date)}')
        etfs = list(sorted([etf for etf in data if etf.symbol in self.restrict_to and etf.nav > 0], key=lambda etf: etf.nav))
        if self.strategy == FlowStrat.TOP10_NAV_LONG_FLOWS_POS :
            etfs = [etf for etf in etfs if etf.fund_flow > 0]
            self.debug(f'a strategy {self.strategy}')
        elif self.strategy == FlowStrat.TOP10_NAV_LONG_FLOWS_NEG:
            etfs = [etf for etf in etfs if etf.fund_flow < 0]
            self.debug(f'b strategy {self.strategy}')
        elif self.strategy in [FlowStrat.TOP10_NAV_LONG_FLOWS_NEG_STOP5, FlowStrat.TOP10_NAV_LONG_FLOWS_POS_STOP5]:
            etfs = [etf for etf in etfs if etf.fund_flow < 0]
            self.debug(f'b strategy {self.strategy}')
        elif self.strategy in [FlowStrat.TOP10_NAV_LS_FLOWS_POSNEG_STOP2, FlowStrat.TOP10_NAV_LS_FLOWS_NEGPOS_STOP2]:
            top_5_positive_flow = [etf for etf in etfs if etf.fund_flow > 0][-5:]
            top_5_negative_flow = [etf for etf in etfs if etf.fund_flow < 0][-5:]
            etfs = top_5_positive_flow + top_5_negative_flow
        else:
            self.debug(f'c strategy {self.strategy}')
        symbols = [etf.symbol for etf in etfs[-10:]]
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
            etf = self.securities[symbol]
            if etf.fund_flow > 0:
                self.set_holdings(symbol, weight)
            elif etf.fund_flow < 0:
                self.set_holdings(symbol, -weight)

    def set_stop_loss(self, data):
        for symbol, security in self.securities.items():
            if security.invested:
                stop_price = security.price * (1-self.stop_loss_percentage)
                self.stop_market_order(symbol, -security.holdings.quantity, stop_price)
 
    def on_data(self, data):
        self.equity_over_time[self.time] = self.portfolio.total_portfolio_value
        if self.strategy == FlowStrat.TOP10_NAV_LONG_FLOWS_NEG_STOP5:
            self.set_stop_loss(data)
        elif self.strategy in [FlowStrat.TOP10_NAV_LS_FLOWS_POSNEG_STOP2, FlowStrat.TOP10_NAV_LS_FLOWS_NEGPOS_STOP2]:
            self.set_stop_loss(data)
            for symbol, security_holding in self.portfolio.items():
                security = self.securities[symbol]
                if security.invested:
                    if security.holdings.is_long and security.fund_flow < 0:
                        self.liquidate(symbol)
                    elif security.holdings.is_short and security.fund_flow > 0:
                        self.liquidate(symbol)
                        
    def on_end_of_algorithm(self):
        annualized_return = self.calculate_annualized_return()
        max_drawdown = self.calculate_max_drawdown()
        calmar_ratio = annualized_return / abs(max_drawdown)
        self.set_runtime_statistic("Calmar Ratio", round(calmar_ratio, 2))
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
