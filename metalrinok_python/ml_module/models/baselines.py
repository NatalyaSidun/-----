"""
Baseline Time Series Models
ETS and ARIMA models for CM forecasting
"""

from __future__ import annotations

import pandas as pd
from typing import Optional, Literal
import warnings

warnings.filterwarnings('ignore')

try:
    from statsmodels.tsa.holtwinters import ExponentialSmoothing
    from statsmodels.tsa.arima.model import ARIMA
    STATSMODELS_AVAILABLE = True
except ImportError:
    STATSMODELS_AVAILABLE = False
    print("Warning: statsmodels not available. Install with: pip install statsmodels")

from .utils import to_period_index


def ets_portfolio_quarter(cm_df: pd.DataFrame, horizon: int = 4) -> pd.DataFrame:
    """
    ETS для CM портфеля по кварталам (additive trend и seasonal)
    
    Args:
        cm_df: DataFrame с CM данными (GOD, KVRT, CM)
        horizon: Количество периодов для прогноза
        
    Returns:
        DataFrame с прогнозами (PERIOD_Q, CM_forecast)
    """
    if not STATSMODELS_AVAILABLE:
        raise ImportError("statsmodels is required for ETS. Install with: pip install statsmodels")
    
    # Агрегация по кварталам
    g = cm_df.groupby(["GOD", "KVRT"], as_index=False)[["CM"]].sum()
    
    # Конвертация в PeriodIndex
    ts = to_period_index(g, "CM")  # PeriodIndex 'Q'
    
    # Проверка минимального количества данных
    if len(ts) < 4:
        # Недостаточно данных для сезонной модели
        last_val = ts.iloc[-1] if len(ts) > 0 else 0
        # Создаем простой прогноз
        last_period = g[["GOD", "KVRT"]].iloc[-1]
        forecast_df = _generate_forecast_periods(
            int(last_period["GOD"]), int(last_period["KVRT"]), horizon
        )
        forecast_df["PERIOD_Q"] = (
            forecast_df["GOD"].astype(str) + "Q" + forecast_df["KVRT"].astype(str)
        )
        forecast_df["CM_forecast"] = last_val
        return forecast_df[["PERIOD_Q", "CM_forecast"]]
    
    try:
        # ETS модель с additive trend и seasonal
        model = ExponentialSmoothing(
            ts, 
            trend="add", 
            seasonal="add", 
            seasonal_periods=4
        ).fit(optimized=True)
        
        # Прогноз
        fc = model.forecast(horizon)
        
        # Конвертация в DataFrame
        out = fc.reset_index()
        out.columns = ["PERIOD_Q", "CM_forecast"]
        
        return out
    except Exception as e:
        # Fallback к naive прогнозу
        print(f"ETS model failed: {e}. Using naive forecast.")
        last_val = ts.iloc[-1] if len(ts) > 0 else 0
        last_period = g[["GOD", "KVRT"]].iloc[-1]
        forecast_df = _generate_forecast_periods(
            int(last_period["GOD"]), int(last_period["KVRT"]), horizon
        )
        forecast_df["PERIOD_Q"] = (
            forecast_df["GOD"].astype(str) + "Q" + forecast_df["KVRT"].astype(str)
        )
        forecast_df["CM_forecast"] = last_val
        return forecast_df[["PERIOD_Q", "CM_forecast"]]


def forecast_ets(series: pd.Series, 
                 periods: int = 4,
                 trend: Optional[str] = "add",
                 seasonal: Optional[str] = "add",
                 seasonal_periods: int = 4) -> pd.Series:
    """
    Exponential Smoothing State Space Model (ETS)
    
    Args:
        series: Time series data (must be numeric, no NaN)
        periods: Number of periods to forecast ahead
        trend: Trend component ('add', 'mul', None)
        seasonal: Seasonal component ('add', 'mul', None)
        seasonal_periods: Number of periods in a season (4 for quarterly)
        
    Returns:
        Forecasted values as pd.Series with index indicating forecast periods
    """
    if not STATSMODELS_AVAILABLE:
        raise ImportError("statsmodels is required for ETS. Install with: pip install statsmodels")
    
    # Remove NaN and ensure numeric
    series_clean = series.dropna()
    if len(series_clean) < 2:
        # Not enough data, return naive forecast (last value)
        return pd.Series([series_clean.iloc[-1] if len(series_clean) > 0 else 0] * periods)
    
    try:
        # Fit ETS model
        model = ExponentialSmoothing(
            series_clean,
            trend=trend,
            seasonal=seasonal,
            seasonal_periods=seasonal_periods if seasonal else None
        )
        fitted = model.fit()
        
        # Forecast
        forecast = fitted.forecast(steps=periods)
        return forecast
    except Exception as e:
        # Fallback to naive forecast
        print(f"ETS model failed: {e}. Using naive forecast.")
        last_val = series_clean.iloc[-1] if len(series_clean) > 0 else 0
        return pd.Series([last_val] * periods)


def forecast_arima(series: pd.Series,
                   periods: int = 4,
                   order: tuple[int, int, int] = (1, 1, 1),
                   seasonal_order: Optional[tuple[int, int, int, int]] = (1, 1, 1, 4)) -> pd.Series:
    """
    ARIMA model for time series forecasting
    
    Args:
        series: Time series data (must be numeric, no NaN)
        periods: Number of periods to forecast ahead
        order: (p, d, q) ARIMA order
        seasonal_order: (P, D, Q, s) seasonal order (s=4 for quarterly)
        
    Returns:
        Forecasted values as pd.Series
    """
    if not STATSMODELS_AVAILABLE:
        raise ImportError("statsmodels is required for ARIMA. Install with: pip install statsmodels")
    
    # Remove NaN and ensure numeric
    series_clean = series.dropna()
    if len(series_clean) < max(order) + 1:
        # Not enough data
        last_val = series_clean.iloc[-1] if len(series_clean) > 0 else 0
        return pd.Series([last_val] * periods)
    
    try:
        # Fit ARIMA model
        model = ARIMA(series_clean, order=order, seasonal_order=seasonal_order)
        fitted = model.fit()
        
        # Forecast
        forecast = fitted.forecast(steps=periods)
        return forecast
    except Exception as e:
        # Fallback to naive forecast
        print(f"ARIMA model failed: {e}. Using naive forecast.")
        last_val = series_clean.iloc[-1] if len(series_clean) > 0 else 0
        return pd.Series([last_val] * periods)


def forecast_baseline(df: pd.DataFrame,
                     target_col: str = "CM",
                     method: Literal["ets", "arima", "naive"] = "ets",
                     periods: int = 4,
                     group_cols: Optional[list[str]] = None) -> pd.DataFrame:
    """
    Forecast using baseline time series models
    
    Args:
        df: DataFrame with time series (must have GOD, KVRT columns, sorted)
        target_col: Target variable column
        method: Forecasting method ('ets', 'arima', 'naive')
        periods: Number of periods to forecast
        group_cols: Columns to group by for separate forecasts
        
    Returns:
        DataFrame with forecasted values (columns: GOD, KVRT, target_col_forecast)
    """
    df = df.copy()
    
    if group_cols:
        # Forecast for each group separately
        forecasts = []
        
        for group_key, group_df in df.groupby(group_cols):
            series = group_df.set_index(["GOD", "KVRT"])[target_col].sort_index()
            
            if method == "ets":
                forecast_vals = forecast_ets(series, periods=periods)
            elif method == "arima":
                forecast_vals = forecast_arima(series, periods=periods)
            else:  # naive
                last_val = series.iloc[-1] if len(series) > 0 else 0
                forecast_vals = pd.Series([last_val] * periods)
            
            # Create forecast DataFrame
            last_period = group_df[["GOD", "KVRT"]].iloc[-1]
            forecast_df = _generate_forecast_periods(
                last_period["GOD"], last_period["KVRT"], periods
            )
            forecast_df[f"{target_col}_forecast"] = forecast_vals.values
            
            # Add group columns
            if isinstance(group_key, tuple):
                for i, col in enumerate(group_cols):
                    forecast_df[col] = group_key[i]
            else:
                forecast_df[group_cols[0]] = group_key
            
            forecasts.append(forecast_df)
        
        return pd.concat(forecasts, ignore_index=True)
    else:
        # Forecast for entire series
        series = df.set_index(["GOD", "KVRT"])[target_col].sort_index()
        
        if method == "ets":
            forecast_vals = forecast_ets(series, periods=periods)
        elif method == "arima":
            forecast_vals = forecast_arima(series, periods=periods)
        else:  # naive
            last_val = series.iloc[-1] if len(series) > 0 else 0
            forecast_vals = pd.Series([last_val] * periods)
        
        # Create forecast DataFrame
        last_period = df[["GOD", "KVRT"]].iloc[-1]
        forecast_df = _generate_forecast_periods(
            last_period["GOD"], last_period["KVRT"], periods
        )
        forecast_df[f"{target_col}_forecast"] = forecast_vals.values
        
        return forecast_df


def _generate_forecast_periods(start_year: int, start_quarter: int, periods: int) -> pd.DataFrame:
    """Generate future period rows (GOD, KVRT)"""
    periods_list = []
    year, quarter = start_year, start_quarter
    
    for _ in range(periods):
        quarter += 1
        if quarter > 4:
            quarter = 1
            year += 1
        periods_list.append({"GOD": year, "KVRT": quarter})
    
    return pd.DataFrame(periods_list)

