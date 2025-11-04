"""
ML Service for Margin Analysis
Provides functions for calculating CM (marginal revenue) and forecasting
"""

from __future__ import annotations

import pandas as pd
import numpy as np
from sqlalchemy import text
from typing import Literal

from core.database import get_database_manager, fix_text_encoding
from core.constants import (
    ID_POKAZ_PRICE,
    ID_POKAZ_VAR_COST,
    ID_POKAZ_VOLUME,
)

# Import ML models (optional - will work even if not installed)
try:
    from ml_module.models.baselines import forecast_baseline
    from ml_module.models.linear_gam import forecast_linear_gam
    from ml_module.models.gbm_margin import forecast_gbm
    from ml_module.features.feature_store import build_features
    from ml_module.explain.shap_report import generate_explanation_report, format_explanation_for_ui
    from ml_module.etl.synthetic_data import enrich_portfolio_data
    ML_MODELS_AVAILABLE = True
except ImportError as e:
    ML_MODELS_AVAILABLE = False
    print(f"ML models not fully available: {e}")
    # Fallback for synthetic data
    try:
        from ml_module.etl.synthetic_data import enrich_portfolio_data
    except ImportError:
        pass


def _load_core_frame() -> pd.DataFrame:
    """
    Load core data from database (price, variable cost, volume)
    
    Returns:
        DataFrame with columns: GOD, KVRT, NAM_MARKET, NAM_PROD, ID_POKAZ, VAL_POKAZ
    """
    db = get_database_manager()
    sql = text(f"""
        SELECT per.GOD, per.KVRT, 
               {fix_text_encoding('m.NAM_MARKET')} as NAM_MARKET, 
               {fix_text_encoding('p.NAM_PROD')} as NAM_PROD,
               mp.ID_POKAZ, mp.VAL_POKAZ
        FROM MARKET_PROD mp
        JOIN PERIOD per   ON per.ID_PER = mp.ID_PER
        JOIN PROD   p     ON p.ID_PROD  = mp.ID_PROD
        JOIN MARKET m     ON m.ID_MARKET= mp.ID_MARKET
        WHERE mp.ID_POKAZ IN ({ID_POKAZ_PRICE}, {ID_POKAZ_VAR_COST}, {ID_POKAZ_VOLUME})
    """)
    
    return pd.read_sql(sql, db.engine)


def _wide(df: pd.DataFrame) -> pd.DataFrame:
    """
    Convert long format to wide format (pivot by ID_POKAZ)
    
    Args:
        df: Long format DataFrame
        
    Returns:
        Wide format DataFrame with price, var_cost, volume columns
    """
    wide = (
        df.pivot_table(
            index=["GOD", "KVRT", "NAM_MARKET", "NAM_PROD"],
            columns="ID_POKAZ",
            values="VAL_POKAZ",
            aggfunc="first"
        )
        .rename(columns={
            ID_POKAZ_PRICE: "price",
            ID_POKAZ_VAR_COST: "var_cost",
            ID_POKAZ_VOLUME: "volume",
        })
        .reset_index()
    )
    return wide


def build_cm_frame() -> pd.DataFrame:
    """
    Build DataFrame with calculated CM (marginal revenue) metrics
    
    Calculations:
    - Revenue = PRICE(0) × VOLUME(6)
    - Variable Cost Total = VAR_COST(2) × VOLUME(6)
    - CM = Revenue - Variable Cost Total
    - CM% = CM / Revenue
    
    Returns:
        DataFrame with columns: GOD, KVRT, NAM_MARKET, NAM_PROD, price, var_cost, volume,
                                revenue, var_cost_total, CM, CM_pct, PERIOD_Q
    """
    core = _wide(_load_core_frame()).dropna(subset=["price", "var_cost", "volume"]).copy()
    
    # Calculate metrics
    core["revenue"] = core["price"] * core["volume"]
    core["var_cost_total"] = core["var_cost"] * core["volume"]
    core["CM"] = core["revenue"] - core["var_cost_total"]
    core["CM_pct"] = (core["CM"] / core["revenue"]).where(core["revenue"] != 0)
    core["PERIOD_Q"] = core["GOD"].astype(str) + "Q" + core["KVRT"].astype(int).astype(str)
    
    return core


def _agg(df: pd.DataFrame, by: list[str]) -> pd.DataFrame:
    """
    Aggregate CM metrics by specified columns
    
    Args:
        df: DataFrame with CM metrics
        by: List of columns to group by
        
    Returns:
        Aggregated DataFrame
    """
    g = df.groupby(by, as_index=False)[["revenue", "var_cost_total", "CM", "volume"]].sum()
    g["CM_pct"] = (g["CM"] / g["revenue"]).where(g["revenue"] != 0)
    return g


def predict_margin(level: Literal["portfolio_q", "market_q", "prod_q"] = "portfolio_q",
                  method: Literal["actual", "ets", "arima", "linear", "gam", "lightgbm", "catboost"] = "actual",
                  forecast_periods: int = 4) -> pd.DataFrame:
    """
    Get margin predictions using various ML models
    
    Args:
        level: Aggregation level
            - 'portfolio_q': Portfolio by quarter
            - 'market_q': Market by quarter
            - 'prod_q': Product by quarter
        method: Prediction method
            - 'actual': Return actual historical values (default)
            - 'ets': Exponential Smoothing
            - 'arima': ARIMA model
            - 'linear': Linear regression (Ridge)
            - 'gam': Generalized Additive Model
            - 'lightgbm': LightGBM gradient boosting
            - 'catboost': CatBoost gradient boosting
        forecast_periods: Number of future periods to forecast (if method != 'actual')
            
    Returns:
        DataFrame with aggregated CM metrics (historical + forecasts if applicable)
        
    Note:
        If ML models are not available, falls back to 'actual' method.
    """
    df = build_cm_frame()
    
    # Aggregate historical data
    if level == "portfolio_q":
        historical = _agg(df, ["GOD", "KVRT"]).sort_values(["GOD", "KVRT"])
        group_cols = None
    elif level == "market_q":
        historical = _agg(df, ["GOD", "KVRT", "NAM_MARKET"]).sort_values(["GOD", "KVRT", "NAM_MARKET"])
        group_cols = ["NAM_MARKET"]
    else:  # prod_q
        historical = _agg(df, ["GOD", "KVRT", "NAM_PROD"]).sort_values(["GOD", "KVRT", "NAM_PROD"])
        group_cols = ["NAM_PROD"]
    
    # If method is 'actual', just return historical
    if method == "actual" or not ML_MODELS_AVAILABLE:
        return historical
    
    # Generate forecasts using ML models
    try:
        # Prepare data with features
        df_features = build_features(
            historical,
            target_col="CM",
            group_cols=group_cols,
            lags=[1, 2, 4],
            ma_windows=[2, 4]
        )
        
        # Create test set (future periods)
        last_period = historical[["GOD", "KVRT"]].iloc[-1]
        test_periods = _generate_future_periods(last_period["GOD"], last_period["KVRT"], forecast_periods)
        
        # Add group columns to test if needed
        if group_cols:
            # For grouped forecasts, create test set for each group
            forecasts_list = []
            for group_key, group_hist in historical.groupby(group_cols):
                test_periods_group = test_periods.copy()
                if isinstance(group_key, tuple):
                    for i, col in enumerate(group_cols):
                        test_periods_group[col] = group_key[i]
                else:
                    test_periods_group[group_cols[0]] = group_key
                
                # Get group training data
                group_train = df_features[df_features[group_cols[0] if len(group_cols) == 1 else group_cols[0]] == 
                             (group_key if not isinstance(group_key, tuple) else group_key[0])]
                
                if len(group_train) < 4:
                    continue  # Skip if not enough data
                
                # Forecast based on method
                if method in ["ets", "arima"]:
                    forecast_df = forecast_baseline(
                        group_train,
                        target_col="CM",
                        method=method,
                        periods=forecast_periods,
                        group_cols=None
                    )
                elif method in ["linear", "gam"]:
                    forecast_df = forecast_linear_gam(
                        group_train,
                        test_periods_group,
                        target_col="CM",
                        method=method
                    )
                else:  # lightgbm, catboost
                    forecast_df = forecast_gbm(
                        group_train,
                        test_periods_group,
                        target_col="CM",
                        method=method
                    )
                
                forecasts_list.append(forecast_df)
            
            if forecasts_list:
                forecast_result = pd.concat(forecasts_list, ignore_index=True)
            else:
                forecast_result = pd.DataFrame()
        else:
            # Portfolio level forecast
            test_periods_features = build_features(
                test_periods,
                target_col="CM",
                group_cols=None,
                lags=[1, 2, 4],
                ma_windows=[2, 4]
            )
            
            if method in ["ets", "arima"]:
                forecast_result = forecast_baseline(
                    df_features,
                    target_col="CM",
                    method=method,
                    periods=forecast_periods,
                    group_cols=None
                )
            elif method in ["linear", "gam"]:
                forecast_result = forecast_linear_gam(
                    df_features,
                    test_periods_features,
                    target_col="CM",
                    method=method
                )
            else:  # lightgbm, catboost
                forecast_result = forecast_gbm(
                    df_features,
                    test_periods_features,
                    target_col="CM",
                    method=method
                )
        
        # Combine historical and forecast
        historical["is_forecast"] = False
        if not forecast_result.empty:
            forecast_result["is_forecast"] = True
            # Set forecast values where available
            if "CM_forecast" in forecast_result.columns:
                forecast_result["CM"] = forecast_result["CM_forecast"]
                forecast_result = forecast_result.drop(columns=["CM_forecast"])
            
            result = pd.concat([historical, forecast_result], ignore_index=True)
        else:
            result = historical
        
        return result.sort_values(["GOD", "KVRT"])
        
    except Exception as e:
        print(f"ML forecasting failed: {e}. Returning historical data.")
        return historical


def _generate_future_periods(start_year: int, start_quarter: int, periods: int) -> pd.DataFrame:
    """Generate future period rows for forecasting"""
    periods_list = []
    year, quarter = start_year, start_quarter
    
    for _ in range(periods):
        quarter += 1
        if quarter > 4:
            quarter = 1
            year += 1
        periods_list.append({"GOD": year, "KVRT": quarter})
    
    return pd.DataFrame(periods_list)


def explain_margin(entity: dict,
                   method: Literal["lightgbm", "catboost", "linear"] = "lightgbm") -> str:
    """
    Explain margin predictions using SHAP
    
    Args:
        entity: Dictionary with 'type' ('market'|'prod'|'portfolio') and 'name' (optional)
        method: Model to explain ('lightgbm', 'catboost', 'linear')
        
    Returns:
        Formatted explanation string for UI display
        
    Note:
        Requires shap and model libraries to be installed.
    """
    if not ML_MODELS_AVAILABLE:
        return "Моделі ML не доступні. Встановіть необхідні бібліотеки."
    
    try:
        # Build data
        df = build_cm_frame()
        
        # Try to filter by entity if specified, but fall back to portfolio if not enough data
        original_entity = entity.copy()
        use_portfolio_fallback = False
        
        if entity.get("type") == "market":
            df_filtered = df[df["NAM_MARKET"] == entity["name"]]
            group_cols = ["NAM_MARKET"]
        elif entity.get("type") == "prod":
            df_filtered = df[df["NAM_PROD"] == entity["name"]]
            group_cols = ["NAM_PROD"]
        else:
            df_filtered = df
            group_cols = None
        
        # Aggregate
        historical = _agg(df_filtered, ["GOD", "KVRT"] + (group_cols if group_cols else []))
        
        # Option to enrich with synthetic data if limited (only for portfolio level)
        use_synthetic = False
        original_len = len(historical)
        if len(historical) < 6 and group_cols is None:  # Only for portfolio
            try:
                historical_enriched = enrich_portfolio_data(historical, target_periods=8)
                if len(historical_enriched) > original_len:
                    historical = historical_enriched
                    use_synthetic = True
                    print(f"Enriched data with {len(historical) - original_len} synthetic periods")
            except Exception as e:
                print(f"Synthetic data generation failed: {e}")
        
        # If not enough data for specific entity, fall back to portfolio level
        if len(historical) < 3:
            if entity.get("type") in ["market", "prod"]:
                # Fall back to portfolio (all data)
                historical = _agg(df, ["GOD", "KVRT"])
                group_cols = None
                entity = {"type": "portfolio"}
                use_portfolio_fallback = True
                
                if len(historical) < 3:
                    return f"Недостатньо даних для пояснення '{original_entity.get('name', '')}' (потрібно мінімум 3 періоди).\n\nТакож недостатньо даних на рівні портфеля ({len(historical)} періодів)."
            else:
                return f"Недостатньо даних для пояснення на рівні портфеля (потрібно мінімум 3 періоди, доступно: {len(historical)})."
        
        # Note if we have limited data
        has_limited_data = len(historical) < 6
        original_periods_count = original_len if 'original_len' in locals() else len(historical)
        
        # Build features (adjust based on data size)
        if len(historical) < 6:
            # For limited data, use smaller lags and windows
            available_lags = [1] if len(historical) <= 3 else [1, 2]
            ma_windows = [2] if len(historical) <= 4 else [2, 3]
            
            df_features = build_features(
                historical,
                target_col="CM",
                group_cols=group_cols,
                lags=available_lags,
                ma_windows=ma_windows
            )
            
            # Split train/test: use 80/20 or minimum 2 for training
            if len(df_features) >= 5:
                split_idx = int(len(df_features) * 0.8)
                train_df = df_features.iloc[:split_idx]
                test_df = df_features.iloc[split_idx:]
            else:
                # Very limited data: use all but last for training
                train_df = df_features.iloc[:-1]
                test_df = df_features.iloc[-1:]
        else:
            df_features = build_features(
                historical,
                target_col="CM",
                group_cols=group_cols,
                lags=[1, 2, 4],
                ma_windows=[2, 4]
            )
            # Split train/test
            split_idx = int(len(df_features) * 0.8)
            train_df = df_features.iloc[:split_idx]
            test_df = df_features.iloc[split_idx:]
        
        # Get feature columns
        exclude_cols = ["GOD", "KVRT", "NAM_MARKET", "NAM_PROD", "CM",
                       "revenue", "var_cost_total", "CM_pct", "PERIOD_Q"]
        feature_cols = [col for col in train_df.columns
                       if col not in exclude_cols and train_df[col].dtype in [np.float64, np.int64]]
        
        X_train = train_df[feature_cols].fillna(0)
        y_train = train_df["CM"].fillna(0)
        X_test = test_df[feature_cols].fillna(0)
        
        # Train model (adjust for limited data)
        scaler = None  # For non-linear models
        if has_limited_data:
            # For limited data, use simpler models with fewer iterations
            if method == "lightgbm":
                from ml_module.models.gbm_margin import train_lightgbm
                model = train_lightgbm(X_train, y_train, n_estimators=20, max_depth=2)
            elif method == "catboost":
                from ml_module.models.gbm_margin import train_catboost
                model = train_catboost(X_train, y_train, n_estimators=20, max_depth=2)
            else:  # linear (best for limited data)
                from ml_module.models.linear_gam import train_linear_model
                model, scaler = train_linear_model(X_train, y_train, method="ridge", alpha=0.1)
        else:
            if method == "lightgbm":
                from ml_module.models.gbm_margin import train_lightgbm
                model = train_lightgbm(X_train, y_train, n_estimators=50, max_depth=4)
            elif method == "catboost":
                from ml_module.models.gbm_margin import train_catboost
                model = train_catboost(X_train, y_train, n_estimators=50, max_depth=4)
            else:  # linear
                from ml_module.models.linear_gam import train_linear_model
                model, scaler = train_linear_model(X_train, y_train, method="ridge")
        
        # Generate explanation
        # Adjust sample sizes for limited data
        if has_limited_data:
            # Use all available test data
            X_explain = X_test
            X_background_data = X_train
        else:
            X_explain = X_test.head(10)
            X_background_data = X_train.head(50)
        
        report = generate_explanation_report(
            model,
            X_explain,
            y=None,  # Optional target for permutation importance
            X_background=X_background_data,
            scaler=scaler  # Pass scaler for linear models
        )
        
        explanation_text = format_explanation_for_ui(report)
        
        # If all SHAP values are zero and we used lightgbm/catboost, suggest linear
        if has_limited_data and method in ["lightgbm", "catboost"]:
            if report.get('shap') and report['shap']['importance']['importance'].sum() < 1e-10:
                explanation_text += (
                    f"\n\n💡 Рекомендація: Для обмежених даних ({len(historical)} періоди) "
                    f"краще використовувати метод 'linear', який дає більш стабільні результати."
                )
        
        # Add notes about data limitations
        notes = []
        if use_portfolio_fallback:
            notes.append(
                f"⚠️ Примітка: Для '{original_entity.get('name', '')}' недостатньо даних.\n"
                f"Використано дані на рівні портфеля замість конкретного {'ринку' if original_entity.get('type') == 'market' else 'продукту'}.\n"
            )
        if has_limited_data:
            if use_synthetic:
                notes.append(
                    f"ℹ️ Використано синтетичні дані для розширення набору.\n"
                    f"Оригінальних періодів: {original_periods_count}, "
                    f"з синтетичними: {len(historical)}.\n"
                    "Синтетичні дані створені на основі трендів та сезонності з існуючих даних.\n"
                    "⚠️ Результати можуть бути менш точними, ніж на реальних даних.\n"
                )
            else:
                notes.append(
                    f"⚠️ Увага: Обмежені дані ({len(historical)} періоди). Пояснення може бути менш точним.\n"
                    "Для кращих результатів рекомендовано мати мінімум 6-8 періодів.\n"
                )
        
        if notes:
            explanation_text = "\n".join(notes) + "\n\n" + explanation_text
        
        return explanation_text
        
    except Exception as e:
        return f"Помилка при створенні пояснення: {str(e)}\n\nВстановіть необхідні бібліотеки:\npip install shap scikit-learn lightgbm catboost"

