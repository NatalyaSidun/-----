"""
Load External Data to MySQL
Loads quarterly data from CSV files (Eurostat PPI, ECB EUR/USD, WB Pink Sheet) into MARKET_PROD table
"""

import pandas as pd
from pathlib import Path
from sqlalchemy import create_engine, text
import logging

# Use existing database configuration
import sys
from pathlib import Path as PathLib

# Add project root to path
project_root = PathLib(__file__).parent.parent
sys.path.insert(0, str(project_root))

from core.database import get_database_manager
from core.config_manager import ConfigManager

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def make_period_id(df: pd.DataFrame) -> pd.Series:
    """
    Create ID_PER from GOD (year) and KVRT (quarter)
    Format: YYYYQ (e.g., 2013Q1 -> 20131, 2013Q2 -> 20132)
    
    Args:
        df: DataFrame with GOD and KVRT columns
        
    Returns:
        Series with ID_PER values
    """
    return df["GOD"] * 10 + df["KVRT"]


def ensure_period_exists(engine, god: int, kvrt: int) -> int:
    """
    Ensure period exists in PERIOD table, return ID_PER
    
    Args:
        engine: SQLAlchemy engine
        god: Year
        kvrt: Quarter
        
    Returns:
        ID_PER value
    """
    id_per = god * 10 + kvrt
    
    with engine.begin() as conn:
        # Check if period exists
        result = conn.execute(
            text("SELECT ID_PER FROM PERIOD WHERE ID_PER = :id_per"),
            {"id_per": id_per}
        ).fetchone()
        
        if result is None:
            # Insert period
            conn.execute(
                text("""
                    INSERT INTO PERIOD (ID_PER, GOD, KVRT)
                    VALUES (:id_per, :god, :kvrt)
                """),
                {"id_per": id_per, "god": god, "kvrt": kvrt}
            )
            logger.debug(f"Created period {god}Q{kvrt} (ID_PER={id_per})")
    
    return id_per


def upsert_market_prod(engine, df: pd.DataFrame, id_market: int, id_prod: int, id_pokaz: int, value_col: str):
    """
    Upsert data into MARKET_PROD table
    
    Args:
        engine: SQLAlchemy engine
        df: DataFrame with GOD, KVRT, and value column
        id_market: Market ID
        id_prod: Product ID
        id_pokaz: Indicator ID
        value_col: Name of the column containing values
    """
    if df.empty:
        logger.warning(f"Skipping upsert: empty DataFrame for market={id_market}, prod={id_prod}, pokaz={id_pokaz}")
        return
    
    df = df.copy()
    
    # Ensure required columns exist
    if "GOD" not in df.columns or "KVRT" not in df.columns:
        raise ValueError(f"DataFrame must contain GOD and KVRT columns. Got: {df.columns.tolist()}")
    
    if value_col not in df.columns:
        raise ValueError(f"Value column '{value_col}' not found. Available: {df.columns.tolist()}")
    
    # Create ID_PER
    df["ID_PER"] = make_period_id(df)
    
    # Add foreign key columns
    df["ID_MARKET"] = id_market
    df["ID_PROD"] = id_prod
    df["ID_POKAZ"] = id_pokaz
    
    # Prepare output DataFrame
    out = df[["ID_MARKET", "ID_PROD", "ID_POKAZ", "ID_PER"]].copy()
    out["VAL_POKAZ"] = pd.to_numeric(df[value_col], errors='coerce')
    
    # Drop rows with NaN values
    out = out.dropna(subset=['VAL_POKAZ'])
    
    if out.empty:
        logger.warning(f"No valid values to insert for market={id_market}, prod={id_prod}, pokaz={id_pokaz}")
        return
    
    # Ensure periods exist
    for _, row in df[["GOD", "KVRT"]].drop_duplicates().iterrows():
        ensure_period_exists(engine, int(row["GOD"]), int(row["KVRT"]))
    
    # Upsert data using ON DUPLICATE KEY UPDATE (MySQL-specific, more efficient)
    with engine.begin() as conn:
        # Check if table has PRIMARY KEY or UNIQUE constraint on (ID_MARKET, ID_PROD, ID_POKAZ, ID_PER)
        # If not, we'll use the slower check-then-insert/update method
        
        # Try using ON DUPLICATE KEY UPDATE (assumes unique constraint exists)
        try:
            # Prepare batch insert
            rows_data = [
                {
                    "m": row.ID_MARKET,
                    "p": row.ID_PROD,
                    "k": row.ID_POKAZ,
                    "per": row.ID_PER,
                    "v": row.VAL_POKAZ
                }
                for row in out.itertuples(index=False)
            ]
            
            # Execute batch upsert using executemany
            stmt = text("""
                INSERT INTO MARKET_PROD (ID_MARKET, ID_PROD, ID_POKAZ, ID_PER, VAL_POKAZ)
                VALUES (:m, :p, :k, :per, :v)
                ON DUPLICATE KEY UPDATE VAL_POKAZ = VALUES(VAL_POKAZ)
            """)
            result = conn.execute(stmt, rows_data)
            
            # MySQL doesn't return detailed insert/update counts with ON DUPLICATE KEY UPDATE
            # We can estimate: if rowcount == len(rows), all were inserts; otherwise mixed
            rowcount = result.rowcount
            logger.info(
                f"Upserted market={id_market}, prod={id_prod}, pokaz={id_pokaz}: "
                f"{len(out)} rows processed (rowcount={rowcount})"
            )
            
        except Exception as e:
            # Fallback to individual inserts/updates if ON DUPLICATE KEY UPDATE fails
            logger.warning(f"ON DUPLICATE KEY UPDATE failed, using fallback method: {e}")
            
            inserted = 0
            updated = 0
            
            for row in out.itertuples(index=False):
                # Check if record exists
                existing = conn.execute(
                    text("""
                        SELECT VAL_POKAZ FROM MARKET_PROD
                        WHERE ID_MARKET = :m AND ID_PROD = :p 
                          AND ID_POKAZ = :k AND ID_PER = :per
                    """),
                    {
                        "m": row.ID_MARKET,
                        "p": row.ID_PROD,
                        "k": row.ID_POKAZ,
                        "per": row.ID_PER
                    }
                ).fetchone()
                
                if existing is None:
                    # Insert
                    conn.execute(
                        text("""
                            INSERT INTO MARKET_PROD (ID_MARKET, ID_PROD, ID_POKAZ, ID_PER, VAL_POKAZ)
                            VALUES (:m, :p, :k, :per, :v)
                        """),
                        {
                            "m": row.ID_MARKET,
                            "p": row.ID_PROD,
                            "k": row.ID_POKAZ,
                            "per": row.ID_PER,
                            "v": row.VAL_POKAZ
                        }
                    )
                    inserted += 1
                else:
                    # Update
                    conn.execute(
                        text("""
                            UPDATE MARKET_PROD
                            SET VAL_POKAZ = :v
                            WHERE ID_MARKET = :m AND ID_PROD = :p 
                              AND ID_POKAZ = :k AND ID_PER = :per
                        """),
                        {
                            "m": row.ID_MARKET,
                            "p": row.ID_PROD,
                            "k": row.ID_POKAZ,
                            "per": row.ID_PER,
                            "v": row.VAL_POKAZ
                        }
                    )
                    updated += 1
            
            logger.info(
                f"Upserted market={id_market}, prod={id_prod}, pokaz={id_pokaz}: "
                f"{inserted} inserted, {updated} updated, {len(out)} total rows"
            )


def load_csv_if_exists(file_path: str, description: str) -> pd.DataFrame:
    """
    Load CSV file if it exists, return empty DataFrame otherwise
    
    Args:
        file_path: Path to CSV file
        description: Description for logging
        
    Returns:
        DataFrame (empty if file doesn't exist)
    """
    path = Path(file_path)
    if not path.exists():
        logger.warning(f"{description} file not found: {file_path}")
        return pd.DataFrame()
    
    try:
        df = pd.read_csv(file_path)
        logger.info(f"Loaded {description}: {len(df)} rows from {file_path}")
        return df
    except Exception as e:
        logger.error(f"Error loading {description} from {file_path}: {e}")
        return pd.DataFrame()


if __name__ == "__main__":
    # Get database connection from existing config
    try:
        db_manager = get_database_manager()
        engine = db_manager.engine
        logger.info("✅ Connected to database")
    except Exception as e:
        logger.error(f"Failed to connect to database: {e}")
        logger.info("Trying to create engine from config...")
        # Fallback: try to create engine directly
        config = ConfigManager()
        host = config.get_string("database", "host", "localhost")
        port = config.get_int("database", "port", 3306)
        database = config.get_string("database", "database", "diplom")
        user = config.get_string("database", "user", "root")
        password = config.get_string("database", "password", "")
        
        if password:
            db_uri = f"mysql+pymysql://{user}:{password}@{host}:{port}/{database}"
        else:
            db_uri = f"mysql+pymysql://{user}@{host}:{port}/{database}"
        
        engine = create_engine(
            db_uri,
            connect_args={
                "charset": "utf8mb4",
                "use_unicode": True,
                "init_command": "SET NAMES utf8mb4 COLLATE utf8mb4_unicode_ci"
            }
        )
        logger.info("✅ Created engine from config")
    
    # Ensure output directory exists
    out_dir = Path("out")
    if not out_dir.exists():
        logger.warning(f"Output directory 'out' does not exist. Please run data fetching scripts first.")
    
    logger.info("=" * 70)
    logger.info("Loading external data into MARKET_PROD table")
    logger.info("=" * 70)
    
    # 1) Eurostat PPI C24
    logger.info("\n1. Loading Eurostat PPI C24 data...")
    de = load_csv_if_exists("out/ppi_c24_DE_q.csv", "Eurostat PPI C24 DE")
    if not de.empty:
        upsert_market_prod(engine, de, id_market=9001, id_prod=9101, id_pokaz=100, value_col="index_value")
    
    eu = load_csv_if_exists("out/ppi_c24_EU27_q.csv", "Eurostat PPI C24 EU27")
    if not eu.empty:
        upsert_market_prod(engine, eu, id_market=9002, id_prod=9101, id_pokaz=100, value_col="index_value")
    
    # 2) ECB EUR/USD
    logger.info("\n2. Loading ECB EUR/USD data...")
    fx = load_csv_if_exists("out/eurusd_q.csv", "ECB EUR/USD")
    if not fx.empty:
        upsert_market_prod(engine, fx, id_market=9003, id_prod=9104, id_pokaz=103, value_col="eurusd")
    
    # 3) WB Pink Sheet (Rebar/HRC)
    logger.info("\n3. Loading World Bank Pink Sheet data...")
    rebar = load_csv_if_exists("out/rebar_q.csv", "WB Rebar")
    if not rebar.empty:
        upsert_market_prod(engine, rebar, id_market=9003, id_prod=9102, id_pokaz=101, value_col="rebar_usd_t")
    
    hrc = load_csv_if_exists("out/hrc_q.csv", "WB HRC")
    if not hrc.empty:
        upsert_market_prod(engine, hrc, id_market=9003, id_prod=9103, id_pokaz=102, value_col="hrc_usd_t")
    
    logger.info("\n" + "=" * 70)
    logger.info("✅ Done: MARKET_PROD upserted for external indicators")
    logger.info("=" * 70)

