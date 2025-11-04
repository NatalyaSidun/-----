"""
External Data Transformation Module
Unifies external data (PPI, Rebar, HRC, EUR/USD) with internal data through calibration
"""

from __future__ import annotations

import pandas as pd
import numpy as np
from sqlalchemy import text
from typing import Optional
import logging

from core.database import get_database_manager
from core.constants import (
    ID_POKAZ_PRICE,
    ID_POKAZ_PPI_C24,
    ID_POKAZ_REBAR,
    ID_POKAZ_HRC,
    ID_POKAZ_EURUSD,
    COMBOBOX_ALL_VALUE
)

logger = logging.getLogger(__name__)

# ID_PROD is INT (with zerofill display), not CHAR
IS_PROD_STR = False


def _qkey(df: pd.DataFrame) -> pd.Series:
    """Create PERIOD_Q key from GOD and KVRT: '2012Q1', '2012Q2', etc."""
    return df["GOD"].astype(int).astype(str) + "Q" + df["KVRT"].astype(int).astype(str)


def _load_internal_prices(
    start_year: Optional[int] = None,
    start_quarter: Optional[int] = None,
    end_year: Optional[int] = None,
    end_quarter: Optional[int] = None
) -> pd.DataFrame:
    """Load internal price data from MARKET_PROD"""
    db = get_database_manager()
    
    query = """
        SELECT mp.ID_MARKET, mp.ID_PROD, per.GOD, per.KVRT, mp.VAL_POKAZ AS price_uah_t
        FROM MARKET_PROD mp
        JOIN PERIOD per ON per.ID_PER = mp.ID_PER
        WHERE mp.ID_POKAZ = :id_pokaz 
          AND mp.ID_MARKET < 9000 
          AND mp.ID_PROD < 9100
    """
    
    params = {'id_pokaz': ID_POKAZ_PRICE}
    
    # Add period filter if provided
    if (start_year and start_year != COMBOBOX_ALL_VALUE and
        end_year and end_year != COMBOBOX_ALL_VALUE and
        start_quarter and start_quarter != COMBOBOX_ALL_VALUE and
        end_quarter and end_quarter != COMBOBOX_ALL_VALUE):
        query += """
            AND per.ID_PER BETWEEN 
                (SELECT ID_PER FROM PERIOD WHERE GOD = :start_year AND KVRT = :start_quarter)
                AND
                (SELECT ID_PER FROM PERIOD WHERE GOD = :end_year AND KVRT = :end_quarter)
        """
        params.update({
            'start_year': int(start_year),
            'start_quarter': int(start_quarter),
            'end_year': int(end_year),
            'end_quarter': int(end_quarter)
        })
    
    df = pd.read_sql(text(query), db.engine, params=params)
    
    if IS_PROD_STR:
        df["ID_PROD"] = df["ID_PROD"].astype(str).str.zfill(6)
    
    df["PERIOD_Q"] = _qkey(df)
    return df


def _load_external(
    start_year: Optional[int] = None,
    start_quarter: Optional[int] = None,
    end_year: Optional[int] = None,
    end_quarter: Optional[int] = None
) -> pd.DataFrame:
    """Load external data (PPI, Rebar, HRC, EUR/USD) from MARKET_PROD"""
    db = get_database_manager()
    
    query = """
        SELECT mp.ID_MARKET, mp.ID_PROD, mp.ID_POKAZ, per.GOD, per.KVRT, mp.VAL_POKAZ AS val
        FROM MARKET_PROD mp
        JOIN PERIOD per ON per.ID_PER = mp.ID_PER
        WHERE mp.ID_POKAZ IN (:id_ppi, :id_rebar, :id_hrc, :id_eurusd)
          AND mp.ID_MARKET >= 9000 
          AND mp.ID_PROD >= 9100
    """
    
    params = {
        'id_ppi': ID_POKAZ_PPI_C24,
        'id_rebar': ID_POKAZ_REBAR,
        'id_hrc': ID_POKAZ_HRC,
        'id_eurusd': ID_POKAZ_EURUSD
    }
    
    # Add period filter if provided
    if (start_year and start_year != COMBOBOX_ALL_VALUE and
        end_year and end_year != COMBOBOX_ALL_VALUE and
        start_quarter and start_quarter != COMBOBOX_ALL_VALUE and
        end_quarter and end_quarter != COMBOBOX_ALL_VALUE):
        query += """
            AND per.ID_PER BETWEEN 
                (SELECT ID_PER FROM PERIOD WHERE GOD = :start_year AND KVRT = :start_quarter)
                AND
                (SELECT ID_PER FROM PERIOD WHERE GOD = :end_year AND KVRT = :end_quarter)
        """
        params.update({
            'start_year': int(start_year),
            'start_quarter': int(start_quarter),
            'end_year': int(end_year),
            'end_quarter': int(end_quarter)
        })
    
    df = pd.read_sql(text(query), db.engine, params=params)
    df["PERIOD_Q"] = _qkey(df)
    return df


def _load_mapping() -> pd.DataFrame:
    """Load external to internal product mapping"""
    db = get_database_manager()
    try:
        m = pd.read_sql(text("SELECT ext_id_prod, int_id_prod FROM external_mapping"), db.engine)
        if IS_PROD_STR:
            m["int_id_prod"] = m["int_id_prod"].astype(str).str.zfill(6)
        else:
            m["int_id_prod"] = m["int_id_prod"].astype(int)
        return m
    except Exception as e:
        logger.warning(f"Could not load external_mapping table: {e}")
        return pd.DataFrame(columns=["ext_id_prod", "int_id_prod"])


def _ols_calibrate(x: pd.Series, y: pd.Series) -> tuple[float, float]:
    """
    Calibrate external data to internal scale using OLS regression
    
    Returns:
        (intercept, slope) for y = intercept + slope * x
    """
    xy = pd.concat([x, y], axis=1).dropna()
    
    if len(xy) >= 6:
        # Full OLS regression
        X = np.vstack([np.ones(len(xy)), xy.iloc[:, 0].values]).T
        a, b = np.linalg.lstsq(X, xy.iloc[:, 1].values, rcond=None)[0]
        return float(a), float(b)
    
    if len(xy) >= 2:
        # Fallback: simple ratio
        return 0.0, float(y.mean() / x.mean()) if x.mean() else 1.0
    
    # No data: return identity
    return 0.0, 1.0


def build_unified_for_plot(
    start_year: Optional[str] = None,
    start_quarter: Optional[str] = None,
    end_year: Optional[str] = None,
    end_quarter: Optional[str] = None
) -> pd.DataFrame:
    """
    Build unified dataset for plotting (internal + calibrated external data)
    
    Returns:
        DataFrame with columns: PERIOD_Q, series, price_uah_t
    """
    # Convert string filters to int if needed
    start_y = int(start_year) if start_year and start_year != COMBOBOX_ALL_VALUE else None
    start_q = int(start_quarter) if start_quarter and start_quarter != COMBOBOX_ALL_VALUE else None
    end_y = int(end_year) if end_year and end_year != COMBOBOX_ALL_VALUE else None
    end_q = int(end_quarter) if end_quarter and end_quarter != COMBOBOX_ALL_VALUE else None
    
    internal = _load_internal_prices(start_y, start_q, end_y, end_q)
    external = _load_external(start_y, start_q, end_y, end_q)
    mapping = _load_mapping()
    
    if external.empty:
        logger.warning("No external data found")
        base = internal.assign(
            series=lambda d: "Internal: PROD " + d["ID_PROD"].astype(str)
        )[["PERIOD_Q", "series", "price_uah_t"]]
        return base.dropna().sort_values(["series", "PERIOD_Q"])
    
    # Extract EUR/USD for currency conversion
    eurusd = external[external.ID_POKAZ == ID_POKAZ_EURUSD][["PERIOD_Q", "val"]].rename(
        columns={"val": "eur_per_usd"}
    )
    
    # Extract external series
    rebar = external[external.ID_POKAZ == ID_POKAZ_REBAR][["ID_PROD", "PERIOD_Q", "val"]]
    hrc = external[external.ID_POKAZ == ID_POKAZ_HRC][["ID_PROD", "PERIOD_Q", "val"]]
    ppi = external[external.ID_POKAZ == ID_POKAZ_PPI_C24][["ID_PROD", "PERIOD_Q", "val"]]
    
    # Convert USD/t to EUR/t (then calibrate to UAH/t via OLS)
    rebar = rebar.merge(eurusd, on="PERIOD_Q", how="left")
    rebar["x"] = rebar["val"] * rebar["eur_per_usd"]
    
    hrc = hrc.merge(eurusd, on="PERIOD_Q", how="left")
    hrc["x"] = hrc["val"] * hrc["eur_per_usd"]
    
    # PPI is already an index
    ppi = ppi.rename(columns={"val": "x"})
    
    out = []
    
    def calib_series(ext_df: pd.DataFrame, ext_id_prod: int, name: str):
        """Calibrate external series to internal scale"""
        # Find reference internal product
        rowm = mapping[mapping.ext_id_prod == ext_id_prod]
        
        if rowm.empty:
            # Use average of all internal products
            ref = internal.groupby("PERIOD_Q", as_index=False)["price_uah_t"].mean().rename(
                columns={"price_uah_t": "y"}
            )
            logger.info(f"No mapping for {ext_id_prod}, using average internal price")
        else:
            # Use mapped internal product
            ref_id = rowm.iloc[0]["int_id_prod"]
            ref = internal[internal["ID_PROD"] == ref_id][["PERIOD_Q", "price_uah_t"]].rename(
                columns={"price_uah_t": "y"}
            )
            logger.info(f"Calibrating {name} to internal product {ref_id}")
        
        # Calibrate using OLS
        merged = ext_df[["PERIOD_Q", "x"]].merge(ref, on="PERIOD_Q", how="left")
        a, b = _ols_calibrate(merged["x"], merged["y"])
        
        logger.info(f"Calibration {name}: intercept={a:.2f}, slope={b:.4f} (overlap={len(merged.dropna())} periods)")
        
        tmp = ext_df[["PERIOD_Q", "x"]].copy()
        tmp["price_uah_t"] = a + b * tmp["x"]
        tmp["series"] = name
        return tmp.dropna(subset=["price_uah_t"])
    
    # Calibrate each external series
    if not rebar.empty:
        out.append(calib_series(rebar, 9102, "Rebar (calibrated)"))
    
    if not hrc.empty:
        out.append(calib_series(hrc, 9103, "HRC (calibrated)"))
    
    if not ppi.empty:
        out.append(calib_series(ppi, 9101, "PPI C24 (calibrated)"))
    
    # Add internal data
    base = internal.assign(
        series=lambda d: "Internal: PROD " + d["ID_PROD"].astype(str)
    )[["PERIOD_Q", "series", "price_uah_t"]]
    
    df_plot = pd.concat([base] + out, ignore_index=True).dropna()
    return df_plot.sort_values(["series", "PERIOD_Q"])


def rebase100(df: pd.DataFrame, base_period: Optional[str] = None) -> pd.DataFrame:
    """
    Convert prices to indices (base period = 100)
    
    Args:
        df: DataFrame with PERIOD_Q, series, price_uah_t
        base_period: Base period (e.g., '2012Q1'). If None, uses first period
    
    Returns:
        DataFrame with PERIOD_Q, series, index (instead of price_uah_t)
    """
    d = df.copy()
    
    if base_period is None:
        base_period = d["PERIOD_Q"].min()
    
    base = d[d["PERIOD_Q"] == base_period].set_index("series")["price_uah_t"]
    d = d.join(base, on="series", rsuffix="_base")
    d["index"] = 100 * d["price_uah_t"] / d["price_uah_t_base"]
    
    return d[["PERIOD_Q", "series", "index"]].rename(columns={"index": "price_uah_t"})


def build_unified_for_model(target_prod_id: int) -> pd.DataFrame:
    """
    Build dataset for ML model (target = internal price, features = external indicators)
    
    Args:
        target_prod_id: Internal product ID to predict
    
    Returns:
        DataFrame with target 'y' and features (external indicators with lags and pct_change)
    """
    if IS_PROD_STR:
        target_prod_id = str(target_prod_id).zfill(6)
    
    internal = _load_internal_prices()
    target = (
        internal[internal["ID_PROD"] == target_prod_id]
        .sort_values("PERIOD_Q")[["PERIOD_Q", "price_uah_t"]]
        .rename(columns={"price_uah_t": "y"})
    )
    
    external = _load_external()
    
    # Extract external indicators
    eurusd = external[external.ID_POKAZ == ID_POKAZ_EURUSD][["PERIOD_Q", "val"]].rename(
        columns={"val": "eur_per_usd"}
    )
    rebar = external[external.ID_POKAZ == ID_POKAZ_REBAR][["PERIOD_Q", "val"]].rename(
        columns={"val": "rebar_usd_t"}
    )
    hrc = external[external.ID_POKAZ == ID_POKAZ_HRC][["PERIOD_Q", "val"]].rename(
        columns={"val": "hrc_usd_t"}
    )
    ppi = external[external.ID_POKAZ == ID_POKAZ_PPI_C24][["PERIOD_Q", "val"]].rename(
        columns={"val": "ppi_idx"}
    )
    
    # Merge all external data
    X = target[["PERIOD_Q"]].merge(ppi, on="PERIOD_Q", how="left")
    X = X.merge(rebar, on="PERIOD_Q", how="left")
    X = X.merge(hrc, on="PERIOD_Q", how="left")
    X = X.merge(eurusd, on="PERIOD_Q", how="left")
    
    # Create features: percentage changes and lags
    for col in ["ppi_idx", "rebar_usd_t", "hrc_usd_t", "eur_per_usd"]:
        X[col + "_pct"] = X[col].pct_change(fill_method=None)
        X[col + "_lag1"] = X[col].shift(1)
    
    # Standardize features
    def z(s: pd.Series) -> pd.Series:
        std = s.std(ddof=0)
        return (s - s.mean()) / std if std else s * 0
    
    for c in [c for c in X.columns if c.endswith("_pct") or c.endswith("_lag1")]:
        X[c] = z(X[c])
    
    df_model = target.merge(X, on="PERIOD_Q", how="left").dropna().reset_index(drop=True)
    return df_model

