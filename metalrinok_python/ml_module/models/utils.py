"""
Utility functions for time series models
"""

import pandas as pd


def to_period_index(df: pd.DataFrame, value_col: str) -> pd.Series:
    """
    Convert DataFrame with GOD/KVRT to PeriodIndex Series
    
    Args:
        df: DataFrame with GOD (year) and KVRT (quarter) columns
        value_col: Column name containing values to extract
        
    Returns:
        pd.Series with PeriodIndex (quarterly frequency)
    """
    s = df.copy()
    s["PERIOD_Q"] = s["GOD"].astype(int).astype(str) + "Q" + s["KVRT"].astype(int).astype(str)
    s = s[["PERIOD_Q", value_col]].set_index("PERIOD_Q")[value_col]
    s.index = pd.PeriodIndex(s.index, freq="Q")
    s = s.sort_index()
    return s

