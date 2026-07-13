"""Análisis estadístico de variables numéricas (almacenadas como string en raw)."""

from __future__ import annotations

import numpy as np
import pandas as pd

_NUMERIC_COLS = [
    "precio_base", "duracion", "proveedores_invitados",
    "proveedores_que_manifestaron", "respuestas_al_procedimiento",
    "conteo_de_respuestas_a_ofertas", "proveedores_unicos_con",
    "visualizaciones_del", "numero_de_lotes", "valor_total_adjudicacion",
    "proveedores_con_invitacion", "respuestas_externas",
]


def _coerce_numeric(series: pd.Series) -> pd.Series:
    """Convierte a float con coerción (errores → NaN). Sin modificar el DF original."""
    cleaned = (
        series.astype(str)
        .str.replace(r"[,$\s]", "", regex=True)
        .str.replace(",", ".", regex=False)
    )
    return pd.to_numeric(cleaned, errors="coerce")


def _iqr_outliers(s: pd.Series) -> dict:
    q1 = s.quantile(0.25)
    q3 = s.quantile(0.75)
    iqr = q3 - q1
    lower = q1 - 1.5 * iqr
    upper = q3 + 1.5 * iqr
    n_outliers = int(((s < lower) | (s > upper)).sum())
    return {
        "iqr": round(float(iqr), 4),
        "lower_fence": round(float(lower), 4),
        "upper_fence": round(float(upper), 4),
        "n_outliers_iqr": n_outliers,
        "pct_outliers_iqr": round(100.0 * n_outliers / len(s), 2),
    }


def analyze_numerics(df: pd.DataFrame) -> dict:
    """Estadísticas descriptivas + detección de outliers por IQR."""
    present = [c for c in _NUMERIC_COLS if c in df.columns]
    results: list[dict] = []

    for col in present:
        raw_s = df[col]
        s = _coerce_numeric(raw_s)
        n_total = len(s)
        n_null = int(s.isna().sum())
        n_valid = n_total - n_null
        valid = s.dropna()

        if n_valid == 0:
            results.append({"column": col, "n_valid": 0, "error": "sin valores numéricos"})
            continue

        n_zero = int((valid == 0).sum())
        n_negative = int((valid < 0).sum())

        iqr_info = _iqr_outliers(valid)

        # Distribución en bins logarítmicos para variables de rango amplio.
        try:
            if valid.min() > 0:
                bins = np.logspace(np.log10(valid.min()), np.log10(valid.max()), 10)
                hist_counts, hist_edges = np.histogram(valid, bins=bins)
                dist = [
                    {"bin_start": round(float(e), 2), "count": int(c)}
                    for e, c in zip(hist_edges, hist_counts, strict=False)
                ]
            else:
                hist_counts, hist_edges = np.histogram(valid, bins=10)
                dist = [
                    {"bin_start": round(float(e), 2), "count": int(c)}
                    for e, c in zip(hist_edges, hist_counts, strict=False)
                ]
        except Exception:
            dist = []

        results.append(
            {
                "column": col,
                "n_total": n_total,
                "n_null": n_null,
                "n_valid": n_valid,
                "pct_null": round(100.0 * n_null / n_total, 2),
                "n_zero": n_zero,
                "pct_zero": round(100.0 * n_zero / n_valid, 2),
                "n_negative": n_negative,
                "pct_negative": round(100.0 * n_negative / n_valid, 2),
                "min": round(float(valid.min()), 4),
                "max": round(float(valid.max()), 4),
                "mean": round(float(valid.mean()), 4),
                "median": round(float(valid.median()), 4),
                "std": round(float(valid.std()), 4),
                "q1": round(float(valid.quantile(0.25)), 4),
                "q3": round(float(valid.quantile(0.75)), 4),
                "p95": round(float(valid.quantile(0.95)), 4),
                "p99": round(float(valid.quantile(0.99)), 4),
                **iqr_info,
                "distribution_bins": dist,
            }
        )

    return {"numeric_columns_analyzed": len(present), "stats": results}
