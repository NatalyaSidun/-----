"""
Machine Learning Models for Economic Profit Prediction and Optimization
"""

import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split, cross_val_score, GridSearchCV
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.linear_model import LinearRegression, Ridge, Lasso
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
from sklearn.preprocessing import StandardScaler, RobustScaler
from typing import Dict, List, Optional, Tuple, Any
import pickle
import logging
from pathlib import Path

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ProfitPredictor:
    """
    ML model for predicting profit based on market conditions
    """
    
    def __init__(self, model_type: str = 'random_forest'):
        """
        Initialize profit predictor
        
        Args:
            model_type: Type of model ('random_forest', 'gradient_boosting', 'linear', 'ridge', 'lasso')
        """
        self.model_type = model_type
        self.model = self._create_model()
        self.scaler = RobustScaler()
        self.feature_names = None
        self.is_fitted = False
        
    def _create_model(self):
        """Create appropriate model based on model_type"""
        models = {
            'random_forest': RandomForestRegressor(
                n_estimators=100,
                max_depth=10,
                random_state=42,
                n_jobs=-1
            ),
            'gradient_boosting': GradientBoostingRegressor(
                n_estimators=100,
                max_depth=5,
                learning_rate=0.1,
                random_state=42
            ),
            'linear': LinearRegression(),
            'ridge': Ridge(alpha=1.0),
            'lasso': Lasso(alpha=1.0)
        }
        return models.get(self.model_type, models['random_forest'])
    
    def prepare_features(self, df: pd.DataFrame) -> Tuple[pd.DataFrame, pd.Series]:
        """
        Prepare features and target from DataFrame
        
        Expected columns: price, cost, volume, year, quarter, product_id, market_id
        Target: profit (calculated or provided)
        """
        # Create features
        features_df = df.copy()
        
        # Create time features
        if 'year' in features_df.columns and 'quarter' in features_df.columns:
            features_df['time_index'] = features_df['year'] * 4 + features_df['quarter']
        
        # Create economic features
        if 'price' in features_df.columns and 'cost' in features_df.columns:
            features_df['price_cost_ratio'] = features_df['price'] / (features_df['cost'] + 1e-6)
            features_df['profit_margin'] = (features_df['price'] - features_df['cost']) / (features_df['cost'] + 1e-6)
        
        # Select feature columns
        feature_cols = [
            'price', 'cost', 'volume',
            'price_cost_ratio', 'profit_margin',
            'year', 'quarter', 'time_index',
            'product_id', 'market_id'
        ]
        
        # Only include columns that exist
        available_cols = [col for col in feature_cols if col in features_df.columns]
        
        X = features_df[available_cols]
        
        # Calculate or use provided target
        if 'profit' in df.columns:
            y = df['profit']
        elif 'price' in df.columns and 'cost' in df.columns and 'volume' in df.columns:
            # Calculate profit: (price - cost) * volume
            y = (df['price'] - df['cost']) * df['volume']
        else:
            raise ValueError("Cannot determine target variable. Provide 'profit' column or 'price', 'cost', 'volume'")
        
        self.feature_names = X.columns.tolist()
        return X, y
    
    def train(
        self,
        X: pd.DataFrame,
        y: pd.Series,
        test_size: float = 0.2,
        scale_features: bool = True,
        hyperparameter_tuning: bool = False
    ) -> Dict[str, float]:
        """
        Train the profit prediction model
        
        Args:
            X: Feature matrix
            y: Target variable
            test_size: Proportion of data for testing
            scale_features: Whether to scale features
            hyperparameter_tuning: Whether to perform hyperparameter tuning
            
        Returns:
            Dictionary with training metrics
        """
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=42
        )
        
        # Scale features if needed (not for tree-based models)
        if scale_features and self.model_type not in ['random_forest', 'gradient_boosting']:
            X_train_scaled = self.scaler.fit_transform(X_train)
            X_test_scaled = self.scaler.transform(X_test)
        else:
            X_train_scaled = X_train
            X_test_scaled = X_test
        
        # Hyperparameter tuning
        if hyperparameter_tuning:
            self._tune_hyperparameters(X_train_scaled, y_train)
        
        # Train model
        logger.info(f"Training {self.model_type} model...")
        self.model.fit(X_train_scaled, y_train)
        
        # Predictions
        y_train_pred = self.model.predict(X_train_scaled)
        y_test_pred = self.model.predict(X_test_scaled)
        
        # Metrics
        metrics = {
            'train_rmse': np.sqrt(mean_squared_error(y_train, y_train_pred)),
            'test_rmse': np.sqrt(mean_squared_error(y_test, y_test_pred)),
            'train_mae': mean_absolute_error(y_train, y_train_pred),
            'test_mae': mean_absolute_error(y_test, y_test_pred),
            'train_r2': r2_score(y_train, y_train_pred),
            'test_r2': r2_score(y_test, y_test_pred)
        }
        
        self.is_fitted = True
        logger.info(f"Training complete. Test R²: {metrics['test_r2']:.4f}")
        
        return metrics
    
    def _tune_hyperparameters(self, X: np.ndarray, y: np.ndarray):
        """Perform hyperparameter tuning"""
        if self.model_type == 'random_forest':
            param_grid = {
                'n_estimators': [50, 100, 200],
                'max_depth': [5, 10, 15],
                'min_samples_split': [2, 5, 10]
            }
        elif self.model_type == 'gradient_boosting':
            param_grid = {
                'n_estimators': [50, 100, 200],
                'max_depth': [3, 5, 7],
                'learning_rate': [0.01, 0.1, 0.2]
            }
        elif self.model_type == 'ridge':
            param_grid = {'alpha': [0.1, 1.0, 10.0, 100.0]}
        elif self.model_type == 'lasso':
            param_grid = {'alpha': [0.1, 1.0, 10.0, 100.0]}
        else:
            return  # No tuning for linear regression
        
        grid_search = GridSearchCV(
            self.model, param_grid, cv=5, scoring='r2', n_jobs=-1
        )
        grid_search.fit(X, y)
        self.model = grid_search.best_estimator_
        logger.info(f"Best parameters: {grid_search.best_params_}")
    
    def predict(self, X: pd.DataFrame) -> np.ndarray:
        """Make predictions"""
        if not self.is_fitted:
            raise ValueError("Model must be trained before making predictions")
        
        # Prepare features (same as training)
        if self.model_type not in ['random_forest', 'gradient_boosting']:
            X_scaled = self.scaler.transform(X)
        else:
            X_scaled = X
        
        return self.model.predict(X_scaled)
    
    def get_feature_importance(self) -> pd.DataFrame:
        """Get feature importance (for tree-based models)"""
        if not hasattr(self.model, 'feature_importances_'):
            raise ValueError(f"{self.model_type} does not support feature importance")
        
        if self.feature_names is None:
            self.feature_names = [f'feature_{i}' for i in range(len(self.model.feature_importances_))]
        
        importance_df = pd.DataFrame({
            'feature': self.feature_names,
            'importance': self.model.feature_importances_
        }).sort_values('importance', ascending=False)
        
        return importance_df
    
    def save(self, filepath: str):
        """Save model to file"""
        model_data = {
            'model': self.model,
            'scaler': self.scaler,
            'feature_names': self.feature_names,
            'model_type': self.model_type
        }
        with open(filepath, 'wb') as f:
            pickle.dump(model_data, f)
        logger.info(f"Model saved to {filepath}")
    
    @classmethod
    def load(cls, filepath: str) -> 'ProfitPredictor':
        """Load model from file"""
        with open(filepath, 'rb') as f:
            model_data = pickle.load(f)
        
        predictor = cls(model_type=model_data['model_type'])
        predictor.model = model_data['model']
        predictor.scaler = model_data['scaler']
        predictor.feature_names = model_data['feature_names']
        predictor.is_fitted = True
        
        return predictor


class PriceForecaster:
    """
    Time series forecasting model for price prediction
    """
    
    def __init__(self, model_type: str = 'gradient_boosting'):
        """
        Initialize price forecaster
        
        Args:
            model_type: Type of forecasting model
        """
        self.model_type = model_type
        self.model = None
        self.scaler = StandardScaler()
        self.lag_features = None
        
    def create_time_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Create time-based features"""
        df = df.copy()
        df['month'] = df.index.month if hasattr(df.index, 'month') else None
        df['quarter'] = df.index.quarter if hasattr(df.index, 'quarter') else None
        df['year'] = df.index.year if hasattr(df.index, 'year') else None
        
        # Lag features
        for lag in [1, 2, 3, 4]:
            df[f'price_lag_{lag}'] = df['price'].shift(lag)
        
        # Moving averages
        df['price_ma_3'] = df['price'].rolling(window=3).mean()
        df['price_ma_6'] = df['price'].rolling(window=6).mean()
        
        # Trend
        df['price_trend'] = df['price'].diff()
        
        return df.dropna()
    
    def train(self, ts: pd.Series):
        """Train price forecasting model"""
        df = ts.to_frame(name='price')
        df = self.create_time_features(df)
        
        X = df.drop('price', axis=1)
        y = df['price']
        
        # Use gradient boosting for time series
        self.model = GradientBoostingRegressor(
            n_estimators=100,
            max_depth=5,
            learning_rate=0.1,
            random_state=42
        )
        
        self.model.fit(X, y)
        self.lag_features = X.columns.tolist()
        
        # Evaluate
        y_pred = self.model.predict(X)
        r2 = r2_score(y, y_pred)
        rmse = np.sqrt(mean_squared_error(y, y_pred))
        
        logger.info(f"Price forecaster trained. R²: {r2:.4f}, RMSE: {rmse:.4f}")
        
        return {'r2': r2, 'rmse': rmse}
    
    def forecast(self, n_periods: int, last_values: Optional[pd.Series] = None) -> np.ndarray:
        """Forecast future prices"""
        if self.model is None:
            raise ValueError("Model must be trained before forecasting")
        
        # This is a simplified forecast - in practice, use proper time series methods
        # like ARIMA, Prophet, or LSTM
        if last_values is None:
            raise ValueError("last_values required for forecasting")
        
        # Use last values to create features for next period
        # This is a simplified approach
        forecast = []
        for i in range(n_periods):
            # Create feature vector from last values
            features = np.array([last_values.iloc[-4:].values])  # Simplified
            pred = self.model.predict(features)
            forecast.append(pred[0])
        
        return np.array(forecast)


if __name__ == "__main__":
    # Example usage
    # Generate sample data
    np.random.seed(42)
    n_samples = 1000
    
    data = pd.DataFrame({
        'price': np.random.uniform(50, 150, n_samples),
        'cost': np.random.uniform(30, 90, n_samples),
        'volume': np.random.uniform(100, 1000, n_samples),
        'year': np.random.randint(2018, 2024, n_samples),
        'quarter': np.random.randint(1, 5, n_samples),
        'product_id': np.random.randint(1, 10, n_samples),
        'market_id': np.random.randint(1, 5, n_samples)
    })
    
    # Train model
    predictor = ProfitPredictor(model_type='random_forest')
    X, y = predictor.prepare_features(data)
    metrics = predictor.train(X, y)
    
    print("Training Metrics:")
    for key, value in metrics.items():
        print(f"  {key}: {value:.4f}")
    
    # Feature importance
    importance = predictor.get_feature_importance()
    print("\nFeature Importance:")
    print(importance)







