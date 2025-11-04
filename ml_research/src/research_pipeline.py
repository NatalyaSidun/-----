"""
Research Pipeline
Orchestrates ML model training, evaluation, and economic analysis
"""

import pandas as pd
import numpy as np
from pathlib import Path
from typing import Dict, List, Optional
import logging
from datetime import datetime

from .data_loader import MetalRinokDataLoader
from .economic_models import SimpleProfitModel, AdvancedProfitModel, MarketProfitAnalyzer
from .ml_models import ProfitPredictor, PriceForecaster

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ResearchPipeline:
    """
    Complete research pipeline for ML and economic profit analysis
    """
    
    def __init__(
        self,
        data_loader: Optional[MetalRinokDataLoader] = None,
        output_dir: Optional[str] = None
    ):
        """
        Initialize research pipeline
        
        Args:
            data_loader: Data loader instance (creates new one if None)
            output_dir: Directory for saving results
        """
        self.data_loader = data_loader or MetalRinokDataLoader()
        
        if output_dir is None:
            output_dir = Path(__file__).parent.parent / "results"
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        self.results = {}
        
    def run_full_analysis(
        self,
        start_year: Optional[int] = None,
        start_quarter: Optional[int] = None,
        end_year: Optional[int] = None,
        end_quarter: Optional[int] = None,
        product_ids: Optional[List[int]] = None,
        market_ids: Optional[List[int]] = None
    ) -> Dict:
        """
        Run complete research analysis pipeline
        
        Returns:
            Dictionary with all analysis results
        """
        logger.info("Starting full research analysis...")
        
        # Step 1: Load data
        logger.info("Step 1: Loading data...")
        data = self.data_loader.load_market_data(
            start_year=start_year,
            start_quarter=start_quarter,
            end_year=end_year,
            end_quarter=end_quarter,
            product_ids=product_ids,
            market_ids=market_ids
        )
        
        self.results['data_info'] = {
            'n_records': len(data),
            'date_range': (data['date'].min(), data['date'].max()),
            'n_products': data['product_id'].nunique(),
            'n_markets': data['market_id'].nunique()
        }
        
        # Step 2: Economic analysis
        logger.info("Step 2: Performing economic analysis...")
        economic_results = self._economic_analysis(data)
        self.results['economic_analysis'] = economic_results
        
        # Step 3: ML model training
        logger.info("Step 3: Training ML models...")
        ml_results = self._ml_analysis(data)
        self.results['ml_analysis'] = ml_results
        
        # Step 4: Profit optimization
        logger.info("Step 4: Profit optimization analysis...")
        optimization_results = self._optimization_analysis(data)
        self.results['optimization'] = optimization_results
        
        # Step 5: Generate report
        logger.info("Step 5: Generating research report...")
        self._generate_report()
        
        logger.info("Research analysis complete!")
        return self.results
    
    def _economic_analysis(self, data: pd.DataFrame) -> Dict:
        """Perform economic profit analysis"""
        results = {}
        
        # Simple profit model
        simple_model = SimpleProfitModel(fixed_cost=10000, variable_cost_ratio=0.12)
        
        # Calculate profits
        data['calculated_profit'] = data.apply(
            lambda row: simple_model.calculate_profit(
                row['price'], row['cost'], row['volume']
            ),
            axis=1
        )
        
        # Profitability metrics
        results['overall_profit'] = data['calculated_profit'].sum()
        results['avg_profit_per_record'] = data['calculated_profit'].mean()
        results['profit_by_market'] = data.groupby('market_name')['calculated_profit'].agg(['sum', 'mean', 'std']).to_dict()
        results['profit_by_product'] = data.groupby('product_name')['calculated_profit'].agg(['sum', 'mean', 'std']).to_dict()
        
        # Break-even analysis
        results['break_even_analysis'] = {}
        for market_id in data['market_id'].unique():
            market_data = data[data['market_id'] == market_id]
            avg_price = market_data['price'].mean()
            avg_cost = market_data['cost'].mean()
            
            break_even = simple_model.calculate_break_even_volume(
                avg_price, avg_cost, fixed_cost=10000
            )
            
            results['break_even_analysis'][f'market_{market_id}'] = {
                'break_even_volume': break_even,
                'avg_price': avg_price,
                'avg_cost': avg_cost
            }
        
        # Save results
        results_df = data[['market_name', 'product_name', 'date', 'price', 'cost', 'volume', 'calculated_profit']]
        results_df.to_csv(self.output_dir / 'economic_analysis.csv', index=False)
        
        return results
    
    def _ml_analysis(self, data: pd.DataFrame) -> Dict:
        """Train and evaluate ML models"""
        results = {}
        
        # Prepare data for ML
        if 'profit' not in data.columns:
            data['profit'] = (data['price'] - data['cost']) * data['volume']
        
        # Train multiple models
        models_to_test = ['random_forest', 'gradient_boosting', 'linear', 'ridge']
        
        for model_type in models_to_test:
            logger.info(f"Training {model_type}...")
            predictor = ProfitPredictor(model_type=model_type)
            X, y = predictor.prepare_features(data)
            
            # Train
            metrics = predictor.train(X, y, test_size=0.2)
            
            # Feature importance (for tree models)
            if model_type in ['random_forest', 'gradient_boosting']:
                importance = predictor.get_feature_importance()
                importance.to_csv(
                    self.output_dir / f'feature_importance_{model_type}.csv',
                    index=False
                )
            
            # Save model
            model_path = self.output_dir / f'profit_predictor_{model_type}.pkl'
            predictor.save(str(model_path))
            
            results[model_type] = {
                'metrics': metrics,
                'model_path': str(model_path)
            }
        
        # Select best model
        best_model_type = max(
            models_to_test,
            key=lambda m: results[m]['metrics']['test_r2']
        )
        results['best_model'] = best_model_type
        results['best_model_metrics'] = results[best_model_type]['metrics']
        
        return results
    
    def _optimization_analysis(self, data: pd.DataFrame) -> Dict:
        """Perform profit optimization analysis"""
        results = {}
        
        simple_model = SimpleProfitModel(fixed_cost=10000, variable_cost_ratio=0.12)
        
        # Optimal volume analysis
        optimization_data = []
        
        for _, row in data.iterrows():
            current_profit = simple_model.calculate_profit(
                row['price'], row['cost'], row['volume']
            )
            
            optimal_volume = simple_model.calculate_optimal_volume(
                row['price'], row['cost'], fixed_cost=10000, target_profit=current_profit * 1.2
            )
            
            optimal_profit = simple_model.calculate_profit(
                row['price'], row['cost'], optimal_volume
            )
            
            optimization_data.append({
                'product_id': row['product_id'],
                'market_id': row['market_id'],
                'current_volume': row['volume'],
                'optimal_volume': optimal_volume,
                'current_profit': current_profit,
                'optimal_profit': optimal_profit,
                'profit_increase': optimal_profit - current_profit,
                'volume_increase_pct': ((optimal_volume - row['volume']) / row['volume'] * 100) if row['volume'] > 0 else 0
            })
        
        optimization_df = pd.DataFrame(optimization_data)
        optimization_df.to_csv(self.output_dir / 'optimization_analysis.csv', index=False)
        
        results['summary'] = {
            'avg_profit_increase': optimization_df['profit_increase'].mean(),
            'total_potential_profit_increase': optimization_df['profit_increase'].sum(),
            'avg_volume_increase_pct': optimization_df['volume_increase_pct'].mean()
        }
        
        return results
    
    def _generate_report(self):
        """Generate research report"""
        report_path = self.output_dir / f'research_report_{datetime.now().strftime("%Y%m%d_%H%M%S")}.md'
        
        with open(report_path, 'w') as f:
            f.write("# ML and Economic Profit Research Report\n\n")
            f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            
            # Data Info
            f.write("## Data Overview\n\n")
            if 'data_info' in self.results:
                for key, value in self.results['data_info'].items():
                    f.write(f"- **{key}**: {value}\n")
            
            # Economic Analysis
            f.write("\n## Economic Analysis\n\n")
            if 'economic_analysis' in self.results:
                econ = self.results['economic_analysis']
                f.write(f"- **Overall Profit**: {econ.get('overall_profit', 'N/A')}\n")
                f.write(f"- **Average Profit per Record**: {econ.get('avg_profit_per_record', 'N/A')}\n")
            
            # ML Analysis
            f.write("\n## Machine Learning Model Performance\n\n")
            if 'ml_analysis' in self.results:
                ml = self.results['ml_analysis']
                f.write(f"- **Best Model**: {ml.get('best_model', 'N/A')}\n")
                if 'best_model_metrics' in ml:
                    f.write("\n### Best Model Metrics:\n\n")
                    for key, value in ml['best_model_metrics'].items():
                        f.write(f"- **{key}**: {value:.4f}\n")
            
            # Optimization
            f.write("\n## Profit Optimization Analysis\n\n")
            if 'optimization' in self.results:
                opt = self.results['optimization']
                if 'summary' in opt:
                    f.write(f"- **Average Profit Increase**: {opt['summary'].get('avg_profit_increase', 'N/A')}\n")
                    f.write(f"- **Total Potential Profit Increase**: {opt['summary'].get('total_potential_profit_increase', 'N/A')}\n")
        
        logger.info(f"Research report saved to {report_path}")


if __name__ == "__main__":
    # Example usage
    pipeline = ResearchPipeline()
    results = pipeline.run_full_analysis()
    print("Analysis complete! Results saved to results/ directory.")







