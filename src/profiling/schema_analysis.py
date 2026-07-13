"""Análisis de esquema y calidad de columnas (nulos, cardinalidad, constantes)."""

from __future__ import annotations

import pandas as pd

# Columnas marcadas como required=true en config/schema_expected.yaml (M1).
_REQUIRED = {
    "id_del_proceso", "entidad", "nit_entidad", "departamento_entidad",
    "ciudad_entidad", "nombre_del_procedimiento", "descripci_n_del_procedimiento",
    "fase", "fecha_de_publicacion_del", "fecha_de_ultima_publicaci",
    "precio_base", "modalidad_de_contratacion", "codigo_principal_de_categoria",
    "proveedores_que_manifestaron", "respuestas_al_procedimiento",
    "conteo_de_respuestas_a_ofertas", "estado_del_procedimiento",
    "estado_de_apertura_del_proceso", "urlproceso",
}

# Sentinelas que se interpretan como nulo semántico (PRD §11.4).
_NULL_SENTINELS = {"no definido", "no aplica", "null", "none", "", "nan"}


def _is_null_or_sentinel(series: pd.Series) -> pd.Series:
    """True para cada celda que sea NaN/NA o un valor centinela de nulo."""
    is_na = series.isna()
    is_sentinel = series.str.strip().str.lower().isin(_NULL_SENTINELS).fillna(False)
    return is_na | is_sentinel


def analyze_schema(df: pd.DataFrame) -> dict:
    """Análisis completo de esquema y calidad por columna."""
    n = len(df)
    rows: list[dict] = []

    for col in df.columns:
        s = df[col]
        null_logical = _is_null_or_sentinel(s)
        n_null_true = s.isna().sum()
        n_null_semantic = null_logical.sum()
        n_empty = (s.str.strip() == "").fillna(False).sum()
        n_valid = n - n_null_semantic
        n_unique = s.dropna().nunique()

        rows.append(
            {
                "column": col,
                "dtype_raw": str(s.dtype),
                "required": col in _REQUIRED,
                "count_total": n,
                "count_null_true": int(n_null_true),
                "count_null_semantic": int(n_null_semantic),
                "count_empty_string": int(n_empty),
                "count_valid": int(n_valid),
                "pct_null_true": round(100.0 * n_null_true / n, 2),
                "pct_null_semantic": round(100.0 * n_null_semantic / n, 2),
                "pct_empty_string": round(100.0 * n_empty / n, 2),
                "pct_valid": round(100.0 * n_valid / n, 2),
                "cardinality": int(n_unique),
                "pct_unique": round(100.0 * n_unique / max(n_valid, 1), 2),
                "is_constant": n_unique <= 1,
                "is_completely_empty": n_valid == 0,
                "has_low_cardinality": 1 < n_unique <= 20,
                "has_high_cardinality": n_unique > max(n * 0.5, 1000),
            }
        )

    result = pd.DataFrame(rows)

    summary = {
        "total_rows": n,
        "total_columns": len(df.columns),
        "required_columns": len(_REQUIRED),
        "constant_columns": int(result["is_constant"].sum()),
        "completely_empty_columns": int(result["is_completely_empty"].sum()),
        "low_cardinality_columns": int(result["has_low_cardinality"].sum()),
        "high_cardinality_columns": int(result["has_high_cardinality"].sum()),
        "columns_with_any_null": int((result["count_null_semantic"] > 0).sum()),
        "columns_100pct_complete": int((result["pct_valid"] == 100).sum()),
    }

    return {"summary": summary, "per_column": result}
