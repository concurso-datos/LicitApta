"""Análisis de calidad geográfica: mayúsculas, tildes, duplicados ortográficos."""

from __future__ import annotations

import re
import unicodedata
from collections import Counter, defaultdict

import pandas as pd

_GEO_COLS = {
    "departamento_entidad": "departamento",
    "ciudad_entidad": "municipio",
    "departamento_proveedor": "departamento",
    "ciudad_proveedor": "municipio",
}

# Departamentos oficiales de Colombia para validar contra lista canónica.
_CANONICAL_DEPARTAMENTOS = {
    "AMAZONAS", "ANTIOQUIA", "ARAUCA", "ATLANTICO", "BOGOTA",
    "BOLIVAR", "BOYACA", "CALDAS", "CAQUETA", "CASANARE",
    "CAUCA", "CESAR", "CHOCO", "CORDOBA", "CUNDINAMARCA",
    "GUAINIA", "GUAVIARE", "HUILA", "LA GUAJIRA", "MAGDALENA",
    "META", "NARINO", "NORTE DE SANTANDER", "PUTUMAYO", "QUINDIO",
    "RISARALDA", "SAN ANDRES", "SANTANDER", "SUCRE", "TOLIMA",
    "VALLE DEL CAUCA", "VAUPES", "VICHADA",
}


def _normalize_for_compare(s: str) -> str:
    """Normaliza para comparación: sin tildes, sin espacios extra, mayúsculas."""
    nfkd = unicodedata.normalize("NFKD", s)
    ascii_str = "".join(c for c in nfkd if not unicodedata.combining(c))
    return re.sub(r"\s+", " ", ascii_str.strip().upper())


def _detect_case_variants(values: list[str]) -> list[dict]:
    """Agrupa valores que difieren solo en mayúsculas/minúsculas/tildes."""
    groups: defaultdict[str, list[str]] = defaultdict(list)
    for v in values:
        key = _normalize_for_compare(v)
        groups[key].append(v)
    return [
        {"normalized": k, "variants": sorted(set(vs)), "count": len(set(vs))}
        for k, vs in groups.items()
        if len(set(vs)) > 1
    ]


def _detect_extra_spaces(values: list[str]) -> list[str]:
    return [v for v in values if v != v.strip() or "  " in v]


def _detect_special_chars(values: list[str]) -> list[str]:
    special = re.compile(r"[^a-zA-ZáéíóúÁÉÍÓÚñÑüÜ0-9 \-/.,()']")
    return [v for v in values if special.search(v)]


def analyze_geography(df: pd.DataFrame) -> list[dict]:
    """Calidad geográfica de las cuatro columnas de geografía."""
    results: list[dict] = []

    for col, geo_type in _GEO_COLS.items():
        if col not in df.columns:
            continue

        s = df[col].dropna()
        s = s[s.str.strip() != ""]
        values = s.tolist()
        n_valid = len(values)

        if n_valid == 0:
            results.append({"column": col, "n_valid": 0})
            continue

        counts = Counter(values)
        n_unique = len(counts)
        top20 = counts.most_common(20)

        # Variantes ortográficas (tildes, mayúsculas).
        unique_vals = list(counts.keys())
        case_variants = _detect_case_variants(unique_vals)

        # Espacios extra.
        extra_spaces = _detect_extra_spaces(unique_vals)

        # Caracteres especiales.
        special_chars = _detect_special_chars(unique_vals)

        # Validación contra lista canónica de departamentos.
        not_canonical: list[str] = []
        if geo_type == "departamento":
            for v in unique_vals:
                norm = _normalize_for_compare(v)
                if norm not in _CANONICAL_DEPARTAMENTOS:
                    not_canonical.append(v)

        # Mezcla de mayúsculas/minúsculas.
        all_upper = [v for v in unique_vals if v == v.upper() and not v.isnumeric()]
        all_lower = [v for v in unique_vals if v == v.lower() and v.strip()]
        mixed_case = [
            v for v in unique_vals
            if v not in all_upper and v not in all_lower
        ]

        results.append(
            {
                "column": col,
                "geo_type": geo_type,
                "n_total_in_df": len(df),
                "n_null_or_empty": len(df) - n_valid,
                "pct_null_or_empty": round(100.0 * (len(df) - n_valid) / len(df), 2),
                "n_valid": n_valid,
                "cardinality": n_unique,
                "top_20_values": [{"value": v, "count": c} for v, c in top20],
                "case_variants": case_variants[:20],
                "n_case_variant_groups": len(case_variants),
                "values_with_extra_spaces": extra_spaces[:20],
                "n_extra_spaces": len(extra_spaces),
                "values_with_special_chars": special_chars[:20],
                "n_special_chars": len(special_chars),
                "all_uppercase_count": len(all_upper),
                "all_lowercase_count": len(all_lower),
                "mixed_case_count": len(mixed_case),
                "not_canonical_departamentos": not_canonical[:20] if not_canonical else [],
                "n_not_canonical": len(not_canonical),
            }
        )

    return results
