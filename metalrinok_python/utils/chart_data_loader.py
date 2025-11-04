"""
Chart Data Loader Utility
Helper functions for loading data for charts, supporting both internal and external data sources
"""

from typing import List, Dict, Any, Optional, Tuple
from core.database import DatabaseManager
from core.constants import ID_POKAZ_PRICE, ID_POKAZ_VOLUME, ID_POKAZ_PPI_C24
from utils.query_builder import QueryBuilder
import logging

logger = logging.getLogger(__name__)


def load_chart_data(
    db: DatabaseManager,
    id_pokaz: int,
    id_prod: Optional[int] = None,
    id_market: Optional[int] = None,
    start_year: Optional[str] = None,
    start_quarter: Optional[str] = None,
    end_year: Optional[str] = None,
    end_quarter: Optional[str] = None
) -> List[Dict[str, Any]]:
    """
    Load chart data from appropriate source (gen_itog/prod_itog/market_itog or MARKET_PROD)
    
    Args:
        db: Database manager
        id_pokaz: Indicator ID
        id_prod: Product ID (optional, for product-specific queries)
        id_market: Market ID (optional, for market-specific queries)
        start_year: Start year filter
        start_quarter: Start quarter filter
        end_year: End year filter
        end_quarter: End quarter filter
        
    Returns:
        List of records with 'z_pokaz' (or 'zn_pokaz'/'znch_pokaz'), 'god', 'kvrt'
    """
    # For external indicators (ID_POKAZ >= 100), always use MARKET_PROD
    if id_pokaz >= 100:
        return _load_from_market_prod(
            db, id_pokaz, id_prod, id_market,
            start_year, start_quarter, end_year, end_quarter
        )
    
    # For internal indicators, ALWAYS prefer aggregated tables (gen_itog/prod_itog/market_itog)
    # Only use MARKET_PROD if aggregated tables are completely empty
    if id_prod is not None:
        results = _load_from_prod_itog(
            db, id_pokaz, id_prod,
            start_year, start_quarter, end_year, end_quarter
        )
        # Only try MARKET_PROD if prod_itog is completely empty
        if not results:
            logger.info(f"No data in prod_itog, trying MARKET_PROD for prod={id_prod}, pokaz={id_pokaz}")
            market_prod_results = _load_from_market_prod(
                db, id_pokaz, id_prod, None,
                start_year, start_quarter, end_year, end_quarter
            )
            # Only return MARKET_PROD if it has data and we're looking for external indicators
            # For internal indicators (id_pokaz < 100), prefer empty result over external data
            if market_prod_results and id_pokaz >= 100:
                return market_prod_results
        return results
    elif id_market is not None:
        results = _load_from_market_itog(
            db, id_pokaz, id_market,
            start_year, start_quarter, end_year, end_quarter
        )
        # Only try MARKET_PROD if market_itog is completely empty
        if not results:
            logger.info(f"No data in market_itog, trying MARKET_PROD for market={id_market}, pokaz={id_pokaz}")
            market_prod_results = _load_from_market_prod(
                db, id_pokaz, None, id_market,
                start_year, start_quarter, end_year, end_quarter
            )
            # Only return MARKET_PROD if it has data and we're looking for external indicators
            if market_prod_results and id_pokaz >= 100:
                return market_prod_results
        return results
    else:
        # Always prefer gen_itog for general queries
        results = _load_from_gen_itog(
            db, id_pokaz,
            start_year, start_quarter, end_year, end_quarter
        )
        # Never supplement gen_itog with MARKET_PROD - they are different data sources
        # MARKET_PROD is only for external indicators (id_pokaz >= 100)
        return results


def _load_from_market_prod(
    db: DatabaseManager,
    id_pokaz: int,
    id_prod: Optional[int],
    id_market: Optional[int],
    start_year: Optional[str],
    start_quarter: Optional[str],
    end_year: Optional[str],
    end_quarter: Optional[str]
) -> List[Dict[str, Any]]:
    """Load data from MARKET_PROD table"""
    query = """
        SELECT 
            mp.VAL_POKAZ as z_pokaz,
            (SELECT god FROM period WHERE period.id_per = mp.id_per) as god,
            (SELECT kvrt FROM period WHERE period.id_per = mp.id_per) as kvrt
        FROM MARKET_PROD mp
        WHERE mp.id_pokaz = :id_pokaz
    """
    
    params = {'id_pokaz': id_pokaz}
    
    if id_prod is not None:
        query += " AND mp.id_prod = :id_prod"
        params['id_prod'] = id_prod
    
    if id_market is not None:
        query += " AND mp.ID_MARKET = :id_market"
        params['id_market'] = id_market
    
    # Add period filter
    from core.constants import COMBOBOX_ALL_VALUE
    all_filters_set = (
        start_year and start_year not in ("Всі", COMBOBOX_ALL_VALUE) and
        start_quarter and start_quarter not in ("Всі", COMBOBOX_ALL_VALUE) and
        end_year and end_year not in ("Всі", COMBOBOX_ALL_VALUE) and
        end_quarter and end_quarter not in ("Всі", COMBOBOX_ALL_VALUE)
    )
    
    if all_filters_set:
        query += """
            AND mp.id_per BETWEEN 
                (SELECT id_per FROM period WHERE god = :start_year AND kvrt = :start_quarter)
                AND
                (SELECT id_per FROM period WHERE god = :end_year AND kvrt = :end_quarter)
        """
        params.update({
            'start_year': int(start_year),
            'start_quarter': int(start_quarter),
            'end_year': int(end_year),
            'end_quarter': int(end_quarter)
        })
    
    query += " ORDER BY god, kvrt"
    
    return db.execute_query(query, params) or []


def _load_from_gen_itog(
    db: DatabaseManager,
    id_pokaz: int,
    start_year: Optional[str],
    start_quarter: Optional[str],
    end_year: Optional[str],
    end_quarter: Optional[str]
) -> List[Dict[str, Any]]:
    """Load data from gen_itog table"""
    query, params = QueryBuilder.build_period_filter_query(
        start_year=start_year,
        start_quarter=start_quarter,
        end_year=end_year,
        end_quarter=end_quarter,
        id_pokaz=id_pokaz
    )
    return db.execute_query(query, params) or []


def _load_from_prod_itog(
    db: DatabaseManager,
    id_pokaz: int,
    id_prod: int,
    start_year: Optional[str],
    start_quarter: Optional[str],
    end_year: Optional[str],
    end_quarter: Optional[str]
) -> List[Dict[str, Any]]:
    """Load data from prod_itog table"""
    from core.constants import COMBOBOX_ALL_VALUE
    if (start_year and start_year not in ("Всі", COMBOBOX_ALL_VALUE) and
        end_year and end_year not in ("Всі", COMBOBOX_ALL_VALUE) and
        start_quarter and start_quarter not in ("Всі", COMBOBOX_ALL_VALUE) and
        end_quarter and end_quarter not in ("Всі", COMBOBOX_ALL_VALUE)):
        query = """
            SELECT DISTINCT zn_pokaz, 
                (SELECT god FROM period WHERE period.id_per = prod_itog.id_per) as god,
                (SELECT kvrt FROM period WHERE period.id_per = prod_itog.id_per) as kvrt
            FROM prod_itog 
            WHERE id_pokaz = :id_pokaz 
                AND id_prod = :id_prod
                AND id_per BETWEEN 
                    (SELECT id_per FROM period WHERE god = :start_year AND kvrt = :start_quarter)
                    AND
                    (SELECT id_per FROM period WHERE god = :end_year AND kvrt = :end_quarter)
            ORDER BY god, kvrt
        """
        params = {
            'id_pokaz': id_pokaz,
            'id_prod': id_prod,
            'start_year': int(start_year),
            'start_quarter': int(start_quarter),
            'end_year': int(end_year),
            'end_quarter': int(end_quarter)
        }
    else:
        query = """
            SELECT DISTINCT zn_pokaz, 
                (SELECT god FROM period WHERE period.id_per = prod_itog.id_per) as god,
                (SELECT kvrt FROM period WHERE period.id_per = prod_itog.id_per) as kvrt
            FROM prod_itog 
            WHERE id_pokaz = :id_pokaz AND id_prod = :id_prod
            ORDER BY god, kvrt
        """
        params = {
            'id_pokaz': id_pokaz,
            'id_prod': id_prod
        }
    
    results = db.execute_query(query, params) or []
    
    # Normalize field names - convert zn_pokaz to z_pokaz for consistency
    for row in results:
        if 'zn_pokaz' in row and 'z_pokaz' not in row:
            row['z_pokaz'] = row['zn_pokaz']
    
    return results


def _load_from_market_itog(
    db: DatabaseManager,
    id_pokaz: int,
    id_market: int,
    start_year: Optional[str],
    start_quarter: Optional[str],
    end_year: Optional[str],
    end_quarter: Optional[str]
) -> List[Dict[str, Any]]:
    """Load data from market_itog table"""
    from core.constants import COMBOBOX_ALL_VALUE
    if (start_year and start_year not in ("Всі", COMBOBOX_ALL_VALUE) and
        end_year and end_year not in ("Всі", COMBOBOX_ALL_VALUE) and
        start_quarter and start_quarter not in ("Всі", COMBOBOX_ALL_VALUE) and
        end_quarter and end_quarter not in ("Всі", COMBOBOX_ALL_VALUE)):
        query = """
            SELECT DISTINCT znch_pokaz, 
                (SELECT god FROM period WHERE period.id_per = market_itog.id_per) as god,
                (SELECT kvrt FROM period WHERE period.id_per = market_itog.id_per) as kvrt
            FROM market_itog 
            WHERE id_pokaz = :id_pokaz 
                AND id_market = :id_market
                AND id_per BETWEEN 
                    (SELECT id_per FROM period WHERE god = :start_year AND kvrt = :start_quarter)
                    AND
                    (SELECT id_per FROM period WHERE god = :end_year AND kvrt = :end_quarter)
            ORDER BY god, kvrt
        """
        params = {
            'id_pokaz': id_pokaz,
            'id_market': id_market,
            'start_year': int(start_year),
            'start_quarter': int(start_quarter),
            'end_year': int(end_year),
            'end_quarter': int(end_quarter)
        }
    else:
        query = """
            SELECT DISTINCT znch_pokaz, 
                (SELECT god FROM period WHERE period.id_per = market_itog.id_per) as god,
                (SELECT kvrt FROM period WHERE period.id_per = market_itog.id_per) as kvrt
            FROM market_itog 
            WHERE id_pokaz = :id_pokaz AND id_market = :id_market
            ORDER BY god, kvrt
        """
        params = {
            'id_pokaz': id_pokaz,
            'id_market': id_market
        }
    
    results = db.execute_query(query, params) or []
    
    # Normalize field names - convert znch_pokaz to z_pokaz for consistency
    for row in results:
        if 'znch_pokaz' in row and 'z_pokaz' not in row:
            row['z_pokaz'] = row['znch_pokaz']
    
    return results

