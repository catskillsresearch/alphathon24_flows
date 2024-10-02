# region imports
from AlgorithmImports import *
# endregion
# region imports
from enum import StrEnum
# endregion

class FlowStrat(StrEnum):
    TOP10_NAV_LONG = 'Highest NAV Top 10 Long'
    TOP10_NAV_LONG_FLOWS_NEG = 'Highest NAV Flows Out Top 10 Long'
    TOP10_NAV_LONG_FLOWS_POS = 'Highest NAV Flows In Top 10 Long'
    TOP10_NAV_LONG_FLOWS_NEG_STOP5 = 'Highest NAV Flows Out Top 10 Long 5% stop loss'
    TOP10_NAV_LONG_FLOWS_POS_STOP5 = 'Highest NAV Flows In Top 10 Long 5% stop loss'
    TOP10_NAV_LS_FLOWS_POSNEG_STOP5 = 'Highest NAV Top 5 Flows In Long Flows Out Short 5% stop loss'
    TOP10_NAV_LS_FLOWS_NEGPOS_STOP5 = 'Highest NAV Top 5 Flows In Short Flows Out Long 5% stop loss'
    TOP10_NAV_LS_FLOWS_1DFWDRHO_INSIGHT = 'Highest NAV Top 5 Flow Predicts Returns'
    TOP10_NAV_LS_FLOWS_1DFWDRHO_INSIGHT_STOP5 = 'Highest NAV Top 5 Flow Predicts Returns 5% stop loss'

def stop_percentage_of(strat):
    if strat in [FlowStrat.TOP10_NAV_LONG_FLOWS_NEG_STOP5,
                FlowStrat.TOP10_NAV_LONG_FLOWS_POS_STOP5,
                FlowStrat.TOP10_NAV_LS_FLOWS_POSNEG_STOP5,
                FlowStrat.TOP10_NAV_LS_FLOWS_NEGPOS_STOP5,
                FlowStrat.TOP10_NAV_LS_FLOWS_1DFWDRHO_INSIGHT_STOP5]:
        return 0.05
    else:
        return None
