"""Análisis de variables categóricas: frecuencias, valores raros y posibles errores."""

from __future__ import annotations

import re
from collections import Counter

import pandas as pd

_SKIP_COLS = {
    ":id", "nombre_del_procedimiento", "descripci_n_del_procedimiento",
    "urlproceso", "id_del_proceso", "referencia_del_proceso", "nit_entidad",
}

_RARE_THRESHOLD = 0.005  # < 0.5 % del total → valor raro


def _detect_ortho_issues(values: list[str]) -> list[str]:
    """Heurística simple para detectar variaciones ortográficas en categorías."""
    seen: dict[str, str] = {}
    suspects: list[str] = []
    for v in values:
        normalized = re.sub(r"\s+", " ", v.strip().lower())
        normalized = re.sub(r"[áàä]", "a", normalized)
        normalized = re.sub(r"[éèë]", "e", normalized)
        normalized = re.sub(r"[íìï]", "i", normalized)
        normalized = re.sub(r"[óòö]", "o", normalized)
        normalized = re.sub(r"[úùü]", "u", normalized)
        normalized = re.sub(r"[^a-z0-9 ]", "", normalized)
        if normalized in seen and seen[normalized] != v:
            suspects.append(f"'{seen[normalized]}' ↔ '{v}'")
        else:
            seen[normalized] = v
    return suspects[:20]  # máximo 20 pares


def analyze_categoricals(df: pd.DataFrame, top_n: int = 20) -> list[dict]:
    """Analiza variables categóricas (excluye texto libre y IDs de alta cardinalidad)."""
    n = len(df)
    results: list[dict] = []

    categorical_cols = [
        c for c in df.columns
        if c not in _SKIP_COLS and "fecha" not in c.lower()
    ]

    for col in categorical_cols:
        s = df[col].fillna("<NULL>")
        counts = Counter(s.tolist())
        total = sum(counts.values())
        n_unique = len(counts)

        # Omitir columnas con cardinalidad > 50% de filas (IDs, texto libre).
        if n_unique > max(n * 0.5, 500):
            continue

        top = counts.most_common(top_n)
        rare = [(v, c) for v, c in counts.items() if c / total < _RARE_THRESHOLD and v != "<NULL>"]
        rare_sorted = sorted(rare, key=lambda x: x[1])[:20]

        unique_vals = [v for v in counts if v != "<NULL>"]
        ortho = _detect_ortho_issues(unique_vals)

        results.append(
            {
                "column": col,
                "cardinality": n_unique,
                "top_values": [{"value": v, "count": c, "pct": round(100.0 * c / total, 2)} for v, c in top],
                "rare_values_count": len(rare),
                "rare_values_sample": [{"value": v, "count": c} for v, c in rare_sorted],
                "ortho_suspects": ortho,
            }
        )

    return results
