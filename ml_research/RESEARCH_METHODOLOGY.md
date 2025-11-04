# Research Methodology

## Overview

This document outlines the research methodology for ML and economic profit modeling in the metal products market analysis project.

## Research Objectives

1. **Predict Profit**: Develop ML models to predict profit based on market conditions
2. **Optimize Production**: Determine optimal production volumes for maximum profit
3. **Market Analysis**: Analyze profitability across different markets and products
4. **Economic Modeling**: Validate and extend economic profit models from original application

## Research Framework

### 1. Data Collection and Preparation

#### Data Sources
- **Primary**: MetalRinok MySQL database
  - Market-product data (`market_prod`)
  - Time periods (`period`)
  - Products (`prod`)
  - Markets (`market`)
  - General indicators (`gen_itog`)

#### Data Cleaning
- Handle missing values
- Remove outliers (using IQR method)
- Normalize units and scales
- Create derived features (profit margins, ratios)

#### Feature Engineering
- **Time Features**: Year, quarter, time index
- **Economic Features**: 
  - Price-cost ratio
  - Profit margin
  - Revenue
  - Total cost
- **Categorical Features**: Product ID, Market ID

### 2. Economic Model Development

#### Simple Profit Model
**Purpose**: Basic profit calculations matching original C++ implementation

**Key Formulas**:
- Profit = (Price - Cost) × Volume - Fixed Costs - Variable Costs
- R1 = (Price - Cost) / Cost × 100
- R2 = (Price - Cost) / Price × 100
- Break-even Volume = Fixed Cost / (Price - Cost)

**Validation**: Compare results with original C++ calculations

#### Advanced Profit Model
**Purpose**: Extended model with rent and market share considerations

**Key Formulas**:
- Adjusted Fixed Cost = Fixed Cost × (1 + Rent/100) × Market Share
- Profit = Revenue - Variable Cost - Adjusted Fixed Cost

### 3. Machine Learning Model Training

#### Model Selection Criteria
1. **Random Forest**: 
   - Handles non-linear relationships
   - Provides feature importance
   - Robust to outliers
   - **Use Case**: General profit prediction

2. **Gradient Boosting**:
   - Strong predictive power
   - Handles complex patterns
   - **Use Case**: Best model selection

3. **Linear/Ridge Regression**:
   - Interpretable coefficients
   - Baseline comparison
   - **Use Case**: Simple relationships, interpretability

#### Model Evaluation Metrics
- **R² Score**: Coefficient of determination (target: >0.8)
- **RMSE**: Root Mean Squared Error (lower is better)
- **MAE**: Mean Absolute Error (lower is better)
- **Cross-Validation**: 5-fold CV for robust estimates

#### Hyperparameter Tuning
- Grid search with cross-validation
- Focus on:
  - Tree depth and number of estimators
  - Learning rate (for boosting)
  - Regularization strength (for linear models)

### 4. Profit Optimization Analysis

#### Break-Even Analysis
- Calculate break-even volumes for each product-market combination
- Identify products operating below break-even
- Recommend production adjustments

#### Optimal Volume Calculation
- For each product-market:
  - Current profit calculation
  - Optimal volume for target profit (e.g., +20%)
  - Required volume increase
  - Potential profit increase

#### Market Aggregation
- Aggregate profit by market
- Identify most/least profitable markets
- Calculate market-wide profitability metrics

### 5. Research Pipeline Execution

#### Phase 1: Data Exploration
1. Load data from database
2. Descriptive statistics
3. Visualizations (trends, distributions)
4. Correlation analysis
5. Identify data quality issues

#### Phase 2: Economic Analysis
1. Apply simple profit model
2. Calculate profitability metrics (R1, R2)
3. Break-even analysis
4. Market/product profitability rankings

#### Phase 3: ML Model Training
1. Prepare features and target
2. Train multiple models
3. Compare performance
4. Select best model
5. Analyze feature importance

#### Phase 4: Optimization
1. Calculate optimal volumes
2. Identify improvement opportunities
3. Estimate potential profit increases

#### Phase 5: Reporting
1. Generate comprehensive report
2. Export results to CSV
3. Save trained models
4. Document findings

## Research Questions

### Primary Questions
1. **What factors most strongly influence profit?**
   - Answer: Feature importance analysis from ML models

2. **Which markets/products are most profitable?**
   - Answer: Economic analysis aggregation

3. **What are optimal production volumes?**
   - Answer: Optimization analysis

4. **How accurate are profit predictions?**
   - Answer: ML model evaluation metrics

### Secondary Questions
1. How do prices and costs correlate over time?
2. What is the relationship between volume and profitability?
3. Which markets show highest growth potential?
4. How sensitive is profit to cost changes?

## Validation Methodology

### Economic Model Validation
1. **Cross-Reference**: Compare Python calculations with C++ results
2. **Edge Cases**: Test with extreme values
3. **Mathematical Verification**: Verify formulas match economic theory

### ML Model Validation
1. **Train-Test Split**: 80-20 split for initial evaluation
2. **Cross-Validation**: 5-fold CV for robust estimates
3. **Out-of-Sample Testing**: Test on future time periods
4. **Baseline Comparison**: Compare against simple models

### Results Validation
1. **Business Logic**: Ensure recommendations make business sense
2. **Expert Review**: Validate with domain experts
3. **Sensitivity Analysis**: Test robustness to parameter changes

## Reporting Standards

### Model Performance Report
- Training and test metrics
- Feature importance rankings
- Prediction accuracy visualization
- Comparison across models

### Economic Analysis Report
- Overall profit summary
- Market/product breakdowns
- Break-even analysis results
- Optimization recommendations

### Research Report Structure
1. **Executive Summary**: Key findings
2. **Methodology**: Approach and methods
3. **Results**: Detailed findings
4. **Recommendations**: Actionable insights
5. **Appendices**: Technical details, data, code

## Future Research Directions

1. **Time Series Forecasting**:
   - Price forecasting using ARIMA/Prophet
   - Demand forecasting
   - Trend analysis

2. **Deep Learning**:
   - LSTM for sequential patterns
   - Neural networks for complex relationships

3. **Causal Analysis**:
   - Identify causal factors affecting profit
   - Intervention analysis

4. **Prescriptive Analytics**:
   - Automated optimization recommendations
   - Decision support systems

5. **Real-Time Analysis**:
   - Stream processing for live data
   - Online learning for model updates

## Ethical Considerations

1. **Data Privacy**: Ensure compliance with data protection regulations
2. **Bias Detection**: Check for biases in model predictions
3. **Transparency**: Document assumptions and limitations
4. **Reproducibility**: Ensure research can be reproduced

## Quality Assurance

### Code Quality
- Follow PEP 8 style guide
- Write docstrings for all functions
- Include error handling
- Add logging for debugging

### Documentation Quality
- Clear explanations
- Code examples
- Visualizations where helpful
- References to original code

### Result Quality
- Verify calculations
- Check for anomalies
- Validate assumptions
- Peer review process

## Resources

### Software Tools
- Python 3.9+
- Scikit-learn
- Pandas, NumPy
- Matplotlib, Seaborn
- Jupyter Notebooks

### Data
- MetalRinok MySQL database
- Historical market data
- Product and market information

### Reference Materials
- Original C++ application code
- Economic theory (profit maximization, break-even analysis)
- ML best practices







