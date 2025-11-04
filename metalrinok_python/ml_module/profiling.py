"""
Data Profiling for ML Module
Provides summary statistics and data quality checks
"""

from __future__ import annotations

import pandas as pd
import numpy as np
from typing import Optional, Dict, Any

from .ml_service import build_cm_frame


def profile_cm_data(level: str = "portfolio_q") -> Dict[str, Any]:
    """
    Profile CM data for quality checks
    
    Args:
        level: Aggregation level ('portfolio_q', 'market_q', 'prod_q')
        
    Returns:
        Dictionary with profiling statistics
    """
    df = build_cm_frame()
    
    if level == "portfolio_q":
        agg_df = df.groupby(["GOD", "KVRT"], as_index=False).agg({
            "CM": "sum",
            "revenue": "sum",
            "var_cost_total": "sum",
            "volume": "sum"
        }).sort_values(["GOD", "KVRT"])
    elif level == "market_q":
        agg_df = df.groupby(["GOD", "KVRT", "NAM_MARKET"], as_index=False).agg({
            "CM": "sum",
            "revenue": "sum",
            "var_cost_total": "sum",
            "volume": "sum"
        }).sort_values(["GOD", "KVRT", "NAM_MARKET"])
    elif level == "prod_q":
        agg_df = df.groupby(["GOD", "KVRT", "NAM_PROD"], as_index=False).agg({
            "CM": "sum",
            "revenue": "sum",
            "var_cost_total": "sum",
            "volume": "sum"
        }).sort_values(["GOD", "KVRT", "NAM_PROD"])
    else:
        raise ValueError(f"Unknown level: {level}")
    
    profile = {
        "level": level,
        "total_periods": len(agg_df),
        "years": sorted(agg_df["GOD"].unique().tolist()) if "GOD" in agg_df.columns else [],
        "quarters": sorted(agg_df["KVRT"].unique().tolist()) if "KVRT" in agg_df.columns else [],
        "missing_values": {
            "CM": agg_df["CM"].isna().sum(),
            "revenue": agg_df["revenue"].isna().sum(),
            "var_cost_total": agg_df["var_cost_total"].isna().sum(),
            "volume": agg_df["volume"].isna().sum()
        },
        "statistics": {
            "CM": {
                "mean": float(agg_df["CM"].mean()) if len(agg_df) > 0 else np.nan,
                "std": float(agg_df["CM"].std()) if len(agg_df) > 0 else np.nan,
                "min": float(agg_df["CM"].min()) if len(agg_df) > 0 else np.nan,
                "max": float(agg_df["CM"].max()) if len(agg_df) > 0 else np.nan,
                "median": float(agg_df["CM"].median()) if len(agg_df) > 0 else np.nan
            },
            "revenue": {
                "mean": float(agg_df["revenue"].mean()) if len(agg_df) > 0 else np.nan,
                "std": float(agg_df["revenue"].std()) if len(agg_df) > 0 else np.nan,
                "min": float(agg_df["revenue"].min()) if len(agg_df) > 0 else np.nan,
                "max": float(agg_df["revenue"].max()) if len(agg_df) > 0 else np.nan
            }
        },
        "data_quality": {
            "has_negative_cm": bool((agg_df["CM"] < 0).any()),
            "has_zero_volume": bool((agg_df["volume"] == 0).any()),
            "has_zero_revenue": bool((agg_df["revenue"] == 0).any())
        }
    }
    
    return profile


def print_profile(level: str = "portfolio_q"):
    """
    Print data profile in readable format
    
    Args:
        level: Aggregation level
    """
    profile = profile_cm_data(level)
    
    print("=" * 70)
    print(f"CM Data Profile - Level: {level}")
    print("=" * 70)
    
    print(f"\nData Span:")
    print(f"  Total periods: {profile['total_periods']}")
    print(f"  Years: {profile['years']}")
    print(f"  Quarters: {profile['quarters']}")
    
    print(f"\nMissing Values:")
    for col, count in profile['missing_values'].items():
        print(f"  {col}: {count}")
    
    print(f"\nCM Statistics:")
    stats = profile['statistics']['CM']
    print(f"  Mean: {stats['mean']:.2f}")
    print(f"  Std:  {stats['std']:.2f}")
    print(f"  Min:  {stats['min']:.2f}")
    print(f"  Max:  {stats['max']:.2f}")
    print(f"  Median: {stats['median']:.2f}")
    
    print(f"\nData Quality:")
    print(f"  Has negative CM: {profile['data_quality']['has_negative_cm']}")
    print(f"  Has zero volume: {profile['data_quality']['has_zero_volume']}")
    print(f"  Has zero revenue: {profile['data_quality']['has_zero_revenue']}")
    
    print("=" * 70)

