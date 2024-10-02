# region imports
from AlgorithmImports import *
# endregion

import csv

class ETFIndustry(PythonData):

    def get_source(self, config: SubscriptionDataConfig, date: datetime, is_live: bool):
        return SubscriptionDataSource(
            f"etfg_industry_us/{date.year}/{date.strftime('%Y%m%d')}_industries_v2.csv",
            SubscriptionTransportMedium.OBJECT_STORE,
            FileFormat.CSV
        )

    def reader(self, config: SubscriptionDataConfig, line: str, date: datetime, is_live: bool):
        data = list(csv.reader(line.splitlines()))[0]
        # Check if QC Cloud has this asset.
        if ' ' in data[2]:
            return None
        security_id = SecurityIdentifier.generate_equity(data[2], Market.USA, True, None, date)
        if security_id.date.year < 1998:
            return None
        industry = ETFIndustry()
        industry.time = datetime.strptime(data[0], '%Y-%m-%d') 
        industry.end_time = industry.time + timedelta(1)
        industry.symbol = Symbol(security_id, data[2])
        
        industry.issuer = data[3] if data[3] else np.nan
        industry.description = data[4] if data[4] else np.nan
        industry.inception_date = datetime.strptime(data[5], '%Y-%m-%d') if data[5] else np.nan
        industry.primary_benchmark = data[6] if data[6] else np.nan
        industry.tax_classification = data[7] if data[7] else np.nan
        industry.is_etn = bool(data[8]) if data[8] else np.nan
        industry.aum = float(data[9]) if data[9] else np.nan
        industry.avg_daily_trading_volume = float(data[10]) if data[10] else np.nan
        industry.asset_class = data[11] if data[11] else np.nan
        industry.category = data[12] if data[12] else np.nan
        industry.focus = data[13] if data[13] else np.nan
        industry.development_class = data[14] if data[14] else np.nan
        industry.region = data[15] if data[15] else np.nan
        industry.is_levered = bool(data[16]) if data[16] else np.nan
        industry.levered_amount = float(data[17]) if data[17] else np.nan
        industry.is_active = bool(data[18]) if data[18] else np.nan
        industry.administrator = data[19] if data[19] else np.nan
        industry.advisor = data[20] if data[20] else np.nan
        industry.custodian = data[21] if data[21] else np.nan
        industry.distributor = data[22] if data[22] else np.nan
        industry.portfolio_manager = data[23] if data[23] else np.nan
        industry.subadvisor = data[24] if data[24] else np.nan
        industry.transfer_agent = data[25] if data[25] else np.nan
        industry.trustee = data[26] if data[26] else np.nan
        industry.futures_commission_merchant = data[27] if data[27] else np.nan
        industry.fiscal_year_end = data[28] if data[28] else None
        industry.distribution_frequency = data[29] if data[29] else np.nan
        industry.listing_exchange = data[30] if data[30] else None
        industry.creation_unit_size = float(data[31]) if data[31] else np.nan
        industry.creation_fee = data[32] if data[32] else np.nan
        industry.geographic_exposure = self._parse_dictionary(data[33]) if data[33] else np.nan
        industry.currency_exposure = str(self._parse_dictionary(data[34])) if data[34] else np.nan
        industry.sector_exposure = self._parse_dictionary(data[35]) if data[35] else np.nan
        industry.industry_group_exposure = self._parse_dictionary(data[36]) if data[36] else np.nan
        industry.industry_exposure = self._parse_dictionary(data[37]) if data[37] else np.nan
        industry.subindustry_exposure = self._parse_dictionary(data[38]) if data[38] else np.nan
        industry.coupon_exposure = self._parse_dictionary(data[39]) if data[39] else np.nan
        industry.maturity_exposure = self._parse_dictionary(data[40]) if data[40] else np.nan
        industry.options_available = bool(data[41]) if data[41] else np.nan
        industry.options_volume = float(data[42]) if data[42] else np.nan
        industry.short_interest = float(data[43]) if data[43] else np.nan
        industry.put_call_ratio = float(data[44]) if data[44] else np.nan
        industry.num_holdings = float(data[45]) if data[45] else np.nan
        industry.discount_premium = float(data[46]) if data[46] else np.nan
        industry.bid_ask_spread = float(data[47]) if data[47] else np.nan
        industry.put_volume = float(data[48]) if data[48] else np.nan
        industry.call_volume = float(data[49]) if data[49] else np.nan
        industry.management_fee = float(data[50]) if data[50] else np.nan
        industry.other_expenses = float(data[51]) if data[51] else np.nan
        industry.total_expenses = float(data[52]) if data[52] else np.nan
        industry.fee_waivers = float(data[53]) if data[53] else np.nan
        industry.net_expenses = float(data[54]) if data[54] else np.nan
        industry.lead_market_maker = data[55] if data[55] else np.nan
    
        return industry

    def _parse_dictionary(self, data):
        return {k: float(v) for k, v in (pair.split('=') for pair in data.split(';'))}
