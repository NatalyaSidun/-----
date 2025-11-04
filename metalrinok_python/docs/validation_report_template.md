# Validation Report (Iteration 1)

## Data Overview

- **Data span**: 2012–2013 (quarterly)
- **Levels**: portfolio / market / product
- **Metrics**: MAE, RMSE, MAPE
- **Validation method**: Walk-forward validation

## Data Summary

```
Total periods: 3
Available quarters: Q4 (2012), Q1 (2013), Q2 (2013)
Training/Test split: Insufficient data for proper split (only 3 periods)
Note: Using lag-1 naive as fallback (seasonal naive requires 5+ periods)
```

## Baselines

### Naive Lag-1 (Fallback)
- **Model**: Naive lag-1 forecast (fallback, insufficient data for seasonal naive)
- **MAE**: 11,744,770
- **RMSE**: 11,920,120
- **MAPE**: 236.29%
- **n**: 2 (test samples)
- **Note**: With only 3 periods available, seasonal naive (Q-4) is not possible. Using lag-1 as baseline.

### ETS (Exponential Smoothing)
- **Model**: Exponential Smoothing with additive trend and seasonal
- **MAE**: N/A (insufficient data)
- **RMSE**: N/A (insufficient data)
- **MAPE**: N/A (insufficient data)
- **n**: 0 (insufficient data)
- **Notes**: Requires minimum 5 periods for walk-forward validation. Current data: 3 periods.

### ARIMA
- **Model**: ARIMA with seasonal component
- **Order**: (p, d, q)
- **Seasonal Order**: (P, D, Q, s)
- **MAE**: N/A (insufficient data)
- **RMSE**: N/A (insufficient data)
- **MAPE**: N/A (insufficient data)
- **n**: 0 (insufficient data)
- **Notes**: Requires minimum 6 periods for walk-forward validation. Current data: 3 periods.

## Machine Learning Models

### GLM/GAM (Linear Models)
- **Model**: Ridge Regression (with regularization)
- **Features**: CM_lag1, CM_ma2, CM_ma4, revenue_lag1, revenue_ma2, revenue_ma4, var_cost_total_lag1, var_cost_total_ma2, var_cost_total_ma4, volume_lag1, volume_ma2, volume_ma4, Q1, Q2, Q3, Q4
- **MAE**: N/A (insufficient data)
- **RMSE**: N/A (insufficient data)
- **MAPE**: N/A (insufficient data)
- **n**: 0 (insufficient data)
- **Notes**: Requires minimum 6 periods for TimeSeriesSplit. Current data: 3 periods.

### GAM (Generalized Additive Model)
- **Model**: LinearGAM with splines
- **Features**: Same as Linear models
- **MAE**: N/A (insufficient data)
- **RMSE**: N/A (insufficient data)
- **MAPE**: N/A (insufficient data)
- **n**: 0 (insufficient data)
- **Notes**: Not tested due to insufficient data.

### LightGBM (Monotonic Constraints)
- **Model**: LightGBM gradient boosting
- **Monotonic constraints**: Optional (e.g., {"var_cost_total": -1} - increasing var_cost decreases CM)
- **Features**: Same as Linear models
- **MAE**: N/A (insufficient data)
- **RMSE**: N/A (insufficient data)
- **MAPE**: N/A (insufficient data)
- **n**: 0 (insufficient data)
- **Notes**: Requires minimum 6 periods for walk-forward validation. Current data: 3 periods.

### CatBoost (Monotonic Constraints)
- **Model**: CatBoost gradient boosting
- **Monotonic constraints**: Optional (same as LightGBM)
- **Features**: Same as Linear models
- **MAE**: N/A (insufficient data)
- **RMSE**: N/A (insufficient data)
- **MAPE**: N/A (insufficient data)
- **n**: 0 (insufficient data)
- **Notes**: Not tested due to insufficient data.

## Model Comparison

| Model | MAE | RMSE | MAPE | n |
|-------|-----|------|------|---|
| Naive Lag-1 | 11,744,770 | 11,920,120 | 236.29% | 2 |
| ETS | N/A | N/A | N/A | 0 (insufficient data) |
| ARIMA | N/A | N/A | N/A | 0 (insufficient data) |
| Linear (Ridge) | N/A | N/A | N/A | 0 (insufficient data) |
| LightGBM | N/A | N/A | N/A | 0 (insufficient data) |

**Best model**: Naive Lag-1 (only available model with current data)

**Note**: All ML models require more historical data (minimum 5-6 periods) for proper validation. Current dataset has only 3 periods (2012Q4, 2013Q1, 2013Q2).

## Explainability

### Top Drivers (Global Importance)
1. **Price**: [importance value] - [explanation]
2. **Variable Cost**: [importance value] - [explanation]
3. **Volume**: [importance value] - [explanation]
4. **Seasonality**: [importance value] - [explanation]

### Top Drivers (Last Quarter)
- **Period**: [year]Q[quarter]
1. **Feature 1**: [importance value]
2. **Feature 2**: [importance value]
3. **Feature 3**: [importance value]

## Feature Importance Analysis

### Lag Features
- CM_lag1: [importance]
- CM_lag2: [importance]
- CM_lag4: [importance]

### Moving Averages
- CM_ma2: [importance]
- CM_ma4: [importance]

### Seasonality
- Q1, Q2, Q3, Q4: [relative importance]

## Recommendations

1. **Model Selection**: [recommendation based on metrics]
2. **Feature Engineering**: [suggestions for improvement]
3. **Data Collection**: [recommendations for more data]
4. **Model Improvements**: [suggestions for tuning]

## Limitations

- **Data size**: Limited historical data (3 periods: 2012Q4, 2013Q1, 2013Q2)
  - Insufficient for seasonal naive (requires 5+ periods)
  - Insufficient for ETS/ARIMA walk-forward validation (requires 5-6+ periods)
  - Insufficient for ML models with TimeSeriesSplit (requires 6+ periods)
- **Seasonality**: Cannot assess seasonality with only 3 periods
- **Outliers**: 
  - Negative CM values observed (2012Q4: -6.9M, 2013Q2: -11M)
  - High MAPE (236%) indicates high variability in CM
- **External factors**: Not captured in current models

## Next Steps

1. **Collect more historical data**: Aim for at least 8-12 quarters (2-3 years) for proper validation
2. **Expand time span**: Include more years (2014+) if available
3. **Feature engineering**: Once more data is available, validate lag features and moving averages
4. **Model tuning**: Optimize hyperparameters when sufficient data is available
5. **External factors**: Consider adding macroeconomic indicators if available

