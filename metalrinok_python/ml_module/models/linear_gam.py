"""
Linear and Generalized Additive Models (GLM/GAM)
Explainable models for CM prediction
"""

from __future__ import annotations

import pandas as pd
import numpy as np
from typing import Optional, Literal
import warnings

warnings.filterwarnings('ignore')

try:
    from sklearn.linear_model import Ridge, Lasso, ElasticNet
    from sklearn.preprocessing import StandardScaler
    from sklearn.model_selection import TimeSeriesSplit
    from sklearn.metrics import mean_absolute_error
    SKLEARN_AVAILABLE = True
except ImportError:
    SKLEARN_AVAILABLE = False
    print("Warning: scikit-learn not available. Install with: pip install scikit-learn")

try:
    from pygam import LinearGAM, s
    PYGAN_AVAILABLE = True
except ImportError:
    PYGAN_AVAILABLE = False
    print("Warning: pygam not available. Install with: pip install pygam")


def fit_explainable_reg(df_feats: pd.DataFrame, y_col: str = "CM"):
    """
    Пример интерпретируемой регрессии (ridge) на отобранных фичах
    
    Args:
        df_feats: DataFrame с фичами и таргетом
        y_col: Название колонки с таргетом
        
    Returns:
        Tuple (best_model, best_mae)
    """
    if not SKLEARN_AVAILABLE:
        raise ImportError("scikit-learn is required. Install with: pip install scikit-learn")
    
    X = df_feats.drop(columns=[y_col])
    y = df_feats[y_col]
    
    tscv = TimeSeriesSplit(n_splits=3)
    best, best_mae = None, 1e9
    
    for a in (0.1, 1.0, 10.0):
        model = Ridge(alpha=a)
        maes = []
        
        for tr, te in tscv.split(X):
            model.fit(X.iloc[tr], y.iloc[tr])
            pred = model.predict(X.iloc[te])
            maes.append(mean_absolute_error(y.iloc[te], pred))
        
        mae = sum(maes) / len(maes)
        
        if mae < best_mae:
            best_mae, best = mae, Ridge(alpha=a).fit(X, y)
    
    return best, best_mae


def train_linear_model(X: pd.DataFrame,
                      y: pd.Series,
                      method: Literal["ridge", "lasso", "elasticnet"] = "ridge",
                      alpha: float = 1.0) -> tuple:
    """
    Train linear regression model (Ridge, Lasso, or ElasticNet)
    
    Args:
        X: Feature matrix
        y: Target variable
        method: Model type
        alpha: Regularization strength
        
    Returns:
        Tuple of (model, scaler)
    """
    if not SKLEARN_AVAILABLE:
        raise ImportError("scikit-learn is required. Install with: pip install scikit-learn")
    
    # Create pipeline with scaling and model
    if method == "ridge":
        model = Ridge(alpha=alpha)
    elif method == "lasso":
        model = Lasso(alpha=alpha)
    else:  # elasticnet
        model = ElasticNet(alpha=alpha, l1_ratio=0.5)
    
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    model.fit(X_scaled, y)
    
    return model, scaler


def predict_linear_model(model, scaler, X: pd.DataFrame) -> np.ndarray:
    """Make predictions with linear model"""
    X_scaled = scaler.transform(X)
    return model.predict(X_scaled)


def train_gam(X: pd.DataFrame,
             y: pd.Series,
             n_splines: int = 10,
             spline_order: int = 3) -> Optional:
    """
    Train Generalized Additive Model (GAM) with splines
    
    Args:
        X: Feature matrix
        y: Target variable
        n_splines: Number of spline basis functions
        spline_order: Spline order (3 = cubic)
        
    Returns:
        Trained GAM model
    """
    if not PYGAN_AVAILABLE:
        print("Warning: pygam not available. Falling back to linear model.")
        return None
    
    try:
        # Create GAM terms (spline for each numeric feature)
        terms = []
        for i, col in enumerate(X.columns):
            if X[col].dtype in [np.float64, np.int64]:
                terms.append(s(i, n_splines=n_splines, spline_order=spline_order))
        
        if not terms:
            return None
        
        # Fit GAM
        gam = LinearGAM(*terms)
        gam.fit(X.values, y.values)
        
        return gam
    except Exception as e:
        print(f"GAM training failed: {e}")
        return None


def predict_gam(gam, X: pd.DataFrame) -> Optional[np.ndarray]:
    """Make predictions with GAM model"""
    if gam is None:
        return None
    try:
        return gam.predict(X.values)
    except Exception as e:
        print(f"GAM prediction failed: {e}")
        return None


def forecast_linear_gam(df_train: pd.DataFrame,
                       df_test: pd.DataFrame,
                       target_col: str = "CM",
                       feature_cols: Optional[list[str]] = None,
                       method: Literal["linear", "gam"] = "linear",
                       linear_type: Literal["ridge", "lasso", "elasticnet"] = "ridge") -> pd.DataFrame:
    """
    Forecast using linear or GAM model
    
    Args:
        df_train: Training DataFrame with features and target
        df_test: Test DataFrame with features (no target needed)
        target_col: Target variable column name
        feature_cols: List of feature columns to use (if None, auto-detect numeric)
        method: 'linear' or 'gam'
        linear_type: Type of linear model (if method='linear')
        
    Returns:
        DataFrame with predictions (same rows as df_test, with 'CM_forecast' column)
    """
    # Auto-detect features if not provided
    if feature_cols is None:
        exclude_cols = ["GOD", "KVRT", "NAM_MARKET", "NAM_PROD", target_col, 
                       "revenue", "var_cost_total", "CM_pct", "PERIOD_Q"]
        feature_cols = [col for col in df_train.columns 
                     if col not in exclude_cols and df_train[col].dtype in [np.float64, np.int64]]
    
    # Prepare data
    X_train = df_train[feature_cols].fillna(0)
    y_train = df_train[target_col].fillna(0)
    X_test = df_test[feature_cols].fillna(0)
    
    # Train and predict
    result = df_test.copy()
    
    if method == "gam":
        gam_model = train_gam(X_train, y_train)
        predictions = predict_gam(gam_model, X_test)
        
        if predictions is None:
            # Fallback to linear
            model, scaler = train_linear_model(X_train, y_train, linear_type)
            predictions = predict_linear_model(model, scaler, X_test)
    else:
        model, scaler = train_linear_model(X_train, y_train, linear_type)
        predictions = predict_linear_model(model, scaler, X_test)
    
    result[f"{target_col}_forecast"] = predictions
    return result

