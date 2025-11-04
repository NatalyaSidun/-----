"""
World Bank Pink Sheet Data Fetcher
Fetches steel prices (Rebar, HRC) from World Bank Pink Sheet and converts monthly data to quarterly
"""

import pandas as pd
import requests
import io
from pathlib import Path
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Последняя «Pink Sheet» с помесячными рядами доступна как XLSX
# Прямые ссылки меняются, но структура стабильна (листы Monthly, Annual, Quarterly).
# На дату 2025-10/11 рабочая ссылка на Monthly XLSX:
URL_MONTHLY = "https://thedocs.worldbank.org/en/doc/5d903e848db1d1b83e0ec8f744e55570-0350012021/related/CMO-Historical-Data-Monthly.xlsx"


def fetch_monthly_xlsx() -> pd.ExcelFile:
    """
    Download World Bank Pink Sheet Monthly XLSX file
    
    Returns:
        pd.ExcelFile object
    """
    try:
        logger.info("Fetching World Bank Pink Sheet Monthly XLSX...")
        r = requests.get(URL_MONTHLY, timeout=60)
        r.raise_for_status()
        logger.info(f"✅ Downloaded file ({len(r.content)} bytes)")
        return pd.ExcelFile(io.BytesIO(r.content))
    except Exception as e:
        logger.error(f"Error downloading Pink Sheet: {e}")
        raise


def extract_series(xls: pd.ExcelFile, series_name: str, sheet_name: str = "Monthly Prices") -> pd.DataFrame:
    """
    Extract a time series from Pink Sheet Excel file
    
    Args:
        xls: pd.ExcelFile object
        series_name: Partial name to search for (e.g., "Rebar", "Hot-rolled coil", "Steel")
        sheet_name: Name of the sheet to parse (default: "Monthly Prices")
        
    Returns:
        DataFrame with columns: date, value
    """
    try:
        # Parse sheet without header (structure: header row at index 4, data starts at row 6)
        df = xls.parse(sheet_name, header=None)
        
        logger.info(f"Searching for series containing '{series_name}' in sheet '{sheet_name}'...")
        
        # Headers are in row 4 (index 4)
        headers_row = df.iloc[4]
        
        # Find column index matching series_name (case-insensitive)
        matching_cols = []
        for col_idx, header in enumerate(headers_row):
            if pd.notna(header):
                header_str = str(header).lower()
                if series_name.lower() in header_str:
                    matching_cols.append((col_idx, header))
        
        if not matching_cols:
            logger.warning(f"No columns found matching '{series_name}'")
            logger.info(f"Available columns (first 20): {[str(h) for h in headers_row[:20] if pd.notna(h)]}")
            raise ValueError(f"Could not find series '{series_name}' in sheet '{sheet_name}'")
        
        # Use first matching column
        col_idx, col_name = matching_cols[0]
        logger.info(f"Found series '{col_name}' at column {col_idx}")
        
        # Dates are in column 0, starting from row 6 (index 6)
        # Format: "1960M01", "1960M02", etc.
        date_values = []
        value_values = []
        
        for row_idx in range(6, len(df)):
            # Get date from column 0
            date_str = str(df.iloc[row_idx, 0]).strip()
            
            # Skip if empty or invalid
            if pd.isna(df.iloc[row_idx, 0]) or date_str == 'nan':
                continue
            
            # Parse date format "1960M01" -> "1960-01"
            try:
                if 'M' in date_str:
                    # Format: YYYYMMM or YYYYMNN
                    year_month = date_str.replace('M', '-')
                    if len(year_month) == 7:  # YYYY-MM
                        date_val = pd.to_datetime(year_month, format='%Y-%m', errors='coerce')
                    else:
                        # Try alternative parsing
                        date_val = pd.to_datetime(year_month, errors='coerce')
                else:
                    date_val = pd.to_datetime(date_str, errors='coerce')
                
                if pd.isna(date_val):
                    continue
                
                # Get value from matching column
                val = df.iloc[row_idx, col_idx]
                
                # Skip if value is NaN, "…", or non-numeric
                if pd.isna(val) or str(val).strip() in ['…', 'nan', '', 'None']:
                    continue
                
                try:
                    num_val = float(val)
                    date_values.append(date_val)
                    value_values.append(num_val)
                except (ValueError, TypeError):
                    continue
                    
            except Exception as e:
                logger.debug(f"Skipping row {row_idx} due to error: {e}")
                continue
        
        if not date_values:
            raise ValueError(f"Could not extract any date-value pairs from series '{series_name}'")
        
        out = pd.DataFrame({
            'date': date_values,
            'value': value_values
        })
        
        out = out.dropna(subset=['date', 'value'])
        out = out.sort_values('date').reset_index(drop=True)
        
        logger.info(f"Extracted {len(out)} data points for '{series_name}' (from {date_values[0]} to {date_values[-1]})")
        
        return out
        
    except Exception as e:
        logger.error(f"Error extracting series '{series_name}': {e}")
        raise


def to_quarter(df: pd.DataFrame, col: str, out_col: str) -> pd.DataFrame:
    """
    Convert monthly DataFrame to quarterly
    
    Args:
        df: DataFrame with 'date' and value column
        col: Name of the value column
        out_col: Name for the output column
        
    Returns:
        DataFrame with columns: GOD, KVRT, out_col
    """
    if df.empty:
        logger.warning("Empty DataFrame provided to to_quarter")
        return pd.DataFrame(columns=["GOD", "KVRT", out_col])
    
    # Ensure date is datetime
    if not pd.api.types.is_datetime64_any_dtype(df['date']):
        df['date'] = pd.to_datetime(df['date'])
    
    q = (df.set_index("date")[col]
           .resample("QE")[col].mean()  # QE = quarter end (replaces deprecated 'Q')
           .reset_index())
    
    q["GOD"] = q["date"].dt.year
    q["KVRT"] = q["date"].dt.quarter
    q = q[["GOD", "KVRT", col]].rename(columns={col: out_col})
    
    return q


if __name__ == "__main__":
    # Ensure output directory exists
    Path("out").mkdir(exist_ok=True)
    
    try:
        xls = fetch_monthly_xlsx()
        
        # List available sheets
        logger.info(f"Available sheets: {xls.sheet_names}")
        
        # Extract Rebar series (try different search terms)
        # Note: Rebar and HRC may not be available in all versions of Pink Sheet
        rebar = None
        for search_term in ["Rebar", "Steel, Rebar", "Steel Rebar"]:
            try:
                rebar = extract_series(xls, search_term, sheet_name="Monthly Prices")
                break
            except Exception as e:
                logger.debug(f"Failed with '{search_term}': {e}")
                continue
        
        if rebar is not None and not rebar.empty:
            rebar_q = to_quarter(rebar, "value", "rebar_usd_t")
            rebar_q.to_csv("out/rebar_q.csv", index=False)
            logger.info(f"✅ Saved Rebar data: {len(rebar_q)} quarters")
            print("\nRebar Quarterly Data:")
            print(rebar_q.head(10).to_string(index=False))
            print(f"\n... ({len(rebar_q)} total quarters)")
            print(rebar_q.tail(5).to_string(index=False))
        else:
            logger.warning("Could not extract Rebar data - series may not be available in this version of Pink Sheet")
            logger.info("Note: Rebar data may be available in other World Bank data sources or alternative files")
        
        # Extract HRC series (try different search terms)
        hrc = None
        for search_term in ["Hot-rolled coil", "Hot rolled coil", "HRC", "Steel, Hot-rolled", "Hot-rolled"]:
            try:
                hrc = extract_series(xls, search_term, sheet_name="Monthly Prices")
                break
            except Exception as e:
                logger.debug(f"Failed with '{search_term}': {e}")
                continue
        
        if hrc is not None and not hrc.empty:
            hrc_q = to_quarter(hrc, "value", "hrc_usd_t")
            hrc_q.to_csv("out/hrc_q.csv", index=False)
            logger.info(f"✅ Saved HRC data: {len(hrc_q)} quarters")
            print("\nHRC Quarterly Data:")
            print(hrc_q.head(10).to_string(index=False))
            print(f"\n... ({len(hrc_q)} total quarters)")
            print(hrc_q.tail(5).to_string(index=False))
        else:
            logger.warning("Could not extract HRC data - series may not be available in this version of Pink Sheet")
            logger.info("Note: HRC data may be available in other World Bank data sources or alternative files")
        
        # List available steel-related series for reference
        logger.info("\nAvailable steel-related series in Pink Sheet:")
        df_headers = xls.parse("Monthly Prices", header=None, nrows=5)
        headers_row = df_headers.iloc[4]
        steel_cols = []
        for idx, header in enumerate(headers_row):
            if pd.notna(header):
                header_str = str(header).lower()
                if any(keyword in header_str for keyword in ['steel', 'iron', 'aluminum', 'metal']):
                    steel_cols.append((idx, str(header)))
        
        if steel_cols:
            for col_idx, col_name in steel_cols:
                logger.info(f"  Column {col_idx}: {col_name}")
        else:
            logger.info("  No steel-related series found in this version")
            
    except Exception as e:
        logger.error(f"Failed to process Pink Sheet: {e}")
        import traceback
        traceback.print_exc()

