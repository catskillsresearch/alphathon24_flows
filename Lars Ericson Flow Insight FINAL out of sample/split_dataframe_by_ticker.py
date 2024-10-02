# region imports
from AlgorithmImports import *
# endregion

def split_dataframe_by_ticker(df):
    return [group for _, group in df.groupby('Ticker')]
