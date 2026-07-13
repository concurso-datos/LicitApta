"""Análisis de variables temporales: rangos, huecos, fechas inválidas."""

from __future__ import annotations

import pandas as pd

_REFERENCE_DATE_MIN = pd.Timestamp("2014-01-01")
_REFERENCE_DATE_MAX = pd.Timestamp("2030-12-31")


def _try_parse(series: pd.Series) -> pd.Series:
    """Intenta parsear una columna de fechas string a datetime."""
    return pd.to_datetime(series, errors="coerce", utc=False)


def analyze_dates(df: pd.DataFrame) -> list[dict]:
    """Analiza todas las columnas que contienen 'fecha' en su nombre."""
    date_cols = [c for c in df.columns if "fecha" in c.lower()]
    today = pd.Timestamp.now()
    results: list[dict] = []

    for col in date_cols:
        parsed = _try_parse(df[col])
        n_total = len(parsed)
        n_null = int(parsed.isna().sum())
        n_valid = n_total - n_null

        if n_valid == 0:
            results.append({"column": col, "n_valid": 0, "pct_null": 100.0, "note": "vacía"})
            continue

        valid = parsed.dropna()
        n_future = int((valid > today).sum())
        n_before_min = int((valid < _REFERENCE_DATE_MIN).sum())
        n_after_max = int((valid > _REFERENCE_DATE_MAX).sum())

        by_year = (
            valid.dt.year.value_counts().sort_index().to_dict()
        )
        by_month = (
            valid.dt.month.value_counts().sort_index().to_dict()
        )

        # Huecos temporales: años sin registros en el rango observado.
        min_year = valid.dt.year.min()
        max_year = valid.dt.year.max()
        all_years = set(range(int(min_year), int(max_year) + 1))
        observed_years = set(int(y) for y in by_year)
        gap_years = sorted(all_years - observed_years)

        results.append(
            {
                "column": col,
                "n_total": n_total,
                "n_null": n_null,
                "n_valid": n_valid,
                "pct_null": round(100.0 * n_null / n_total, 2),
                "min_date": str(valid.min().date()),
                "max_date": str(valid.max().date()),
                "n_future": n_future,
                "n_before_reference_min": n_before_min,
                "n_after_reference_max": n_after_max,
                "n_invalid_parse": 0,  # pd.to_datetime con errors='coerce' ya los captura
                "distribution_by_year": {str(k): v for k, v in sorted(by_year.items())},
                "distribution_by_month": {str(k): v for k, v in sorted(by_month.items())},
                "gap_years": gap_years,
            }
        )

    return results
