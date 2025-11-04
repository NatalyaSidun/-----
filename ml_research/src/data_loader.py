"""
Data Loader Module
Provides functionality to load and preprocess data from MetalRinok database
"""

import pandas as pd
import numpy as np
from sqlalchemy import create_engine, text
from typing import Optional, Dict, List
import yaml
from pathlib import Path
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class MetalRinokDataLoader:
    """
    Data loader for MetalRinok market data
    
    Connects to MySQL database and extracts:
    - Price data (id_pokaz=0)
    - Cost data (id_pokaz=1)
    - Production volume (id_pokaz=6)
    - Profitability indicators (id_pokaz=3,4,7)
    - Market and product information
    """
    
    def __init__(self, config_path: Optional[str] = None):
        """
        Initialize data loader with database configuration
        
        Args:
            config_path: Path to database config YAML file
        """
        if config_path is None:
            config_path = Path(__file__).parent.parent / "config" / "database_config.yaml"
        
        self.config = self._load_config(config_path)
        self.engine = self._create_engine()
        
    def _load_config(self, config_path: str) -> Dict:
        """Load database configuration from YAML file"""
        with open(config_path, 'r') as f:
            return yaml.safe_load(f)
    
    def _create_engine(self):
        """Create SQLAlchemy engine from configuration"""
        db_config = self.config['database']
        connection_string = (
            f"mysql+pymysql://{db_config['username']}:{db_config['password']}"
            f"@{db_config['host']}:{db_config['port']}/{db_config['database']}"
            f"?charset={db_config['charset']}"
        )
        return create_engine(connection_string, pool_pre_ping=True)
    
    def load_market_data(
        self,
        start_year: Optional[int] = None,
        start_quarter: Optional[int] = None,
        end_year: Optional[int] = None,
        end_quarter: Optional[int] = None,
        product_ids: Optional[List[int]] = None,
        market_ids: Optional[List[int]] = None
    ) -> pd.DataFrame:
        """
        Load comprehensive market data with prices, costs, volumes, and profitability
        
        Args:
            start_year: Start year filter
            start_quarter: Start quarter filter
            end_year: End year filter
            end_quarter: End quarter filter
            product_ids: List of product IDs to filter
            market_ids: List of market IDs to filter
            
        Returns:
            DataFrame with columns: period_id, year, quarter, product_id, product_name,
            market_id, market_name, price, cost, volume, profitability_R1, profitability_R2
        """
        query = """
        SELECT 
            p.id_per as period_id,
            p.god as year,
            p.kvrt as quarter,
            prod.id_prod as product_id,
            prod.nam_prod as product_name,
            m.id_market as market_id,
            m.nam_market as market_name,
            MAX(CASE WHEN mp.id_pokaz = 0 THEN mp.val_pokaz END) as price,
            MAX(CASE WHEN mp.id_pokaz = 1 THEN mp.val_pokaz END) as cost,
            MAX(CASE WHEN mp.id_pokaz = 6 THEN mp.val_pokaz END) as volume,
            MAX(CASE WHEN mp.id_pokaz = 3 THEN mp.val_pokaz END) as profitability_R1,
            MAX(CASE WHEN mp.id_pokaz = 4 THEN mp.val_pokaz END) as profitability_R2,
            MAX(CASE WHEN mp.id_pokaz = 7 THEN mp.val_pokaz END) as market_share
        FROM market_prod mp
        JOIN period p ON mp.id_per = p.id_per
        JOIN prod ON mp.id_prod = prod.id_prod
        JOIN market m ON mp.id_market = m.id_market
        WHERE 1=1
        """
        
        params = {}
        
        if start_year and start_quarter:
            query += " AND (p.god > :start_year OR (p.god = :start_year AND p.kvrt >= :start_quarter))"
            params['start_year'] = start_year
            params['start_quarter'] = start_quarter
        
        if end_year and end_quarter:
            query += " AND (p.god < :end_year OR (p.god = :end_year AND p.kvrt <= :end_quarter))"
            params['end_year'] = end_year
            params['end_quarter'] = end_quarter
        
        if product_ids:
            query += f" AND mp.id_prod IN ({','.join(map(str, product_ids))})"
        
        if market_ids:
            query += f" AND mp.id_market IN ({','.join(map(str, market_ids))})"
        
        query += " GROUP BY p.id_per, prod.id_prod, m.id_market ORDER BY p.god, p.kvrt"
        
        logger.info(f"Loading market data with params: {params}")
        df = pd.read_sql(text(query), self.engine, params=params)
        
        # Calculate additional economic indicators
        df['profit_margin'] = (df['price'] - df['cost']) / df['cost'] * 100
        df['revenue'] = df['price'] * df['volume']
        df['total_cost'] = df['cost'] * df['volume']
        df['profit'] = df['revenue'] - df['total_cost']
        df['profit_per_unit'] = df['price'] - df['cost']
        
        # Create time index
        df['date'] = pd.to_datetime(df['year'].astype(str) + '-Q' + df['quarter'].astype(str))
        
        return df
    
    def load_price_time_series(
        self,
        product_id: int,
        market_id: Optional[int] = None
    ) -> pd.DataFrame:
        """
        Load price time series for a specific product
        
        Args:
            product_id: Product ID
            market_id: Optional market ID filter
            
        Returns:
            DataFrame with time series of prices
        """
        query = """
        SELECT 
            p.god as year,
            p.kvrt as quarter,
            mp.val_pokaz as price
        FROM market_prod mp
        JOIN period p ON mp.id_per = p.id_per
        WHERE mp.id_prod = :product_id AND mp.id_pokaz = 0
        """
        
        params = {'product_id': product_id}
        
        if market_id:
            query += " AND mp.id_market = :market_id"
            params['market_id'] = market_id
        
        query += " ORDER BY p.god, p.kvrt"
        
        df = pd.read_sql(text(query), self.engine, params=params)
        df['date'] = pd.to_datetime(df['year'].astype(str) + '-Q' + df['quarter'].astype(str))
        df = df.set_index('date')['price'].to_frame()
        
        return df
    
    def load_profitability_indicators(self) -> pd.DataFrame:
        """Load aggregated profitability indicators"""
        query = """
        SELECT 
            p.god as year,
            p.kvrt as quarter,
            gi.z_pokaz as profitability_value,
            pok.nam_pokaz as indicator_name
        FROM gen_itog gi
        JOIN period p ON gi.id_per = p.id_per
        JOIN pokaz pok ON gi.id_pokaz = pok.id_pokaz
        WHERE gi.id_pokaz IN (3, 4, 7)
        ORDER BY p.god, p.kvrt, gi.id_pokaz
        """
        
        df = pd.read_sql(text(query), self.engine)
        df['date'] = pd.to_datetime(df['year'].astype(str) + '-Q' + df['quarter'].astype(str))
        
        return df
    
    def export_to_csv(self, df: pd.DataFrame, filepath: str):
        """Export DataFrame to CSV file"""
        df.to_csv(filepath, index=False)
        logger.info(f"Data exported to {filepath}")


if __name__ == "__main__":
    # Example usage
    loader = MetalRinokDataLoader()
    
    # Load all market data
    data = loader.load_market_data()
    print(f"Loaded {len(data)} records")
    print(data.head())
    
    # Export to CSV for ML analysis
    loader.export_to_csv(data, "../data/raw/market_data.csv")







