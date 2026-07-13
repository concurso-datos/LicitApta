"""Análisis de presupuesto: precio_base y valor_total_adjudicacion."""

from __future__ import annotations

import numpy as np
import pandas as pd

_BUDGET_COLS = ["precio_base", "valor_total_adjudicacion"]


def _to_float(series: pd.Series) -> pd.Series:
    cleaned = series.astype(str).str.replace(r"[,$\s]", "", regex=True)
    return pd.to_numeric(cleaned, errors="coerce")


def analyze_budget(df: pd.DataFrame) -> dict:
    """Distribución, percentiles, outliers y relación entre precio base y adjudicado."""
    results: dict = {}

    for col in _BUDGET_COLS:
        if col not in df.columns:
            continue
        s = _to_float(df[col])
        n_total = len(s)
        n_null = int(s.isna().sum())
        n_valid = n_total - n_null
        valid = s.dropna()

        if n_valid == 0:
            results[col] = {"n_valid": 0}
            continue

        n_zero = int((valid == 0).sum())
        n_negative = int((valid < 0).sum())

        percentiles = {
            f"p{int(p*100)}": round(float(valid.quantile(p)), 2)
            for p in [0.01, 0.05, 0.10, 0.25, 0.50, 0.75, 0.90, 0.95, 0.99]
        }

        # Histograma logarítmico (ignora ceros y negativos).
        pos = valid[valid > 0]
        hist_data: list[dict] = []
        if len(pos) > 0:
            log_min = np.floor(np.log10(pos.min()))
            log_max = np.ceil(np.log10(pos.max()))
            bins = np.logspace(log_min, log_max, 12)
            counts, edges = np.histogram(pos, bins=bins)
            hist_data = [
                {
                    "range": f"{edges[i]:.0f}–{edges[i+1]:.0f}",
                    "count": int(c),
                    "pct": round(100.0 * c / n_valid, 2),
                }
                for i, c in enumerate(counts) if c > 0
            ]

        q1 = valid.quantile(0.25)
        q3 = valid.quantile(0.75)
        iqr = q3 - q1
        upper_fence = q3 + 3 * iqr  # 3×IQR para presupuestos (distribución muy sesgada)
        n_extreme = int((valid > upper_fence).sum())

        results[col] = {
            "n_total": n_total,
            "n_null": n_null,
            "n_valid": n_valid,
            "pct_null": round(100.0 * n_null / n_total, 2),
            "n_zero": n_zero,
            "n_negative": n_negative,
            "min": round(float(valid.min()), 2),
            "max": round(float(valid.max()), 2),
            "mean": round(float(valid.mean()), 2),
            "median": round(float(valid.median()), 2),
            "std": round(float(valid.std()), 2),
            "percentiles": percentiles,
            "histogram_log": hist_data,
            "n_extreme_outliers_3iqr": n_extreme,
            "pct_extreme_outliers": round(100.0 * n_extreme / n_valid, 2),
        }

    # Relación entre precio_base y valor_total_adjudicacion.
    relation: dict = {}
    if "precio_base" in df.columns and "valor_total_adjudicacion" in df.columns:
        pb = _to_float(df["precio_base"])
        va = _to_float(df["valor_total_adjudicacion"])
        both = (~pb.isna()) & (~va.isna()) & (pb > 0) & (va > 0)
        n_both = int(both.sum())
        if n_both > 0:
            ratio = (va[both] / pb[both])
            n_over = int((ratio > 1.1).sum())    # adjudicado > 110% del base
            n_under = int((ratio < 0.1).sum())   # adjudicado < 10% del base (sospechoso)
            relation = {
                "n_both_present": n_both,
                "ratio_adj_over_base_mean": round(float(ratio.mean()), 4),
                "ratio_adj_over_base_median": round(float(ratio.median()), 4),
                "n_adjudicado_supera_base_10pct": n_over,
                "pct_adjudicado_supera_base_10pct": round(100.0 * n_over / n_both, 2),
                "n_adjudicado_muy_bajo_vs_base": n_under,
                "pct_adjudicado_muy_bajo_vs_base": round(100.0 * n_under / n_both, 2),
            }

    results["_relation"] = relation
    return results
