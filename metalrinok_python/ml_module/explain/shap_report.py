"""
SHAP and Permutation Importance Explanations
Provides model interpretability for margin predictions
"""

import pandas as pd
import numpy as np
from typing import Optional, Any, Dict
import warnings

warnings.filterwarnings('ignore')

try:
    import shap
    SHAP_AVAILABLE = True
except ImportError:
    SHAP_AVAILABLE = False
    print("Warning: shap not available. Install with: pip install shap")

try:
    from sklearn.inspection import permutation_importance
    SKLEARN_AVAILABLE = True
except ImportError:
    SKLEARN_AVAILABLE = False
    print("Warning: scikit-learn not available for permutation importance")


def explain_shap(model: Any,
                X: pd.DataFrame,
                X_background: Optional[pd.DataFrame] = None,
                max_samples: int = 100,
                scaler: Optional[Any] = None) -> Dict[str, pd.DataFrame]:
    """
    Generate SHAP explanations for model predictions
    
    Args:
        model: Trained model (LightGBM, CatBoost, or sklearn-compatible)
        X: Feature matrix to explain
        X_background: Background dataset for SHAP (if None, uses sample of X)
        max_samples: Maximum samples for background dataset
        
    Returns:
        Dictionary with:
        - 'values': SHAP values DataFrame (same shape as X)
        - 'importance': Feature importance (mean absolute SHAP values)
        - 'summary': Summary statistics
    """
    if not SHAP_AVAILABLE:
        raise ImportError("shap is required. Install with: pip install shap")
    
    # Prepare background
    if X_background is None:
        if len(X) > max_samples:
            X_background = X.sample(max_samples, random_state=42)
        else:
            X_background = X
    
    # Create SHAP explainer based on model type
    model_type = type(model).__name__.lower()
    
    # If scaler is provided, wrap the model prediction function
    if scaler is not None:
        def predict_wrapper(X_data):
            X_scaled = scaler.transform(X_data)
            return model.predict(X_scaled)
        model_predict = predict_wrapper
    else:
        model_predict = model.predict
    
    if 'lightgbm' in model_type or 'lgb' in model_type:
        explainer = shap.TreeExplainer(model)
    elif 'catboost' in model_type:
        explainer = shap.TreeExplainer(model)
    else:
        # For linear models, use LinearExplainer which is faster and more accurate
        # But if scaler is present, we need to use KernelExplainer or wrap the model
        try:
            if scaler is not None:
                # Use wrapped model with KernelExplainer
                explainer = shap.KernelExplainer(model_predict, X_background.iloc[:min(50, len(X_background))])
            else:
                # Try LinearExplainer for sklearn linear models
                from sklearn.linear_model import Ridge, Lasso, ElasticNet
                if isinstance(model, (Ridge, Lasso, ElasticNet)):
                    # LinearExplainer works directly with linear models
                    explainer = shap.LinearExplainer(model, X_background.iloc[:min(100, len(X_background))])
                else:
                    # Fallback to KernelExplainer
                    explainer = shap.KernelExplainer(model_predict, X_background.iloc[:min(50, len(X_background))])
        except Exception as e:
            # Fallback to KernelExplainer
            print(f"Trying KernelExplainer fallback: {e}")
            explainer = shap.KernelExplainer(model_predict, X_background.iloc[:min(50, len(X_background))])
    
    # Calculate SHAP values
    try:
        if scaler is not None:
            # For scaled models, explain original (unscaled) data
            shap_values = explainer.shap_values(X, check_additivity=False)
        else:
            shap_values = explainer.shap_values(X, check_additivity=False)
    except Exception as e:
        print(f"SHAP calculation error: {e}")
        # Return zeros if SHAP fails
        shap_values = np.zeros((len(X), len(X.columns)))
    
    # Handle list output (multi-output)
    if isinstance(shap_values, list):
        shap_values = shap_values[0]
    
    # Convert to DataFrame
    shap_df = pd.DataFrame(shap_values, columns=X.columns, index=X.index)
    
    # Feature importance (mean absolute SHAP)
    importance = shap_df.abs().mean().sort_values(ascending=False)
    importance_df = pd.DataFrame({
        'feature': importance.index,
        'importance': importance.values
    })
    
    return {
        'values': shap_df,
        'importance': importance_df,
        'summary': {
            'mean_abs_shap': importance.mean(),
            'top_features': importance.head(10).to_dict()
        }
    }


def explain_permutation_importance(model: Any,
                                   X: pd.DataFrame,
                                   y: pd.Series,
                                   n_repeats: int = 10,
                                   random_state: int = 42) -> pd.DataFrame:
    """
    Calculate permutation importance
    
    Args:
        model: Trained sklearn-compatible model
        X: Feature matrix
        y: Target variable
        n_repeats: Number of permutation repeats
        random_state: Random seed
        
    Returns:
        DataFrame with feature importance (mean and std)
    """
    if not SKLEARN_AVAILABLE:
        raise ImportError("scikit-learn is required for permutation importance")
    
    # Calculate permutation importance
    perm_importance = permutation_importance(
        model, X, y,
        n_repeats=n_repeats,
        random_state=random_state,
        scoring='neg_mean_squared_error'
    )
    
    # Create DataFrame
    importance_df = pd.DataFrame({
        'feature': X.columns,
        'importance_mean': perm_importance.importances_mean,
        'importance_std': perm_importance.importances_std
    }).sort_values('importance_mean', ascending=False)
    
    return importance_df


def generate_explanation_report(model: Any,
                                X: pd.DataFrame,
                                y: Optional[pd.Series] = None,
                                X_background: Optional[pd.DataFrame] = None,
                                scaler: Optional[Any] = None) -> Dict[str, Any]:
    """
    Generate comprehensive explanation report
    
    Args:
        model: Trained model
        X: Features to explain
        y: True target (optional, for permutation importance)
        X_background: Background dataset for SHAP
        
    Returns:
        Dictionary with all explanation results
    """
    report = {
        'shap': None,
        'permutation': None
    }
    
    # SHAP explanations
    try:
        if SHAP_AVAILABLE:
            report['shap'] = explain_shap(model, X, X_background, scaler=scaler)
    except Exception as e:
        print(f"SHAP explanation failed: {e}")
        import traceback
        traceback.print_exc()
    
    # Permutation importance
    try:
        if SKLEARN_AVAILABLE and y is not None:
            # Ensure model has predict method
            if hasattr(model, 'predict'):
                report['permutation'] = explain_permutation_importance(model, X, y)
    except Exception as e:
        print(f"Permutation importance failed: {e}")
    
    return report


def format_explanation_for_ui(report: Dict[str, Any]) -> str:
    """
    Format explanation report for UI display
    
    Args:
        report: Explanation report from generate_explanation_report
        
    Returns:
        Formatted string for display
    """
    lines = ["=== Пояснення моделі (SHAP) ===\n"]
    
    if report.get('shap'):
        shap_data = report['shap']
        importance_df = shap_data['importance']
        
        # Filter out zero importance features
        non_zero_importance = importance_df[importance_df['importance'] > 1e-10]
        
        if len(non_zero_importance) > 0:
            lines.append("Топ-10 найважливіших ознак:")
            for idx, row in non_zero_importance.head(10).iterrows():
                # Format large numbers with scientific notation if needed
                importance_val = row['importance']
                if importance_val >= 1e6:
                    lines.append(f"  {row['feature']}: {importance_val:.2e}")
                else:
                    lines.append(f"  {row['feature']}: {importance_val:.4f}")
            
            summary = shap_data['summary']
            mean_shap = summary['mean_abs_shap']
            if mean_shap >= 1e6:
                lines.append(f"\nСереднє абсолютне значення SHAP: {mean_shap:.2e}")
            else:
                lines.append(f"\nСереднє абсолютне значення SHAP: {mean_shap:.4f}")
        else:
            lines.append("⚠️ Увага: Всі SHAP значення дорівнюють нулю.\n")
            lines.append("Можливі причини:")
            lines.append("  - Модель не навчалася правильно")
            lines.append("  - Недостатньо даних для навчання")
            lines.append("  - Всі ознаки мають однакове значення")
            lines.append("\nСпробуйте використати метод 'linear' замість 'lightgbm'.")
    
    if report.get('permutation'):
        perm_data = report['permutation']
        lines.append("\n=== Важливість ознак (Permutation) ===\n")
        non_zero_perm = perm_data[perm_data['importance_mean'] > 1e-10]
        if len(non_zero_perm) > 0:
            lines.append("Топ-10 найважливіших ознак:")
            for idx, row in non_zero_perm.head(10).iterrows():
                lines.append(f"  {row['feature']}: {row['importance_mean']:.4f} (±{row['importance_std']:.4f})")
        else:
            lines.append("⚠️ Permutation importance також показує нулі.")
    
    if not report.get('shap') and not report.get('permutation'):
        lines.append("Пояснення недоступні. Встановіть необхідні бібліотеки (shap, scikit-learn).")
    
    return "\n".join(lines)

