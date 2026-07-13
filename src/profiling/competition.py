"""Análisis detallado de los proxies de competencia (variable objetivo del sistema)."""

from __future__ import annotations

import pandas as pd

_COMPETITION_COLS = [
    "conteo_de_respuestas_a_ofertas",
    "respuestas_al_procedimiento",
    "proveedores_que_manifestaron",
    "proveedores_unicos_con",
]


def _to_float(series: pd.Series) -> pd.Series:
    return pd.to_numeric(series.astype(str).str.strip(), errors="coerce")


def analyze_competition(df: pd.DataFrame) -> dict:
    """Completitud, distribución, correlaciones e inconsistencias entre proxies."""
    n = len(df)
    present = [c for c in _COMPETITION_COLS if c in df.columns]

    # Convertir a numérico sin modificar el DF original.
    numeric: dict[str, pd.Series] = {c: _to_float(df[c]) for c in present}

    # --- Completitud ---
    completeness: list[dict] = []
    for col in present:
        s = numeric[col]
        n_null = int(s.isna().sum())
        n_zero = int((s == 0).sum())
        n_valid = n - n_null
        completeness.append(
            {
                "column": col,
                "n_valid": n_valid,
                "n_null": n_null,
                "n_zero": n_zero,
                "pct_null": round(100.0 * n_null / n, 2),
                "pct_zero": round(100.0 * n_zero / max(n_valid, 1), 2),
                "pct_complete": round(100.0 * n_valid / n, 2),
            }
        )

    # --- Estadísticas descriptivas ---
    stats: list[dict] = []
    for col in present:
        s = numeric[col].dropna()
        if len(s) == 0:
            continue
        dist_bands = {
            "0_offers": int((s == 0).sum()),
            "1_offer": int((s == 1).sum()),
            "2_5_offers": int(((s >= 2) & (s <= 5)).sum()),
            "6_10_offers": int(((s >= 6) & (s <= 10)).sum()),
            "11_plus_offers": int((s > 10).sum()),
        }
        stats.append(
            {
                "column": col,
                "min": float(s.min()),
                "max": float(s.max()),
                "mean": round(float(s.mean()), 3),
                "median": float(s.median()),
                "std": round(float(s.std()), 3),
                "q1": float(s.quantile(0.25)),
                "q3": float(s.quantile(0.75)),
                "p95": float(s.quantile(0.95)),
                "p99": float(s.quantile(0.99)),
                "distribution_bands": dist_bands,
            }
        )

    # --- Correlaciones entre proxies (filas donde todos tienen valor) ---
    corr_df = pd.DataFrame({c: numeric[c] for c in present}).dropna()
    if len(corr_df) > 5:
        corr_matrix = corr_df.corr(method="spearman").round(3).to_dict()
    else:
        corr_matrix = {}

    # --- Inconsistencias lógicas ---
    inconsistencies: list[dict] = []
    if all(c in numeric for c in ["conteo_de_respuestas_a_ofertas", "respuestas_al_procedimiento"]):
        a = numeric["conteo_de_respuestas_a_ofertas"]
        b = numeric["respuestas_al_procedimiento"]
        both = (~a.isna()) & (~b.isna())
        # conteo_respuestas_ofertas debería ser <= respuestas_al_procedimiento
        # (las respuestas a ofertas son un subconjunto del total de respuestas).
        mask = both & (a > b)
        n_inc = int(mask.sum())
        inconsistencies.append(
            {
                "rule": "conteo_de_respuestas_a_ofertas > respuestas_al_procedimiento",
                "description": (
                    "El conteo de respuestas a ofertas NO debería superar el total de "
                    "respuestas al procedimiento (regla de subconjunto)."
                ),
                "n_violations": n_inc,
                "pct_violations": round(100.0 * n_inc / max(int(both.sum()), 1), 2),
            }
        )

    if "proveedores_que_manifestaron" in numeric and "conteo_de_respuestas_a_ofertas" in numeric:
        m = numeric["proveedores_que_manifestaron"]
        o = numeric["conteo_de_respuestas_a_ofertas"]
        both = (~m.isna()) & (~o.isna())
        # Las ofertas no deberían superar mucho los que manifestaron interés.
        mask = both & (o > m * 2)
        n_inc = int(mask.sum())
        inconsistencies.append(
            {
                "rule": "conteo_ofertas > 2 × proveedores_manifestaron_interes",
                "description": (
                    "Casos donde el número de ofertas más que duplica los proveedores "
                    "que manifestaron interés; puede indicar que el campo de interés "
                    "está incompleto o que ambos miden cosas distintas."
                ),
                "n_violations": n_inc,
                "pct_violations": round(100.0 * n_inc / max(int(both.sum()), 1), 2),
            }
        )

    return {
        "columns_analyzed": present,
        "completeness": completeness,
        "stats": stats,
        "spearman_correlations": corr_matrix,
        "inconsistencies": inconsistencies,
    }
