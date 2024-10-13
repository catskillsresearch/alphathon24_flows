# region imports
from AlgorithmImports import *
# endregion


class ETFReturn(PythonData):

    def get_source(self, config: SubscriptionDataConfig, date: datetime, is_live: bool):
        return SubscriptionDataSource(
            f"etf_returns_{date.year}.txt",
            SubscriptionTransportMedium.OBJECT_STORE,
            FileFormat.CSV
        )

    def reader(self, config: SubscriptionDataConfig, line: str, date: datetime, is_live: bool):
        if not line[0].isdigit():
            return None
        data = [x for x in line.split('|') if x]
        if len(data) < 4:
            return None
        # Check if QC Cloud has this asset.
        security_id = SecurityIdentifier.generate_equity(data[1], Market.USA, True, None, date)
        if security_id.date.year < 1998:
            return None
        etf = ETFReturn()
        etf.symbol = Symbol(security_id, data[1])
        etf.trailing_1d_return = float(data[2]) 
        etf.value = float(data[3])
        etf.end_time = datetime.strptime(data[0], '%Y%m%d')
        return etf
