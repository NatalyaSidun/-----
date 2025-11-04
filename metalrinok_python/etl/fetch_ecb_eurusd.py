"""
ECB EUR/USD Exchange Rate Fetcher
Fetches EUR/USD exchange rate from ECB SDW REST API and converts daily data to quarterly

Note: This script requires network access to ECB SDW REST API.
If the API is unavailable, you may need to:
1. Check network connectivity
2. Verify ECB API endpoint is accessible
3. Use alternative data sources (e.g., FRED, Yahoo Finance, etc.)

Documentation: https://data.ecb.europa.eu/help/api/data
"""

import pandas as pd
import requests
import io
from pathlib import Path
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Документация SDW REST: https://data.ecb.europa.eu/help/api/data
# Пример ключа для курсов: EXR.D.USD.EUR.SP00.A (daily USD per EUR, spot, average)
# Alternative: EXR.D.USD.EUR.SP00.A (USD per EUR) или EXR.D.EUR.USD.SP00.A (EUR per USD)

# ECB SDW REST API endpoints (try multiple)
ECB_ENDPOINTS = [
    "https://sdw-wsrest.ecb.europa.eu/service/data/EXR/D.USD.EUR.SP00.A",
    "https://data.ecb.europa.eu/ws/data/EXR/D.USD.EUR.SP00.A",
]

# Fallback: Use ECB Data Portal direct download
ECB_DATA_PORTAL = "https://data.ecb.europa.eu/data-service/data/EXR/D.USD.EUR.SP00.A"


def fetch_eurusd(start: str = "2013-01-01", end: str = "2025-12-31") -> pd.DataFrame:
    """
    Fetch EUR/USD exchange rate from ECB SDW REST API
    
    Args:
        start: Start date (YYYY-MM-DD)
        end: End date (YYYY-MM-DD)
        
    Returns:
        DataFrame with columns: GOD (year), KVRT (quarter), eurusd
    """
    # Try multiple endpoints
    last_error = None
    r = None
    
    for endpoint in ECB_ENDPOINTS:
        try:
            # Try with format=csvdata parameter first
            url = f"{endpoint}?startPeriod={start}&endPeriod={end}&format=csvdata"
            logger.info(f"Trying ECB endpoint: {endpoint}")
            
            r = requests.get(url, headers={"Accept": "text/csv"}, timeout=60)
            r.raise_for_status()
            
            # If successful, break
            if r.status_code == 200 and len(r.text) > 0:
                logger.info(f"✅ Successfully fetched data from {endpoint}")
                break
                
        except (requests.exceptions.RequestException, requests.exceptions.ConnectionError) as e:
            last_error = e
            logger.debug(f"Failed with {endpoint}: {e}")
            continue
    
    # If all endpoints failed, raise error
    if r is None or r.status_code != 200:
        error_msg = f"Failed to fetch data from ECB API. Last error: {last_error}"
        logger.error(error_msg)
        raise ConnectionError(error_msg)
    
    # Try to read CSV
    try:
        df = pd.read_csv(io.StringIO(r.text))
    except:
        # Try with semicolon separator
        df = pd.read_csv(io.StringIO(r.text), sep=";")
    
    # Обычно колонки: TIME_PERIOD, OBS_VALUE
    if "TIME_PERIOD" not in df.columns:
        # Try alternative column names
        for col in df.columns:
            if 'time' in col.lower() or 'date' in col.lower():
                df = df.rename(columns={col: "TIME_PERIOD"})
            if 'value' in col.lower() or 'obs' in col.lower():
                df = df.rename(columns={col: "OBS_VALUE"})
    
    if "TIME_PERIOD" not in df.columns or "OBS_VALUE" not in df.columns:
        logger.warning(f"Unexpected columns: {df.columns.tolist()}")
        # Try to use first two columns
        if len(df.columns) >= 2:
            df = df.rename(columns={df.columns[0]: "TIME_PERIOD", df.columns[1]: "OBS_VALUE"})
        else:
            raise ValueError(f"Could not identify time and value columns. Available: {df.columns.tolist()}")
    
    df = df.rename(columns={"TIME_PERIOD": "date", "OBS_VALUE": "eurusd"})
    
    # Convert date to datetime
    df["date"] = pd.to_datetime(df["date"], errors='coerce')
    df = df.dropna(subset=['date', 'eurusd'])
    
    # Convert value to numeric
    df["eurusd"] = pd.to_numeric(df["eurusd"], errors="coerce")
    df = df.dropna(subset=['eurusd'])
    
    if df.empty:
        logger.warning("No data returned from ECB API")
        return pd.DataFrame(columns=["GOD", "KVRT", "eurusd"])
    
    # → кварталы (resample daily to quarterly)
    m = (df.set_index("date")["eurusd"]
           .resample("QE")["eurusd"].mean()  # QE = quarter end (replaces deprecated 'Q')
           .reset_index())
    
    m["GOD"] = m["date"].dt.year
    m["KVRT"] = m["date"].dt.quarter
    
    return m[["GOD", "KVRT", "eurusd"]]


if __name__ == "__main__":
    # Ensure output directory exists
    Path("out").mkdir(exist_ok=True)
    
    try:
        eurusd = fetch_eurusd()
        eurusd.to_csv("out/eurusd_q.csv", index=False)
        logger.info(f"✅ Saved EUR/USD data: {len(eurusd)} quarters")
        print("\nEUR/USD Quarterly Data:")
        print(eurusd.head(10).to_string(index=False))
        print(f"\n... ({len(eurusd)} total quarters)")
        print(eurusd.tail(5).to_string(index=False))
    except Exception as e:
        logger.error(f"Failed to fetch EUR/USD data: {e}")
        logger.info("Note: If ECB API is unavailable, check network connectivity or use alternative data sources.")
        import traceback
        traceback.print_exc()

