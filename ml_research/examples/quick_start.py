#!/usr/bin/env python
"""
Quick Start Example
Demonstrates basic usage of the ML research framework
"""

import sys
from pathlib import Path

# Add src to path
sys.path.append(str(Path(__file__).parent.parent / "src"))

from data_loader import MetalRinokDataLoader
from economic_models import SimpleProfitModel
from ml_models import ProfitPredictor
from research_pipeline import ResearchPipeline


def example_data_loading():
    """Example: Load data from database"""
    print("=" * 50)
    print("Example 1: Loading Data")
    print("=" * 50)
    
    loader = MetalRinokDataLoader()
    
    # Load market data
    data = loader.load_market_data(
        start_year=2020,
        start_quarter=1,
        end_year=2023,
        end_quarter=4
    )
    
    print(f"Loaded {len(data)} records")
    print(f"Date range: {data['date'].min()} to {data['date'].max()}")
    print(f"Products: {data['product_id'].nunique()}")
    print(f"Markets: {data['market_id'].nunique()}")
    print("\nFirst 5 records:")
    print(data[['product_name', 'market_name', 'date', 'price', 'cost', 'volume']].head())
    print()


def example_economic_analysis():
    """Example: Economic profit calculations"""
    print("=" * 50)
    print("Example 2: Economic Profit Analysis")
    print("=" * 50)
    
    # Initialize profit model
    model = SimpleProfitModel(fixed_cost=10000, variable_cost_ratio=0.12)
    
    # Example calculations
    price = 100.0
    cost = 70.0
    volume = 1000.0
    
    # Calculate profit
    profit = model.calculate_profit(price, cost, volume)
    print(f"Price: {price}, Cost: {cost}, Volume: {volume}")
    print(f"Profit: {profit:.2f}")
    
    # Calculate profitability ratios
    R1 = model.calculate_profit_margin_R1(price, cost)
    R2 = model.calculate_profit_margin_R2(price, cost)
    print(f"Profitability R1: {R1:.2f}%")
    print(f"Profitability R2: {R2:.2f}%")
    
    # Calculate break-even volume
    break_even = model.calculate_break_even_volume(price, cost, fixed_cost=10000)
    print(f"Break-even volume: {break_even:.2f}")
    print(f"Current volume is {'above' if volume > break_even else 'below'} break-even")
    print()


def example_ml_training():
    """Example: Train ML model"""
    print("=" * 50)
    print("Example 3: ML Model Training")
    print("=" * 50)
    
    # Load data
    loader = MetalRinokDataLoader()
    data = loader.load_market_data()
    
    # Prepare data
    if 'profit' not in data.columns:
        data['profit'] = (data['price'] - data['cost']) * data['volume']
    
    # Initialize and train model
    predictor = ProfitPredictor(model_type='random_forest')
    X, y = predictor.prepare_features(data)
    
    print(f"Training on {len(X)} samples with {len(X.columns)} features")
    print(f"Features: {', '.join(X.columns.tolist())}")
    
    # Train
    metrics = predictor.train(X, y, test_size=0.2)
    
    print("\nTraining Results:")
    print(f"  Test R²: {metrics['test_r2']:.4f}")
    print(f"  Test RMSE: {metrics['test_rmse']:.4f}")
    print(f"  Test MAE: {metrics['test_mae']:.4f}")
    
    # Feature importance
    importance = predictor.get_feature_importance()
    print("\nTop 5 Most Important Features:")
    print(importance.head())
    print()


def example_full_pipeline():
    """Example: Run full research pipeline"""
    print("=" * 50)
    print("Example 4: Full Research Pipeline")
    print("=" * 50)
    
    pipeline = ResearchPipeline()
    
    print("Running complete analysis...")
    results = pipeline.run_full_analysis(
        start_year=2020,
        end_year=2023
    )
    
    print("\nAnalysis Complete!")
    print(f"\nData Overview:")
    print(f"  Records: {results['data_info']['n_records']}")
    print(f"  Date Range: {results['data_info']['date_range']}")
    
    print(f"\nEconomic Analysis:")
    print(f"  Overall Profit: {results['economic_analysis']['overall_profit']:.2f}")
    
    print(f"\nML Analysis:")
    print(f"  Best Model: {results['ml_analysis']['best_model']}")
    print(f"  Best Model R²: {results['ml_analysis']['best_model_metrics']['test_r2']:.4f}")
    
    print(f"\nOptimization:")
    opt_summary = results['optimization']['summary']
    print(f"  Average Profit Increase: {opt_summary['avg_profit_increase']:.2f}")
    print(f"  Total Potential Increase: {opt_summary['total_potential_profit_increase']:.2f}")
    
    print(f"\nResults saved to: {pipeline.output_dir}")
    print()


if __name__ == "__main__":
    print("\n" + "=" * 50)
    print("ML Research Framework - Quick Start Examples")
    print("=" * 50 + "\n")
    
    try:
        # Run examples (comment out any that require database connection)
        example_economic_analysis()
        
        # Uncomment these if you have database configured:
        # example_data_loading()
        # example_ml_training()
        # example_full_pipeline()
        
        print("\n" + "=" * 50)
        print("Examples completed successfully!")
        print("=" * 50)
        
    except Exception as e:
        print(f"\nError: {e}")
        print("\nNote: Some examples require database connection.")
        print("Please configure config/database_config.yaml first.")
        import traceback
        traceback.print_exc()







