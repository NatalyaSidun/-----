"""
Feature Engineering for Time Series
Provides lag features, moving averages, and seasonality indicators
"""

from __future__ import annotations

import pandas as pd
import numpy as np
from typing import Optional


def add_lag_features(df: pd.DataFrame, 
                     target_col: str = "CM",
                     lags: list[int] = [1, 2, 4],
                     group_cols: Optional[list[str]] = None) -> pd.DataFrame:
    """
    Add lagged features for time series prediction
    
    Args:
        df: DataFrame with time series data (must be sorted by time)
        target_col: Column to create lags for
        lags: List of lag periods (e.g., [1, 2, 4] for 1, 2, 4 quarters back)
        group_cols: Columns to group by when creating lags (e.g., ["NAM_MARKET", "NAM_PROD"])
                    If None, creates lags for the entire series
        
    Returns:
        DataFrame with added lag columns: target_col_lag1, target_col_lag2, etc.
    """
    df = df.copy()
    
    if group_cols:
        # Create lags within groups
        for lag in lags:
            df[f"{target_col}_lag{lag}"] = (
                df.groupby(group_cols)[target_col].shift(lag)
            )
    else:
        # Create lags for entire series
        for lag in lags:
            df[f"{target_col}_lag{lag}"] = df[target_col].shift(lag)
    
    return df


def add_moving_averages(df: pd.DataFrame,
                       target_col: str = "CM",
                       windows: list[int] = [2, 4],
                       group_cols: Optional[list[str]] = None) -> pd.DataFrame:
    """
    Add moving average features
    
    Args:
        df: DataFrame with time series data
        target_col: Column to create moving averages for
        windows: List of window sizes (e.g., [2, 4] for 2 and 4 quarter moving averages)
        group_cols: Columns to group by when creating moving averages
        
    Returns:
        DataFrame with added MA columns: target_col_ma2, target_col_ma4, etc.
    """
    df = df.copy()
    
    if group_cols:
        for window in windows:
            df[f"{target_col}_ma{window}"] = (
                df.groupby(group_cols)[target_col]
                .rolling(window=window, min_periods=1)
                .mean()
                .reset_index(0, drop=True)
            )
    else:
        for window in windows:
            df[f"{target_col}_ma{window}"] = (
                df[target_col].rolling(window=window, min_periods=1).mean()
            )
    
    return df


def add_seasonality_features(df: pd.DataFrame, 
                            year_col: str = "GOD",
                            quarter_col: str = "KVRT") -> pd.DataFrame:
    """
    Add seasonality/cyclical features
    
    Args:
        df: DataFrame with time data
        year_col: Column name for year
        quarter_col: Column name for quarter
        
    Returns:
        DataFrame with added columns:
        - quarter_sin, quarter_cos: Cyclical encoding of quarter (1-4)
        - year_norm: Normalized year
    """
    df = df.copy()
    
    # Cyclical encoding of quarter (1-4) using sin/cos
    df["quarter_sin"] = np.sin(2 * np.pi * df[quarter_col] / 4)
    df["quarter_cos"] = np.cos(2 * np.pi * df[quarter_col] / 4)
    
    # Normalized year (if needed for models)
    if year_col in df.columns:
        df["year_norm"] = (df[year_col] - df[year_col].min()) / (df[year_col].max() - df[year_col].min())
    
    return df


def build_features_portfolio(cm_df: pd.DataFrame, level: str = "portfolio_q") -> pd.DataFrame:
    """
    Мини-Feature Store для портфеля (лаги/сезонность)
    
    Args:
        cm_df: DataFrame с CM данными (из build_cm_frame)
        level: Уровень агрегации ('portfolio_q' для портфеля по кварталам)
        
    Returns:
        DataFrame с фичами
    """
    df = cm_df.copy()
    
    if level == "portfolio_q":
        base = (df.groupby(["GOD", "KVRT"], as_index=False)
                  [["revenue", "var_cost_total", "CM", "volume"]].sum())
    else:
        raise NotImplementedError(f"Level {level} not implemented")
    
    base["PERIOD_Q"] = base["GOD"].astype(int).astype(str) + "Q" + base["KVRT"].astype(int).astype(str)
    base = base.sort_values(["GOD", "KVRT"]).reset_index(drop=True)
    
    # Лаги и скользящие — примеры
    for col in ("CM", "revenue", "var_cost_total", "volume"):
        base[f"{col}_lag1"] = base[col].shift(1)
        base[f"{col}_ma2"] = base[col].rolling(2, min_periods=1).mean()
        base[f"{col}_ma4"] = base[col].rolling(4, min_periods=1).mean()
    
    # Сезонность (квартал как one-hot)
    for q in (1, 2, 3, 4):
        base[f"Q{q}"] = (base["KVRT"] == q).astype(int)
    
    # Заполняем NaN лагов нулями (для первых периодов)
    lag_cols = [col for col in base.columns if col.endswith("_lag1")]
    base[lag_cols] = base[lag_cols].fillna(0)
    
    # Таргет в конце (не удаляем строки, так как у нас мало данных)
    feats = base.reset_index(drop=True)
    return feats


def build_features(df: pd.DataFrame,
                  target_col: str = "CM",
                  group_cols: Optional[list[str]] = None,
                  lags: list[int] = [1, 2, 4],
                  ma_windows: list[int] = [2, 4]) -> pd.DataFrame:
    """
    Build all features for ML models
    
    Args:
        df: DataFrame with CM data (must be sorted by GOD, KVRT)
        target_col: Target variable column name
        group_cols: Columns to group by for lag/MA features (e.g., ["NAM_MARKET", "NAM_PROD"])
        lags: List of lag periods
        ma_windows: List of moving average window sizes
        
    Returns:
        DataFrame with all engineered features
    """
    # Ensure sorted by time
    sort_cols = ["GOD", "KVRT"]
    if group_cols:
        sort_cols = group_cols + sort_cols
    df = df.sort_values(sort_cols).reset_index(drop=True)
    
    # Add features
    df = add_seasonality_features(df)
    df = add_lag_features(df, target_col, lags, group_cols)
    df = add_moving_averages(df, target_col, ma_windows, group_cols)
    
    return df

