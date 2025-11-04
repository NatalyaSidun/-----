"""
Export functions for ML results
Exports DataFrames to CSV and XLSX formats
"""

from pathlib import Path
import pandas as pd


def to_csv(df: pd.DataFrame, path: str) -> None:
    """
    Export DataFrame to CSV file
    
    Args:
        df: DataFrame to export
        path: Output file path
    """
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False, encoding='utf-8-sig')  # UTF-8 with BOM for Excel compatibility


def to_xlsx(df: pd.DataFrame, path: str, sheet_name: str = "cm_core_quarter") -> None:
    """
    Export DataFrame to XLSX file
    
    Args:
        df: DataFrame to export
        path: Output file path
        sheet_name: Excel sheet name (default: "cm_core_quarter")
    """
    try:
        from pandas import ExcelWriter
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        with ExcelWriter(path, engine="openpyxl") as xw:
            df.to_excel(xw, sheet_name=sheet_name, index=False)
    except ImportError:
        raise ImportError("openpyxl is required for XLSX export. Install with: pip install openpyxl")

