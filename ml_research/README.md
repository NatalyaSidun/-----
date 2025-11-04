# ML Research Framework for Economic Profit Models

A comprehensive research framework for training machine learning models and conducting economic profit analysis on metal products market data.

## Overview

This framework provides:

- **Data Loading**: Connect to MetalRinok MySQL database and extract market data
- **Economic Models**: Implement profit calculation models based on the original C++ application
- **ML Models**: Train various machine learning models for profit prediction and price forecasting
- **Research Pipeline**: Automated analysis pipeline for comprehensive research
- **Research Notebooks**: Interactive Jupyter notebooks for exploration and analysis

## Project Structure

```
ml_research/
├── src/                          # Source code
│   ├── __init__.py
│   ├── data_loader.py            # Database connection and data loading
│   ├── economic_models.py        # Economic profit calculation models
│   ├── ml_models.py              # ML model implementations
│   └── research_pipeline.py      # Automated research pipeline
├── notebooks/                     # Jupyter notebooks
│   ├── 01_data_exploration.ipynb
│   └── 02_ml_training.ipynb
├── config/                       # Configuration files
│   └── database_config.yaml      # Database connection settings
├── data/                         # Data directory (created automatically)
│   ├── raw/                      # Raw data exports
│   └── processed/                # Processed data
├── models/                       # Saved ML models (created automatically)
├── results/                      # Research results (created automatically)
├── requirements.txt              # Python dependencies
└── README.md                     # This file
```

## Setup

### 1. Install Dependencies

```bash
cd ml_research
pip install -r requirements.txt
```

### 2. Configure Database

Edit `config/database_config.yaml` with your database credentials:

```yaml
database:
  host: localhost
  port: 3306
  database: metal_rinok
  username: your_username
  password: your_password
```

### 3. Verify Setup

```bash
python -c "from src.data_loader import MetalRinokDataLoader; loader = MetalRinokDataLoader(); print('Connection successful!')"
```

## Usage

### Quick Start: Run Full Research Pipeline

```python
from src.research_pipeline import ResearchPipeline

# Initialize pipeline
pipeline = ResearchPipeline()

# Run complete analysis
results = pipeline.run_full_analysis(
    start_year=2018,
    start_quarter=1,
    end_year=2023,
    end_quarter=4
)

# Results are saved to results/ directory
# Access programmatically:
print(results['ml_analysis']['best_model'])
print(results['economic_analysis']['overall_profit'])
```

### Load and Explore Data

```python
from src.data_loader import MetalRinokDataLoader

loader = MetalRinokDataLoader()

# Load market data
data = loader.load_market_data(
    start_year=2020,
    end_year=2023,
    product_ids=[1, 2, 3],  # Optional filters
    market_ids=[1, 2]        # Optional filters
)

print(data.head())
print(f"Loaded {len(data)} records")
```

### Train ML Models

```python
from src.data_loader import MetalRinokDataLoader
from src.ml_models import ProfitPredictor

# Load data
loader = MetalRinokDataLoader()
data = loader.load_market_data()

# Train model
predictor = ProfitPredictor(model_type='random_forest')
X, y = predictor.prepare_features(data)
metrics = predictor.train(X, y, test_size=0.2)

print(f"Test R²: {metrics['test_r2']:.4f}")
print(f"Test RMSE: {metrics['test_rmse']:.4f}")

# Get feature importance
importance = predictor.get_feature_importance()
print(importance)

# Save model
predictor.save('models/profit_predictor.pkl')
```

### Economic Profit Analysis

```python
from src.economic_models import SimpleProfitModel, AdvancedProfitModel

# Simple profit model
simple_model = SimpleProfitModel(fixed_cost=10000, variable_cost_ratio=0.12)

# Calculate profit
profit = simple_model.calculate_profit(price=100, cost=70, volume=1000)
print(f"Profit: {profit}")

# Calculate break-even volume
break_even = simple_model.calculate_break_even_volume(price=100, cost=70, fixed_cost=10000)
print(f"Break-even volume: {break_even}")

# Calculate profitability ratios
R1 = simple_model.calculate_profit_margin_R1(price=100, cost=70)
R2 = simple_model.calculate_profit_margin_R2(price=100, cost=70)
print(f"R1: {R1}%, R2: {R2}%")
```

### Use Research Notebooks

1. Start Jupyter:
   ```bash
   jupyter notebook
   ```

2. Open notebooks in `notebooks/`:
   - `01_data_exploration.ipynb`: Explore and visualize data
   - `02_ml_training.ipynb`: Train and compare ML models

## Economic Models

### Simple Profit Model

Based on the original C++ calculations:
- **Profit Formula**: `(Price - Cost) × Volume - Fixed Costs - Variable Costs`
- **R1 Profitability**: `(Price - Cost) / Cost × 100`
- **R2 Profitability**: `(Price - Cost) / Price × 100`

### Advanced Profit Model

Includes:
- Rent/profitability considerations
- Market share adjustments
- Per-unit variable costs

## ML Models

### Supported Models

1. **Random Forest**: Best for capturing non-linear relationships
2. **Gradient Boosting**: Strong performance on structured data
3. **Linear Regression**: Baseline model
4. **Ridge Regression**: Regularized linear model
5. **Lasso Regression**: Feature selection with regularization

### Model Selection

The framework automatically selects the best model based on R² score. You can also manually compare models:

```python
models = ['random_forest', 'gradient_boosting', 'linear', 'ridge']
results = {}

for model_type in models:
    predictor = ProfitPredictor(model_type=model_type)
    X, y = predictor.prepare_features(data)
    metrics = predictor.train(X, y)
    results[model_type] = metrics

# Compare
for model, metrics in results.items():
    print(f"{model}: R² = {metrics['test_r2']:.4f}")
```

## Research Output

The research pipeline generates:

1. **Economic Analysis** (`economic_analysis.csv`):
   - Profit by market and product
   - Break-even analysis
   - Profitability metrics

2. **ML Model Results**:
   - Trained models (`profit_predictor_*.pkl`)
   - Feature importance (`feature_importance_*.csv`)
   - Model metrics

3. **Optimization Analysis** (`optimization_analysis.csv`):
   - Optimal production volumes
   - Potential profit increases
   - Volume recommendations

4. **Research Report** (`research_report_*.md`):
   - Comprehensive summary of all analyses
   - Key findings and metrics

## Key Features

- **Database Integration**: Direct connection to MetalRinok MySQL database
- **Multiple ML Algorithms**: Compare various models for best performance
- **Economic Modeling**: Implements profit models from original C++ application
- **Automated Pipeline**: Run complete analysis with one command
- **Interactive Research**: Jupyter notebooks for exploration
- **Comprehensive Output**: CSV files, models, and reports

## Data Schema

The framework expects the following database tables:
- `market_prod`: Market-product data with indicators
- `period`: Time period information (year, quarter)
- `prod`: Product information
- `market`: Market information
- `gen_itog`: General indicators
- `pokaz`: Indicator definitions

### Key Indicators (id_pokaz):
- `0`: Price (zena)
- `1`: Cost (sb)
- `3`: Profitability R1
- `4`: Profitability R2
- `6`: Production volume (prodvol)
- `7`: Market share

## Troubleshooting

### Database Connection Issues

1. Verify database credentials in `config/database_config.yaml`
2. Ensure MySQL server is running
3. Check network connectivity
4. Verify database name and user permissions

### Missing Dependencies

```bash
pip install --upgrade -r requirements.txt
```

### Data Loading Errors

- Check if database tables exist
- Verify date range parameters
- Ensure product_ids and market_ids are valid

## Contributing

To extend the framework:

1. Add new models in `src/ml_models.py`
2. Add new economic models in `src/economic_models.py`
3. Create new notebooks for specific research questions
4. Extend `ResearchPipeline` for additional analyses

## License

This research framework is part of the MetalRinok project.

## Contact

For questions or issues, refer to the main project documentation.







