"""
Backtesting and Model Validation
Compares models with naive baselines and calculates metrics
"""

from __future__ import annotations

import pandas as pd
import numpy as np
from sklearn.metrics import mean_absolute_error, mean_squared_error
from typing import Optional

from ..ml_service import build_cm_frame


def calculate_mape(y_true: pd.Series, y_pred: pd.Series) -> float:
    """
    Calculate Mean Absolute Percentage Error (MAPE)
    
    Args:
        y_true: True values
        y_pred: Predicted values
        
    Returns:
        MAPE value
    """
    # Avoid division by zero
    mask = y_true != 0
    if mask.sum() == 0:
        return np.nan
    
    return np.mean(np.abs((y_true[mask] - y_pred[mask]) / y_true[mask])) * 100


def backtest_portfolio_naive() -> pd.DataFrame:
    """
    Сравнение с seasonal naive (квартал т-4)
    
    Returns:
        DataFrame с метриками (model, MAE, RMSE, MAPE, n)
    """
    df = (build_cm_frame()
          .groupby(["GOD", "KVRT"], as_index=False)[["CM"]].sum()
          .sort_values(["GOD", "KVRT"]).reset_index(drop=True))
    
    # Если данных меньше 5 периодов, используем shift(1) как fallback
    if len(df) < 5:
        df["CM_naive"] = df["CM"].shift(1)  # Простой lag-1 вместо seasonal
        df = df.dropna().reset_index(drop=True)
        model_name = "naive_lag-1"
    else:
        df["CM_naive"] = df["CM"].shift(4)  # Seasonal naive (quarter t-4)
        df = df.dropna().reset_index(drop=True)
        model_name = "naive_Q-4"
    
    if len(df) == 0:
        return pd.DataFrame([{
            "model": "naive_Q-4",
            "MAE": np.nan,
            "RMSE": np.nan,
            "MAPE": np.nan,
            "n": 0,
            "note": "insufficient data"
        }])
    
    mae = mean_absolute_error(df["CM"], df["CM_naive"])
    rmse = np.sqrt(mean_squared_error(df["CM"], df["CM_naive"]))
    mape = calculate_mape(df["CM"], df["CM_naive"])
    
    return pd.DataFrame([{
        "model": model_name,
        "MAE": mae,
        "RMSE": rmse,
        "MAPE": mape,
        "n": len(df)
    }])


def backtest_portfolio_ets(horizon: int = 1) -> pd.DataFrame:
    """
    Бэктест ETS модели для портфеля
    
    Args:
        horizon: Горизонт прогноза (1 = один квартал вперед)
        
    Returns:
        DataFrame с метриками
    """
    try:
        from ..models.baselines import ets_portfolio_quarter
    except ImportError:
        return pd.DataFrame([{
            "model": "ETS",
            "MAE": np.nan,
            "RMSE": np.nan,
            "MAPE": np.nan,
            "n": 0,
            "error": "statsmodels not available"
        }])
    
    df = (build_cm_frame()
          .groupby(["GOD", "KVRT"], as_index=False)[["CM"]].sum()
          .sort_values(["GOD", "KVRT"]).reset_index(drop=True))
    
    if len(df) < 5:  # Нужно минимум 5 периодов для прогноза
        return pd.DataFrame([{
            "model": "ETS",
            "MAE": np.nan,
            "RMSE": np.nan,
            "MAPE": np.nan,
            "n": 0,
            "error": "insufficient data"
        }])
    
    # Walk-forward validation
    predictions = []
    actuals = []
    
    for i in range(4, len(df) - horizon + 1):
        train_df = df.iloc[:i]
        try:
            forecast = ets_portfolio_quarter(
                train_df[["GOD", "KVRT", "CM"]].rename(columns={"CM": "CM"}),
                horizon=horizon
            )
            if len(forecast) > 0:
                pred_val = forecast.iloc[0]["CM_forecast"]
                actual_val = df.iloc[i + horizon - 1]["CM"]
                predictions.append(pred_val)
                actuals.append(actual_val)
        except Exception:
            continue
    
    if len(predictions) == 0:
        return pd.DataFrame([{
            "model": "ETS",
            "MAE": np.nan,
            "RMSE": np.nan,
            "MAPE": np.nan,
            "n": 0,
            "error": "no valid predictions"
        }])
    
    mae = mean_absolute_error(actuals, predictions)
    rmse = np.sqrt(mean_squared_error(actuals, predictions))
    mape = calculate_mape(pd.Series(actuals), pd.Series(predictions))
    
    return pd.DataFrame([{
        "model": "ETS",
        "MAE": mae,
        "RMSE": rmse,
        "MAPE": mape,
        "n": len(predictions)
    }])


def backtest_portfolio_arima(horizon: int = 1) -> pd.DataFrame:
    """
    Бэктест ARIMA модели для портфеля
    
    Args:
        horizon: Горизонт прогноза
        
    Returns:
        DataFrame с метриками
    """
    try:
        from ..models.baselines import forecast_baseline
    except ImportError:
        return pd.DataFrame([{
            "model": "ARIMA",
            "MAE": np.nan,
            "RMSE": np.nan,
            "MAPE": np.nan,
            "n": 0,
            "error": "statsmodels not available"
        }])
    
    df = (build_cm_frame()
          .groupby(["GOD", "KVRT"], as_index=False)[["CM"]].sum()
          .sort_values(["GOD", "KVRT"]).reset_index(drop=True))
    
    if len(df) < 6:  # ARIMA требует больше данных
        return pd.DataFrame([{
            "model": "ARIMA",
            "MAE": np.nan,
            "RMSE": np.nan,
            "MAPE": np.nan,
            "n": 0,
            "error": "insufficient data"
        }])
    
    # Walk-forward validation
    predictions = []
    actuals = []
    
    for i in range(5, len(df) - horizon + 1):
        train_df = df.iloc[:i]
        try:
            forecast = forecast_baseline(
                train_df,
                target_col="CM",
                method="arima",
                periods=horizon
            )
            if len(forecast) > 0:
                pred_val = forecast.iloc[0]["CM_forecast"]
                actual_val = df.iloc[i + horizon - 1]["CM"]
                predictions.append(pred_val)
                actuals.append(actual_val)
        except Exception:
            continue
    
    if len(predictions) == 0:
        return pd.DataFrame([{
            "model": "ARIMA",
            "MAE": np.nan,
            "RMSE": np.nan,
            "MAPE": np.nan,
            "n": 0,
            "error": "no valid predictions"
        }])
    
    mae = mean_absolute_error(actuals, predictions)
    rmse = np.sqrt(mean_squared_error(actuals, predictions))
    mape = calculate_mape(pd.Series(actuals), pd.Series(predictions))
    
    return pd.DataFrame([{
        "model": "ARIMA",
        "MAE": mae,
        "RMSE": rmse,
        "MAPE": mape,
        "n": len(predictions)
    }])


def backtest_portfolio_linear(horizon: int = 1) -> pd.DataFrame:
    """
    Бэктест линейной модели (Ridge) для портфеля
    
    Args:
        horizon: Горизонт прогноза
        
    Returns:
        DataFrame с метриками
    """
    try:
        from ..features.feature_store import build_features_portfolio
        from ..models.linear_gam import fit_explainable_reg
    except ImportError:
        return pd.DataFrame([{
            "model": "Linear (Ridge)",
            "MAE": np.nan,
            "RMSE": np.nan,
            "MAPE": np.nan,
            "n": 0,
            "error": "dependencies not available"
        }])
    
    cm_df = build_cm_frame()
    feats = build_features_portfolio(cm_df)
    
    if len(feats) < 6:
        return pd.DataFrame([{
            "model": "Linear (Ridge)",
            "MAE": np.nan,
            "RMSE": np.nan,
            "MAPE": np.nan,
            "n": 0,
            "error": "insufficient data"
        }])
    
    # Walk-forward validation
    predictions = []
    actuals = []
    
    for i in range(5, len(feats) - horizon + 1):
        train_feats = feats.iloc[:i]
        try:
            # Fit model
            model, _ = fit_explainable_reg(train_feats, y_col="CM")
            
            # Predict next period
            test_feats = feats.iloc[i:i+horizon]
            if len(test_feats) == 0:
                continue
            
            # Get feature columns (exclude target and metadata)
            exclude_cols = ["GOD", "KVRT", "CM", "revenue", "var_cost_total", 
                          "volume", "PERIOD_Q"]
            feature_cols = [col for col in train_feats.columns 
                          if col not in exclude_cols]
            
            X_test = test_feats[feature_cols].fillna(0)
            pred_val = model.predict(X_test.values)[0]
            actual_val = feats.iloc[i + horizon - 1]["CM"]
            
            predictions.append(pred_val)
            actuals.append(actual_val)
        except Exception as e:
            continue
    
    if len(predictions) == 0:
        return pd.DataFrame([{
            "model": "Linear (Ridge)",
            "MAE": np.nan,
            "RMSE": np.nan,
            "MAPE": np.nan,
            "n": 0,
            "error": "no valid predictions"
        }])
    
    mae = mean_absolute_error(actuals, predictions)
    rmse = np.sqrt(mean_squared_error(actuals, predictions))
    mape = calculate_mape(pd.Series(actuals), pd.Series(predictions))
    
    return pd.DataFrame([{
        "model": "Linear (Ridge)",
        "MAE": mae,
        "RMSE": rmse,
        "MAPE": mape,
        "n": len(predictions)
    }])


def backtest_portfolio_lightgbm(horizon: int = 1, 
                                mono: Optional[dict[str, int]] = None) -> pd.DataFrame:
    """
    Бэктест LightGBM модели для портфеля
    
    Args:
        horizon: Горизонт прогноза
        mono: Монотонные ограничения (dict[feature_name, constraint])
        
    Returns:
        DataFrame с метриками
    """
    try:
        from ..features.feature_store import build_features_portfolio
        from ..models.gbm_margin import fit_lgbm_monotone
    except ImportError:
        return pd.DataFrame([{
            "model": "LightGBM",
            "MAE": np.nan,
            "RMSE": np.nan,
            "MAPE": np.nan,
            "n": 0,
            "error": "dependencies not available"
        }])
    
    cm_df = build_cm_frame()
    feats = build_features_portfolio(cm_df)
    
    if len(feats) < 6:
        return pd.DataFrame([{
            "model": "LightGBM",
            "MAE": np.nan,
            "RMSE": np.nan,
            "MAPE": np.nan,
            "n": 0,
            "error": "insufficient data"
        }])
    
    # Walk-forward validation
    predictions = []
    actuals = []
    
    for i in range(5, len(feats) - horizon + 1):
        train_feats = feats.iloc[:i]
        try:
            # Fit model
            model, _ = fit_lgbm_monotone(train_feats, y_col="CM", mono=mono)
            
            # Predict next period
            test_feats = feats.iloc[i:i+horizon]
            if len(test_feats) == 0:
                continue
            
            # Get feature columns
            exclude_cols = ["GOD", "KVRT", "CM", "revenue", "var_cost_total", 
                          "volume", "PERIOD_Q"]
            feature_cols = [col for col in train_feats.columns 
                          if col not in exclude_cols]
            
            X_test = test_feats[feature_cols].fillna(0)
            pred_val = model.predict(X_test.values)[0]
            actual_val = feats.iloc[i + horizon - 1]["CM"]
            
            predictions.append(pred_val)
            actuals.append(actual_val)
        except Exception as e:
            continue
    
    if len(predictions) == 0:
        return pd.DataFrame([{
            "model": "LightGBM",
            "MAE": np.nan,
            "RMSE": np.nan,
            "MAPE": np.nan,
            "n": 0,
            "error": "no valid predictions"
        }])
    
    mae = mean_absolute_error(actuals, predictions)
    rmse = np.sqrt(mean_squared_error(actuals, predictions))
    mape = calculate_mape(pd.Series(actuals), pd.Series(predictions))
    
    return pd.DataFrame([{
        "model": "LightGBM",
        "MAE": mae,
        "RMSE": rmse,
        "MAPE": mape,
        "n": len(predictions)
    }])


def run_all_backtests(horizon: int = 1) -> pd.DataFrame:
    """
    Запустить все бэктесты и сравнить модели
    
    Args:
        horizon: Горизонт прогноза
        
    Returns:
        DataFrame с результатами всех моделей
    """
    results = []
    
    # Naive baseline
    results.append(backtest_portfolio_naive())
    
    # ETS
    try:
        results.append(backtest_portfolio_ets(horizon=horizon))
    except Exception:
        pass
    
    # ARIMA
    try:
        results.append(backtest_portfolio_arima(horizon=horizon))
    except Exception:
        pass
    
    # Linear
    try:
        results.append(backtest_portfolio_linear(horizon=horizon))
    except Exception:
        pass
    
    # LightGBM
    try:
        results.append(backtest_portfolio_lightgbm(horizon=horizon))
    except Exception:
        pass
    
    if results:
        return pd.concat(results, ignore_index=True)
    else:
        return pd.DataFrame(columns=["model", "MAE", "RMSE", "MAPE", "n"])

