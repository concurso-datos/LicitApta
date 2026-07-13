"""Análisis de duplicados en la Raw Layer."""

from __future__ import annotations

import pandas as pd


def analyze_duplicates(df: pd.DataFrame) -> dict:
    """Analiza duplicados exactos, por :id y por id_del_proceso."""
    n = len(df)

    # 1. Duplicados exactos (todas las columnas).
    exact_dups = int(df.duplicated().sum())

    # 2. Duplicados por :id de Socrata (debería ser 0 si la ingesta fue correcta).
    system_id_col = ":id"
    id_col = "id_del_proceso"

    # --- por :id (clave de sistema) ---
    if system_id_col in df.columns:
        socrata_id_dups = int(df[system_id_col].duplicated().sum())
        socrata_id_null = int(df[system_id_col].isna().sum())
    else:
        socrata_id_dups = -1
        socrata_id_null = -1

    # --- por id_del_proceso (clave de negocio) ---
    if id_col not in df.columns:
        return {
            "exact_duplicates": exact_dups,
            "socrata_id_duplicates": socrata_id_dups,
            "process_id_duplicates": -1,
            "error": f"Columna '{id_col}' no encontrada.",
        }

    proc_counts = df[id_col].value_counts()
    n_unique_processes = len(proc_counts)
    n_duplicated_processes = int((proc_counts > 1).sum())

    # Distribución de versiones (cuántos registros por proceso).
    version_dist = proc_counts.value_counts().sort_index()
    version_dist_dict = {int(k): int(v) for k, v in version_dist.items()}

    # Top procesos con más snapshots.
    top_multi = proc_counts[proc_counts > 1].head(20).reset_index()
    top_multi.columns = [id_col, "n_snapshots"]

    # Porcentaje de filas que son "snapshots adicionales" (no la última versión).
    extra_rows = n - n_unique_processes
    pct_redundant = round(100.0 * extra_rows / n, 2) if n > 0 else 0.0

    return {
        "total_rows": n,
        "exact_duplicates": exact_dups,
        "socrata_id_duplicates": socrata_id_dups,
        "socrata_id_nulls": socrata_id_null,
        "unique_processes": n_unique_processes,
        "process_id_duplicates_count": n_duplicated_processes,
        "extra_snapshot_rows": extra_rows,
        "pct_redundant_rows": pct_redundant,
        "version_distribution": version_dist_dict,
        "top_multi_snapshot_processes": top_multi,
        "note": (
            "Los duplicados por id_del_proceso son snapshots normales (adendas/fases). "
            "La deduplicación (conservar la versión más reciente) se implementa en M2 "
            "(PRD §11.4)."
        ),
    }
