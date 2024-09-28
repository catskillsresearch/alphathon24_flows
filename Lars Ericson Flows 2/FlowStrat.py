# region imports
from AlgorithmImports import *
# endregion
# region imports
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
