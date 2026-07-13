"""Carga y validación de la configuración de LicitApta.

La configuración se externaliza en ``config/settings.yaml`` (sin secretos) y el
App Token de Socrata se lee de la variable de entorno ``SOCRATA_APP_TOKEN``
(archivo ``.env``), nunca embebido en código ni en YAML (PRD 10.1 / 23).
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml
from dotenv import load_dotenv


@dataclass(frozen=True)
class ApiConfig:
    dataset_id: str
    domain: str
    resource_url: str
    metadata_url: str
    timeout_seconds: int
    max_retries: int
    backoff_base_seconds: float
    backoff_max_seconds: float
    app_token: str | None = None


@dataclass(frozen=True)
class IngestionConfig:
    batch_size: int
    order_field: str
    max_rows: int | None
    integrity_tolerance_pct: float
    integrity_on_mismatch: str


@dataclass(frozen=True)
class IncrementalConfig:
    cursor_field: str
    inclusive: bool
    control_file: str


@dataclass(frozen=True)
class StorageConfig:
    raw_dir: str
    raw_partition_template: str
    batch_file_template: str
    parquet_compression: str


@dataclass(frozen=True)
class SchemaValidationConfig:
    expected_schema_file: str
    data_dictionary_md: str
    fail_on_missing_required: bool
    warn_on_new_columns: bool


@dataclass(frozen=True)
class Settings:
    api: ApiConfig
    ingestion: IngestionConfig
    incremental: IncrementalConfig
    storage: StorageConfig
    schema_validation: SchemaValidationConfig
    logging_config_file: str = "config/logging.yaml"
    raw: dict[str, Any] = field(default_factory=dict)


def _resolve_settings_path(explicit: str | Path | None) -> Path:
    """Determina qué archivo de settings usar, con fallbacks seguros."""
    if explicit:
        return Path(explicit)
    env_path = os.getenv("LICITAPTA_SETTINGS")
    if env_path:
        return Path(env_path)
    real = Path("config/settings.yaml")
    if real.is_file():
        return real
    # Fallback al ejemplo para que el proyecto arranque sin copiar el archivo.
    return Path("config/settings.example.yaml")


def load_settings(settings_path: str | Path | None = None) -> Settings:
    """Carga la configuración desde YAML + variables de entorno.

    Args:
        settings_path: ruta opcional al YAML de settings. Si es ``None`` se usa
            ``LICITAPTA_SETTINGS``, luego ``config/settings.yaml`` y finalmente
            ``config/settings.example.yaml``.

    Raises:
        FileNotFoundError: si no se encuentra ningún archivo de settings.
    """
    load_dotenv()  # carga .env si existe; no falla si no existe.

    path = _resolve_settings_path(settings_path)
    if not path.is_file():
        raise FileNotFoundError(f"No se encontró archivo de settings: {path}")

    with path.open("r", encoding="utf-8") as fh:
        raw: dict[str, Any] = yaml.safe_load(fh) or {}

    api_raw = raw.get("api", {})
    ing_raw = raw.get("ingestion", {})
    inc_raw = raw.get("incremental", {})
    sto_raw = raw.get("storage", {})
    sch_raw = raw.get("schema_validation", {})

    api = ApiConfig(
        dataset_id=api_raw["dataset_id"],
        domain=api_raw["domain"],
        resource_url=api_raw["resource_url"],
        metadata_url=api_raw["metadata_url"],
        timeout_seconds=int(api_raw.get("timeout_seconds", 60)),
        max_retries=int(api_raw.get("max_retries", 5)),
        backoff_base_seconds=float(api_raw.get("backoff_base_seconds", 2.0)),
        backoff_max_seconds=float(api_raw.get("backoff_max_seconds", 60.0)),
        app_token=os.getenv("SOCRATA_APP_TOKEN") or None,
    )

    max_rows_raw = ing_raw.get("max_rows", None)
    ingestion = IngestionConfig(
        batch_size=int(ing_raw.get("batch_size", 50000)),
        order_field=str(ing_raw.get("order_field", ":id")),
        max_rows=int(max_rows_raw) if max_rows_raw not in (None, "null", "") else None,
        integrity_tolerance_pct=float(ing_raw.get("integrity_tolerance_pct", 0.1)),
        integrity_on_mismatch=str(ing_raw.get("integrity_on_mismatch", "warn")).lower(),
    )

    incremental = IncrementalConfig(
        cursor_field=str(inc_raw.get("cursor_field", "fecha_de_ultima_publicaci")),
        inclusive=bool(inc_raw.get("inclusive", True)),
        control_file=str(inc_raw.get("control_file", "data/raw/_control/ultima_fecha_corte.json")),
    )

    storage = StorageConfig(
        raw_dir=str(sto_raw.get("raw_dir", "data/raw")),
        raw_partition_template=str(sto_raw.get("raw_partition_template", "fecha_descarga={fecha}")),
        batch_file_template=str(sto_raw.get("batch_file_template", "lote_{n:04d}.parquet")),
        parquet_compression=str(sto_raw.get("parquet_compression", "zstd")),
    )

    schema_validation = SchemaValidationConfig(
        expected_schema_file=str(
            sch_raw.get("expected_schema_file", "config/schema_expected.yaml")
        ),
        data_dictionary_md=str(sch_raw.get("data_dictionary_md", "docs/diccionario_datos.md")),
        fail_on_missing_required=bool(sch_raw.get("fail_on_missing_required", True)),
        warn_on_new_columns=bool(sch_raw.get("warn_on_new_columns", True)),
    )

    logging_cfg = raw.get("logging", {}).get("config_file", "config/logging.yaml")

    return Settings(
        api=api,
        ingestion=ingestion,
        incremental=incremental,
        storage=storage,
        schema_validation=schema_validation,
        logging_config_file=logging_cfg,
        raw=raw,
    )
