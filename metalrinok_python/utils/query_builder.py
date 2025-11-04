"""
SQL Query Builder
Helper functions for building parameterized SQL queries safely
"""

from typing import Dict, Any, Optional, Tuple
from core.constants import (
    ID_POKAZ_PRICE, ID_POKAZ_VOLUME, ID_POKAZ_VAR_COST,
    ID_POKAZ_PROFITAB_PROD
)
from utils.validators import Validator


class QueryBuilder:
    """Helper class for building parameterized SQL queries"""
    
    @staticmethod
    def build_period_filter_query(
        start_year: Optional[str] = None,
        start_quarter: Optional[str] = None,
        end_year: Optional[str] = None,
        end_quarter: Optional[str] = None,
        id_pokaz: int = ID_POKAZ_PRICE
    ) -> Tuple[str, Dict[str, Any]]:
        """
        Build query for filtering by period range with parameterized queries
        Supports both gen_itog (for internal data) and MARKET_PROD (for external data)
        
        Args:
            start_year: Start year (can be "Все")
            start_quarter: Start quarter (can be "Все")
            end_year: End year (can be "Все")
            end_quarter: End quarter (can be "Все")
            id_pokaz: Indicator ID (default: ID_POKAZ_PRICE)
            
        Returns:
            Tuple of (query_string, parameters_dict)
        """
        # Always use gen_itog for internal indicators
        base_query = """
            SELECT 
                z_pokaz,
                (SELECT god FROM period WHERE period.id_per = gen_itog.id_per) as god,
                (SELECT kvrt FROM period WHERE period.id_per = gen_itog.id_per) as kvrt
            FROM gen_itog
            WHERE id_pokaz = :id_pokaz
        """
        
        parameters: Dict[str, Any] = {'id_pokaz': id_pokaz}
        
        # Check if all filters are set (not "Все")
        all_filters_set = (
            Validator.is_not_all(start_year) and
            Validator.is_not_all(start_quarter) and
            Validator.is_not_all(end_year) and
            Validator.is_not_all(end_quarter)
        )
        
        if all_filters_set:
            # Build period range filter
            base_query += """
                AND id_per BETWEEN 
                    (SELECT id_per FROM period WHERE god = :start_year AND kvrt = :start_quarter)
                    AND 
                    (SELECT id_per FROM period WHERE god = :end_year AND kvrt = :end_quarter)
            """
            
            # Validate and convert
            start_year_int = Validator.validate_and_convert_int(start_year, "start_year")
            start_quarter_int = Validator.validate_and_convert_int(start_quarter, "start_quarter")
            end_year_int = Validator.validate_and_convert_int(end_year, "end_year")
            end_quarter_int = Validator.validate_and_convert_int(end_quarter, "end_quarter")
            
            parameters.update({
                'start_year': start_year_int,
                'start_quarter': start_quarter_int,
                'end_year': end_year_int,
                'end_quarter': end_quarter_int
            })
        
        base_query += " ORDER BY god, kvrt"
        
        return base_query, parameters
    
    @staticmethod
    def build_min_max_query(id_pokaz: int = ID_POKAZ_PRICE) -> Tuple[str, Dict[str, Any]]:
        """
        Build query to get min/max values
        Supports both gen_itog (for internal data) and MARKET_PROD (for external data)
        
        Args:
            id_pokaz: Indicator ID
            
        Returns:
            Tuple of (query_string, parameters_dict)
        """
        # Always use gen_itog for internal indicators
        query = """
            SELECT 
                MIN(z_pokaz) as minv,
                MAX(z_pokaz) as maxv
            FROM gen_itog
            WHERE id_pokaz = :id_pokaz
        """
        
        parameters = {'id_pokaz': id_pokaz}
        
        return query, parameters
    
    @staticmethod
    def build_delete_query(
        market_id: int,
        prod_id: int,
        year: int,
        quarter: int
    ) -> Tuple[str, Dict[str, Any]]:
        """
        Build DELETE query (from DeleteData function)
        
        Args:
            market_id: Market ID
            prod_id: Product ID
            year: Year
            quarter: Quarter
            
        Returns:
            Tuple of (query_string, parameters_dict)
        """
        query = """
            DELETE FROM market_prod
            WHERE id_market = :market_id
            AND id_prod = :prod_id
            AND id_pokaz IN (:id_pokaz_0, :id_pokaz_2, :id_pokaz_3, :id_pokaz_6)
            AND id_per = (SELECT id_per FROM period WHERE god = :year AND kvrt = :quarter)
        """
        
        parameters = {
            'market_id': market_id,
            'prod_id': prod_id,
            'year': year,
            'quarter': quarter,
            'id_pokaz_0': ID_POKAZ_PRICE,
            'id_pokaz_2': ID_POKAZ_VAR_COST,
            'id_pokaz_3': ID_POKAZ_PROFITAB_PROD,
            'id_pokaz_6': ID_POKAZ_VOLUME
        }
        
        return query, parameters

