# region imports
from AlgorithmImports import *
# endregion

def calculate_corr(df, window, F, R):
    corr_values = [0] * window  # Initialize with NaNs for the first 'window' rows
    for i in range(window, len(df)):
        corr = df[F][i-window:i].corr(df[R][i-window+1:i+1])
        corr = corr if np.isfinite(corr) else 0
        corr_values.append(corr)
    df['CorrRF'] = corr_values
    return df
