"""Carga de la Raw Layer para profiling (solo lectura).

Consolida todos los archivos Parquet de data/raw/ en un único DataFrame.
Preserva los tipos StringDtype originales (sin conversión, ya que la
transformación de tipos corresponde al Milestone 2).
"""

from __future__ import annotations

import glob
from pathlib import Path

import pandas as pd

from utils.logging_config import get_logger

logger = get_logger("profiling.loader")

# Columnas del sistema Socrata que no son datos del dataset.
_SYSTEM_COLS = {":id"}


def load_raw_layer(raw_dir: str = "data/raw") -> pd.DataFrame:
    """Carga y concatena todos los Parquet de la Raw Layer.

    Args:
        raw_dir: raíz de la Raw Layer (``data/raw``).

    Returns:
        DataFrame con todos los registros. Columnas de sistema (`:id`) se
        conservan como referencia pero se documentan como metadatos.

    Raises:
        FileNotFoundError: si no existe ningún archivo Parquet.
    """
    pattern = str(Path(raw_dir) / "**" / "lote_*.parquet")
    files = sorted(glob.glob(pattern, recursive=True))
    if not files:
        raise FileNotFoundError(
            f"No se encontraron archivos Parquet en {raw_dir}. "
            "Ejecuta primero: licitapta-ingest descargar --modo backfill"
        )
    logger.info("Cargando %d archivos Parquet desde %s ...", len(files), raw_dir)
    df = pd.concat([pd.read_parquet(f) for f in files], ignore_index=True)
    logger.info("Raw Layer cargada: %d filas × %d columnas", len(df), df.shape[1])
    return df


def split_column_types(df: pd.DataFrame) -> dict[str, list[str]]:
    """Clasifica columnas en grupos funcionales para el profiling.

    Los grupos no son mutuamente excluyentes en la clasificación funcional
    (ej. una columna de fecha también es string en raw), pero aquí se definen
    según su uso previsto en el Índice de Oportunidad (PRD §12).
    """
    all_cols = list(df.columns)

    date_cols = [
        c for c in all_cols
        if "fecha" in c.lower() or "date" in c.lower()
    ]
    numeric_candidates = [
        "precio_base", "duracion", "proveedores_invitados",
        "proveedores_que_manifestaron", "respuestas_al_procedimiento",
        "conteo_de_respuestas_a_ofertas", "proveedores_unicos_con",
        "visualizaciones_del", "numero_de_lotes", "id_estado_del_procedimiento",
        "codigo_entidad", "valor_total_adjudicacion", "proveedores_con_invitacion",
        "respuestas_externas",
    ]
    numeric_cols = [c for c in numeric_candidates if c in all_cols]
    competition_cols = [
        c for c in [
            "conteo_de_respuestas_a_ofertas", "respuestas_al_procedimiento",
            "proveedores_que_manifestaron", "proveedores_unicos_con",
        ] if c in all_cols
    ]
    geo_cols = [
        c for c in [
            "departamento_entidad", "ciudad_entidad",
            "departamento_proveedor", "ciudad_proveedor",
        ] if c in all_cols
    ]
    budget_cols = [c for c in ["precio_base", "valor_total_adjudicacion"] if c in all_cols]
    text_free = [
        c for c in ["nombre_del_procedimiento", "descripci_n_del_procedimiento"]
        if c in all_cols
    ]
    system_cols = [c for c in all_cols if c in _SYSTEM_COLS]
    categorical_cols = [
        c for c in all_cols
        if c not in set(date_cols + numeric_cols + text_free + system_cols)
    ]

    return {
        "date": date_cols,
        "numeric": numeric_cols,
        "competition": competition_cols,
        "geographic": geo_cols,
        "budget": budget_cols,
        "text_free": text_free,
        "categorical": categorical_cols,
        "system": system_cols,
        "all": all_cols,
    }
