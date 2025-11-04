"""
Synthetic Data Generation for Small Datasets
Generates additional quarterly periods based on trends and seasonality
"""

import pandas as pd
import numpy as np


def generate_synthetic_quarters(df: pd.DataFrame,
                               target_periods: int = 8,
                               method: str = "trend_seasonal") -> pd.DataFrame:
    """
    Generate synthetic quarterly data based on existing trends
    
    Args:
        df: DataFrame with columns GOD, KVRT and target variables
        target_periods: Number of total periods to generate (including existing)
        method: 'trend_seasonal', 'linear_extrapolation', or 'mean_based'
        
    Returns:
        DataFrame with synthetic data added
    """
    df = df.copy().sort_values(['GOD', 'KVRT'])
    
    existing_periods = len(df)
    periods_to_generate = max(0, target_periods - existing_periods)
    
    if periods_to_generate == 0:
        return df
    
    # Get last period
    last_period = df.iloc[-1]
    start_year = int(last_period['GOD'])
    start_quarter = int(last_period['KVRT'])
    
    # Identify numeric columns to extrapolate
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    exclude_cols = ['GOD', 'KVRT']
    target_cols = [col for col in numeric_cols if col not in exclude_cols]
    
    synthetic_rows = []
    
    if method == "trend_seasonal":
        # Calculate trends and seasonality from existing data
        trends = {}
        seasonal_patterns = {}
        
        for col in target_cols:
            values = df[col].values
            if len(values) >= 2:
                # Linear trend
                trend_slope = (values[-1] - values[0]) / max(1, len(values) - 1)
                trends[col] = trend_slope
                
                # Seasonal pattern (quarter effect)
                quarter_means = df.groupby('KVRT')[col].mean()
                overall_mean = df[col].mean()
                seasonal_patterns[col] = {
                    q: (quarter_means.get(q, overall_mean) / overall_mean - 1.0) 
                    for q in range(1, 5)
                }
            else:
                trends[col] = 0
                seasonal_patterns[col] = {q: 0.0 for q in range(1, 5)}
        
        # Generate synthetic periods
        for i in range(periods_to_generate):
            quarter = start_quarter + i + 1
            year = start_year
            if quarter > 4:
                quarter = quarter - 4
                year += 1
            
            row = {'GOD': year, 'KVRT': quarter}
            
            for col in target_cols:
                last_val = df[col].iloc[-1]
                
                # Apply trend
                trend_value = trends.get(col, 0) * (i + 1)
                
                # Apply seasonality (limit the effect to avoid extreme values)
                seasonal_factor = 1.0 + seasonal_patterns[col].get(quarter, 0.0) * 0.5  # Reduce seasonality impact
                
                # Add some randomness (small, bounded)
                noise_factor = min(0.1, abs(last_val) * 0.05 / max(abs(last_val), 1e6))
                noise = np.random.normal(0, abs(last_val) * noise_factor)
                
                # Calculate synthetic value with bounds
                base_val = last_val + trend_value
                synthetic_val = base_val * seasonal_factor + noise
                
                # Ensure reasonable bounds (avoid extreme values or negatives)
                if col in ['CM', 'revenue', 'volume', 'var_cost_total']:
                    # Don't allow negative, but also limit growth per period
                    min_val = max(0, base_val * 0.3)  # At least 30% of trend value
                    max_val = base_val * 2.5  # Max 2.5x growth
                    synthetic_val = np.clip(synthetic_val, min_val, max_val)
                
                row[col] = synthetic_val
            
            # Copy non-numeric columns from last row
            for col in df.columns:
                if col not in exclude_cols and col not in target_cols:
                    if col in ['NAM_MARKET', 'NAM_PROD']:
                        row[col] = last_period.get(col, '')
                    else:
                        row[col] = last_period.get(col, None)
            
            synthetic_rows.append(row)
    
    elif method == "linear_extrapolation":
        # Simple linear extrapolation
        for i in range(periods_to_generate):
            quarter = start_quarter + i + 1
            year = start_year
            if quarter > 4:
                quarter = quarter - 4
                year += 1
            
            row = {'GOD': year, 'KVRT': quarter}
            
            for col in target_cols:
                if len(df) >= 2:
                    # Linear extrapolation
                    last_two = df[col].iloc[-2:].values
                    slope = last_two[1] - last_two[0]
                    synthetic_val = last_two[1] + slope * (i + 1)
                else:
                    synthetic_val = df[col].iloc[-1]
                
                # Add small noise
                noise = np.random.normal(0, abs(synthetic_val) * 0.03)
                synthetic_val += noise
                
                if col in ['CM', 'revenue', 'volume', 'var_cost_total']:
                    synthetic_val = max(0, synthetic_val)
                
                row[col] = synthetic_val
            
            synthetic_rows.append(row)
    
    else:  # mean_based
        # Use mean with small variations
        for i in range(periods_to_generate):
            quarter = start_quarter + i + 1
            year = start_year
            if quarter > 4:
                quarter = quarter - 4
                year += 1
            
            row = {'GOD': year, 'KVRT': quarter}
            
            for col in target_cols:
                mean_val = df[col].mean()
                std_val = df[col].std()
                synthetic_val = np.random.normal(mean_val, std_val * 0.5)
                
                if col in ['CM', 'revenue', 'volume', 'var_cost_total']:
                    synthetic_val = max(0, synthetic_val)
                
                row[col] = synthetic_val
            
            synthetic_rows.append(row)
    
    # Combine with original data
    synthetic_df = pd.DataFrame(synthetic_rows)
    result = pd.concat([df, synthetic_df], ignore_index=True)
    
    return result.sort_values(['GOD', 'KVRT']).reset_index(drop=True)


def enrich_portfolio_data(df: pd.DataFrame, 
                         target_periods: int = 8) -> pd.DataFrame:
    """
    Enrich portfolio-level aggregated data with synthetic periods
    
    Args:
        df: Portfolio aggregated DataFrame (GOD, KVRT, CM, revenue, etc.)
        target_periods: Target number of periods
        
    Returns:
        Enriched DataFrame with synthetic data marked
    """
    result = generate_synthetic_quarters(df, target_periods, method="trend_seasonal")
    
    # Mark synthetic rows
    original_len = len(df)
    if len(result) > original_len:
        result['is_synthetic'] = False
        result.loc[original_len:, 'is_synthetic'] = True
    else:
        result['is_synthetic'] = False
    
    return result

