# -*- coding: utf-8 -*-
"""
Camada de dados:
- leitura do CSV com fallback (sem esconder erro na 1ª leitura)
- parsing de datas
- filtro "últimos N dias" com suporte a "hoje" fake
"""

from __future__ import annotations

import os
import pandas as pd
from datetime import date, timedelta
from typing import Optional

from config import DATE_COL, TCM_COL

_last_df: pd.DataFrame = pd.DataFrame()
_last_mtime: Optional[float] = None


def parse_dates(df: pd.DataFrame, col: str = DATE_COL) -> pd.DataFrame:
    # Parse robusto: aceita "YYYY-MM-DD" e afins
    df["DATAENVIO_datetime"] = pd.to_datetime(df[col], errors="coerce")
    return df


def parse_tcm(df: pd.DataFrame, col: str = TCM_COL) -> pd.DataFrame:
    df["_TCM_datetime"] = pd.to_datetime(df[col], errors="coerce", dayfirst=True)
    df["_TCM_date"] = df["_TCM_datetime"].dt.date
    return df


def filter_last_days(
    df: pd.DataFrame,
    days: int = 7,
    col: str = "DATAENVIO_datetime",
    today: Optional[date] = None,
) -> pd.DataFrame:
    end = today or date.today()
    start = end - timedelta(days=days - 1)
    return df[df[col].between(pd.to_datetime(start), pd.to_datetime(end))]


def load_data(csv_path: str) -> pd.DataFrame:
    """
    Lê o CSV e retorna o df parseado.
    Se der erro e já houver um df em cache, retorna o cache.
    Se for a 1ª leitura e der erro, propaga a exceção (pra você enxergar o problema).
    """
    global _last_df
    try:
        df = pd.read_csv(csv_path, sep=",")
        df = parse_dates(df, DATE_COL)
        df = parse_tcm(df, TCM_COL)
        _last_df = df
        return df
    except Exception:
        if _last_df.empty:
            raise
        return _last_df


def load_data_if_changed(csv_path: str) -> pd.DataFrame:
    """Só relê se o mtime do arquivo mudou."""
    global _last_mtime, _last_df
    try:
        mtime = os.path.getmtime(csv_path)
    except Exception:
        return _last_df
    if _last_mtime != mtime:
        _last_mtime = mtime
        return load_data(csv_path)
    return _last_df
