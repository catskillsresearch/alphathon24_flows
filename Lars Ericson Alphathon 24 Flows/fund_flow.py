# region imports
from AlgorithmImports import *
# endregion


class FundFlow(PythonData):

    def get_source(self, config: SubscriptionDataConfig, date: datetime, is_live: bool):
        return SubscriptionDataSource(
            f"etfg_fundflow_us/{date.year}/{date.strftime('%Y%m%d')}_fundflow_v2.csv",
            SubscriptionTransportMedium.OBJECT_STORE,
            FileFormat.CSV
        )

    def reader(self, config: SubscriptionDataConfig, line: str, date: datetime, is_live: bool):
        data = [x for x in line.split(',') if x]
        if len(data) < 6:
            return None
        # Check if QC Cloud has this asset.
        if ' ' in data[2]:
            return None
        security_id = SecurityIdentifier.generate_equity(data[2], Market.USA, True, None, date)
        if security_id.date.year < 1998:
            return None
        ff = FundFlow()
        ff.symbol = Symbol(security_id, data[2])

        ff.shares_outstanding = float(data[3])
        ff.nav = float(data[4])
        ff.fund_flow = float(data[5])
        ff.time = datetime.strptime(data[0], '%Y-%m-%d') 
        ff.end_time = ff.time + timedelta(1)
        return ff
