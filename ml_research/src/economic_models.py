"""
Economic Profit Models
Implements various economic profit calculation models for metal products market
"""

import numpy as np
import pandas as pd
from typing import Dict, Optional, Tuple
from abc import ABC, abstractmethod
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class BaseProfitModel(ABC):
    """Base class for profit models"""
    
    @abstractmethod
    def calculate_profit(self, price: float, cost: float, volume: float) -> float:
        """Calculate profit given price, cost, and volume"""
        pass
    
    @abstractmethod
    def calculate_optimal_volume(self, price: float, cost: float, fixed_cost: float) -> float:
        """Calculate optimal production volume"""
        pass


class SimpleProfitModel(BaseProfitModel):
    """
    Simple profit model: Profit = (Price - Cost) * Volume - Fixed Costs
    
    Based on the calculations from Input_Unit.cpp:
    - R1 = (price - cost) / cost * 100  [profit margin on cost]
    - R2 = (price - cost) / price * 100  [profit margin on price]
    """
    
    def __init__(self, fixed_cost: float = 0.0, variable_cost_ratio: float = 0.0):
        """
        Initialize simple profit model
        
        Args:
            fixed_cost: Fixed costs (postzatr in original code)
            variable_cost_ratio: Variable cost ratio (0.12 = 12% in original code)
        """
        self.fixed_cost = fixed_cost
        self.variable_cost_ratio = variable_cost_ratio
    
    def calculate_profit(
        self,
        price: float,
        cost: float,
        volume: float,
        fixed_cost: Optional[float] = None
    ) -> float:
        """
        Calculate total profit
        
        Args:
            price: Unit price (zena)
            cost: Unit cost (sb)
            volume: Production volume (prodvol)
            fixed_cost: Fixed costs (overrides instance default)
            
        Returns:
            Total profit
        """
        if fixed_cost is None:
            fixed_cost = self.fixed_cost
        
        # Additional variable costs (from original code: 0.12 * prodvol * cost / 1000)
        variable_cost = self.variable_cost_ratio * volume * cost / 1000
        
        revenue = price * volume
        total_cost = cost * volume + fixed_cost + variable_cost
        
        return revenue - total_cost
    
    def calculate_profit_margin_R1(self, price: float, cost: float) -> float:
        """Calculate R1 profitability: (price - cost) / cost * 100"""
        if cost == 0:
            return 0.0
        return (price - cost) / cost * 100
    
    def calculate_profit_margin_R2(self, price: float, cost: float) -> float:
        """Calculate R2 profitability: (price - cost) / price * 100"""
        if price == 0:
            return 0.0
        return (price - cost) / price * 100
    
    def calculate_optimal_volume(
        self,
        price: float,
        cost: float,
        fixed_cost: Optional[float] = None,
        target_profit: float = 0.0
    ) -> float:
        """
        Calculate optimal production volume to achieve target profit
        
        Based on break-even analysis from Output_Unit.cpp
        
        Args:
            price: Unit price
            cost: Unit cost
            fixed_cost: Fixed costs
            target_profit: Target profit amount
            
        Returns:
            Optimal production volume
        """
        if fixed_cost is None:
            fixed_cost = self.fixed_cost
        
        if price <= cost:
            return np.inf  # Cannot achieve profit
        
        # Break-even: (price - cost) * volume - fixed_cost = target_profit
        # volume = (fixed_cost + target_profit) / (price - cost)
        return (fixed_cost + target_profit) / (price - cost)
    
    def calculate_break_even_volume(
        self,
        price: float,
        cost: float,
        fixed_cost: Optional[float] = None
    ) -> float:
        """Calculate break-even volume"""
        return self.calculate_optimal_volume(price, cost, fixed_cost, target_profit=0.0)


class AdvancedProfitModel(BaseProfitModel):
    """
    Advanced profit model with rent/profitability considerations
    
    Based on calculations from Output_Unit.cpp:
    - Accounts for rent profitability (arentprod/rentprod)
    - Considers market share/dolya
    - Includes per-unit variable costs
    """
    
    def __init__(
        self,
        fixed_cost: float = 0.0,
        rent_profitability: float = 0.0,
        market_share: float = 1.0,
        variable_cost_per_unit: float = 0.0
    ):
        """
        Initialize advanced profit model
        
        Args:
            fixed_cost: Fixed costs (postzatr * dolya)
            rent_profitability: Rent profitability percentage (rentprod/arentprod)
            market_share: Market share ratio (dolya)
            variable_cost_per_unit: Variable cost per unit (perzatr)
        """
        self.fixed_cost = fixed_cost
        self.rent_profitability = rent_profitability
        self.market_share = market_share
        self.variable_cost_per_unit = variable_cost_per_unit
    
    def calculate_profit(
        self,
        price: float,
        cost: float,
        volume: float,
        fixed_cost: Optional[float] = None,
        rent_profitability: Optional[float] = None,
        market_share: Optional[float] = None
    ) -> float:
        """
        Calculate profit with rent and market share considerations
        
        Formula from Output_Unit.cpp:
        Profit = (volume * (price - per_unit_cost) - fixed_cost * (1 + rent/100)) * market_share
        """
        if fixed_cost is None:
            fixed_cost = self.fixed_cost
        if rent_profitability is None:
            rent_profitability = self.rent_profitability
        if market_share is None:
            market_share = self.market_share
        
        # Adjusted fixed cost with rent
        adjusted_fixed_cost = fixed_cost * (1 + rent_profitability / 100) * market_share
        
        # Revenue and costs
        revenue = price * volume * market_share
        variable_cost_total = (self.variable_cost_per_unit + cost) * volume * market_share
        
        return revenue - variable_cost_total - adjusted_fixed_cost
    
    def calculate_optimal_volume(
        self,
        price: float,
        cost: float,
        fixed_cost: Optional[float] = None,
        rent_profitability: Optional[float] = None,
        market_share: Optional[float] = None,
        target_profit: float = 0.0
    ) -> float:
        """
        Calculate optimal volume with rent considerations
        
        Based on break-even formula from Output_Unit.cpp:
        volume = (fixed_cost * (1 + rent/100)) / (price - variable_cost_per_unit - cost)
        """
        if fixed_cost is None:
            fixed_cost = self.fixed_cost
        if rent_profitability is None:
            rent_profitability = self.rent_profitability
        if market_share is None:
            market_share = self.market_share
        
        denominator = price - self.variable_cost_per_unit - cost
        if denominator <= 0:
            return np.inf
        
        adjusted_fixed = fixed_cost * (1 + rent_profitability / 100) / market_share
        
        return (adjusted_fixed + target_profit / market_share) / denominator
    
    def calculate_rent_profitability_impact(
        self,
        price: float,
        cost: float,
        volume: float,
        base_rent: float,
        new_rent: float
    ) -> Dict[str, float]:
        """
        Calculate impact of rent profitability change
        
        Returns:
            Dictionary with profit difference, percentage change, etc.
        """
        base_profit = self.calculate_profit(price, cost, volume, rent_profitability=base_rent)
        new_profit = self.calculate_profit(price, cost, volume, rent_profitability=new_rent)
        
        return {
            'base_profit': base_profit,
            'new_profit': new_profit,
            'profit_difference': new_profit - base_profit,
            'percentage_change': ((new_profit - base_profit) / abs(base_profit) * 100) if base_profit != 0 else 0
        }


class MarketProfitAnalyzer:
    """
    Analyzer for market-wide profit calculations
    
    Aggregates profit across multiple products and markets
    """
    
    @staticmethod
    def aggregate_market_profit(
        df: pd.DataFrame,
        profit_model: BaseProfitModel
    ) -> pd.DataFrame:
        """
        Calculate aggregated profit by market
        
        Args:
            df: DataFrame with columns: market_id, price, cost, volume
            profit_model: Profit model to use for calculations
            
        Returns:
            DataFrame with aggregated profit metrics by market
        """
        results = []
        
        for market_id in df['market_id'].unique():
            market_data = df[df['market_id'] == market_id]
            
            total_profit = 0
            total_revenue = 0
            total_cost = 0
            total_volume = 0
            
            for _, row in market_data.iterrows():
                profit = profit_model.calculate_profit(
                    row['price'],
                    row['cost'],
                    row['volume']
                )
                total_profit += profit
                total_revenue += row['price'] * row['volume']
                total_cost += row['cost'] * row['volume']
                total_volume += row['volume']
            
            avg_price = total_revenue / total_volume if total_volume > 0 else 0
            avg_cost = total_cost / total_volume if total_volume > 0 else 0
            
            results.append({
                'market_id': market_id,
                'market_name': market_data['market_name'].iloc[0],
                'total_profit': total_profit,
                'total_revenue': total_revenue,
                'total_cost': total_cost,
                'total_volume': total_volume,
                'avg_price': avg_price,
                'avg_cost': avg_cost,
                'profit_margin': (avg_price - avg_cost) / avg_cost * 100 if avg_cost > 0 else 0
            })
        
        return pd.DataFrame(results)


if __name__ == "__main__":
    # Example usage
    simple_model = SimpleProfitModel(fixed_cost=10000, variable_cost_ratio=0.12)
    
    # Calculate profit
    profit = simple_model.calculate_profit(price=100, cost=70, volume=1000)
    print(f"Profit: {profit}")
    
    # Calculate break-even
    break_even = simple_model.calculate_break_even_volume(price=100, cost=70, fixed_cost=10000)
    print(f"Break-even volume: {break_even}")
    
    # Calculate profitability ratios
    R1 = simple_model.calculate_profit_margin_R1(price=100, cost=70)
    R2 = simple_model.calculate_profit_margin_R2(price=100, cost=70)
    print(f"R1: {R1}%, R2: {R2}%")







