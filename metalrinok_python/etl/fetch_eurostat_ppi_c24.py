"""
Eurostat PPI C24 Data Fetcher
Fetches Producer Price Index (PPI) for NACE C24 (Manufacture of basic metals)
from Eurostat API and converts monthly data to quarterly
"""

import pandas as pd
import requests
import json
from pathlib import Path
from typing import Optional
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Eurostat JSON-stat API (official)
# Documentation: https://ec.europa.eu/eurostat/web/json-and-unicode-web-services/getting-started/rest-request
BASE_URL = "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/sts_inpp_m"


def fetch_eurostat_json(dataset: str, filters: dict, format: str = "JSON") -> dict:
    """
    Fetch data from Eurostat JSON-stat API
    
    Args:
        dataset: Dataset code (e.g., 'sts_inpp_m')
        filters: Dictionary of filters (e.g., {'nace_r2': 'C24', 'geo': 'DE'})
        format: Response format ('JSON' or 'CSV')
        
    Returns:
        JSON response as dictionary
    """
    url = f"{BASE_URL}?format={format}&lang=EN"
    
    # Add filters to URL
    for key, value in filters.items():
        url += f"&{key}={value}"
    
    logger.info(f"Fetching from: {url}")
    r = requests.get(url, timeout=60)
    r.raise_for_status()
    
    if format == "JSON":
        return r.json()
    else:
        return r.text


def parse_jsonstat(data: dict) -> pd.DataFrame:
    """
    Parse JSON-stat format from Eurostat
    
    Args:
        data: JSON-stat response dictionary
        
    Returns:
        DataFrame with time and value columns
    """
    # JSON-stat structure uses multi-dimensional indexing
    # Size array: [freq, indic_bt, nace_r2, s_adj, unit, geo, time]
    # ID array: ['freq', 'indic_bt', 'nace_r2', 's_adj', 'unit', 'geo', 'time']
    try:
        dimensions = data.get('dimension', {})
        id_list = data.get('id', [])
        size_list = data.get('size', [])
        values = data.get('value', {})
        
        if not values:
            logger.warning("No values in JSON-stat response")
            return pd.DataFrame(columns=['time', 'value'])
        
        # Find time dimension index (last dimension)
        time_idx = len(id_list) - 1
        
        # Get time dimension
        time_dim = dimensions.get('time', {})
        time_categories = time_dim.get('category', {}).get('index', {})
        
        # Create sorted list of time periods
        time_sorted = sorted(time_categories.items(), key=lambda x: x[1])
        
        # Calculate stride for multi-dimensional indexing
        # Since all dimensions except time have size 1, stride[time_idx] = 1
        # The flat index for time period i with all other dims at 0 is: i
        # But we need to account for the fact that values dict may have gaps
        
        # Extract time periods and values
        records = []
        for time_key, time_category_idx in time_sorted:
            # Try to get value using flat index
            # Since other dimensions are size 1, index = time_category_idx
            flat_idx = time_category_idx
            
            # Try different key formats
            value = values.get(str(flat_idx))
            if value is None:
                value = values.get(flat_idx)
            
            if value is not None:
                try:
                    value_float = float(value)
                    # Parse time format (YYYY-MM)
                    if '-' in time_key and len(time_key) >= 7:
                        parts = time_key.split('-')
                        year = int(parts[0])
                        month = int(parts[1])
                    elif len(time_key) == 6:  # YYYYMM
                        year = int(time_key[:4])
                        month = int(time_key[4:6])
                    else:
                        continue
                    
                    records.append({
                        'time': pd.Timestamp(year=year, month=month, day=1),
                        'value': value_float
                    })
                except (ValueError, TypeError) as e:
                    logger.debug(f"Skipping value {value} for time {time_key}: {e}")
                    continue
        
        if not records:
            logger.warning("No valid records extracted from JSON-stat")
            # Try alternative: iterate through values and match by position
            logger.info("Trying alternative parsing method...")
            time_list = sorted(time_categories.items(), key=lambda x: x[1])
            values_list = sorted(values.items(), key=lambda x: int(x[0]) if x[0].isdigit() else 999999)
            
            for (val_key, val_value), (time_key, time_idx) in zip(values_list, time_list):
                try:
                    value_float = float(val_value)
                    if '-' in time_key and len(time_key) >= 7:
                        parts = time_key.split('-')
                        year = int(parts[0])
                        month = int(parts[1])
                    elif len(time_key) == 6:
                        year = int(time_key[:4])
                        month = int(time_key[4:6])
                    else:
                        continue
                    
                    records.append({
                        'time': pd.Timestamp(year=year, month=month, day=1),
                        'value': value_float
                    })
                except Exception:
                    continue
        
        if not records:
            logger.error("Failed to extract any records")
            return pd.DataFrame(columns=['time', 'value'])
        
        df = pd.DataFrame(records)
        df = df.sort_values('time').reset_index(drop=True)
        
        return df
        
    except Exception as e:
        logger.error(f"Error parsing JSON-stat: {e}")
        logger.debug(f"Data structure: {list(data.keys())}")
        if 'size' in data:
            logger.debug(f"Size: {data['size']}")
        if 'id' in data:
            logger.debug(f"ID: {data['id']}")
        raise


def fetch_ppi(geo_code: str, start_year: int = 2013, end_year: int = 2025) -> pd.DataFrame:
    """
    Fetch PPI data for NACE C24 (Manufacture of basic metals)
    
    Args:
        geo_code: Country code (e.g., 'DE' for Germany, 'EU27_2020' for EU27)
        start_year: Start year for data
        end_year: End year for data
        
    Returns:
        DataFrame with columns: GOD (year), KVRT (quarter), index_value
    """
    # Для PPI total industry by NACE=24 используем таблицу sts_inpp_m
    # Фильтры: NACE_R2=C24, UNIT=I15 (index 2015=100)
    # Note: S_ADJ=SCA может быть недоступен для некоторых комбинаций, пробуем без него
    filters = {
        "nace_r2": "C24",
        "geo": geo_code,
        "unit": "I15"    # Index, 2015=100
        # "s_adj": "SCA",  # Seasonally adjusted - может быть недоступен
    }
    
    try:
        logger.info(f"Fetching PPI data for {geo_code}...")
        
        # Fetch JSON-stat data
        data = fetch_eurostat_json("sts_inpp_m", filters, format="JSON")
        
        # Parse JSON-stat format
        df = parse_jsonstat(data)
        
        if df.empty:
            logger.warning(f"No data returned for {geo_code}")
            return pd.DataFrame(columns=["GOD", "KVRT", "index_value"])
        
        # Filter by date range
        df = df[(df["time"].dt.year >= start_year) & (df["time"].dt.year <= end_year)]
        
        if df.empty:
            logger.warning(f"No data in range {start_year}-{end_year} for {geo_code}")
            return pd.DataFrame(columns=["GOD", "KVRT", "index_value"])
        
        # → кварталы (resample monthly to quarterly)
        q = (df.set_index("time")
               .resample("QE")["value"].mean()  # QE = quarter end (replaces deprecated 'Q')
               .reset_index())
        
        q["GOD"] = q["time"].dt.year
        q["KVRT"] = q["time"].dt.quarter
        q["index_value"] = q["value"]
        
        return q[["GOD", "KVRT", "index_value"]]
        
    except Exception as e:
        logger.error(f"Error fetching PPI data for {geo_code}: {e}")
        raise


if __name__ == "__main__":
    # Ensure output directory exists
    Path("out").mkdir(exist_ok=True)
    
    try:
        de = fetch_ppi("DE")
        de.to_csv("out/ppi_c24_DE_q.csv", index=False)
        logger.info(f"✅ Saved DE data: {len(de)} quarters")
        print(de.head())
    except Exception as e:
        logger.error(f"Failed to fetch DE data: {e}")
    
    try:
        eu = fetch_ppi("EU27_2020")
        eu.to_csv("out/ppi_c24_EU27_q.csv", index=False)
        logger.info(f"✅ Saved EU27 data: {len(eu)} quarters")
        print(eu.head())
    except Exception as e:
        logger.error(f"Failed to fetch EU27 data: {e}")

