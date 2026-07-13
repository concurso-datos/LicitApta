"""Orquestador de la ingesta de SECOP II (Milestone 1).

Flujo (PRD 11.1–11.3):
    1. Descargar metadatos de la API.
    2. Validar el esquema contra el baseline esperado (fail-fast).
    3. (Re)generar el diccionario de datos.
    4. Obtener count(*) de referencia para el control de integridad.
    5. Descargar por lotes con paginación por cursor :id, escribiendo Parquet.
    6. Reportar completitud de campos críticos e integridad de conteo.

Soporta dos modos:
    - ``backfill``: carga histórica completa (o muestra si ``max_rows`` está fijado).
    - ``incremental``: solo registros con ``fecha_de_ultima_publicaci`` >= último corte.
"""

from __future__ import annotations

import datetime as dt
import json
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

from ingestion.api_client import SocrataClient
from ingestion.data_dictionary import generate_data_dictionary
from ingestion.schema_validation import load_expected_schema, validate_schema
from ingestion.storage import RawStorage
from utils.config import Settings, load_settings
from utils.logging_config import get_logger

logger = get_logger("ingestion.download")

_NULL_SENTINELS = {"", "no definido", "no aplica", "null", "none"}


@dataclass
class IngestionSummary:
    """Resumen del resultado de una ejecución de ingesta."""

    mode: str
    fecha_descarga: str
    api_total_rows: int
    rows_written: int
    batches_written: int
    completed: bool
    integrity_ok: bool
    integrity_diff_pct: float
    completeness: dict[str, float] = field(default_factory=dict)
    max_cursor_field_value: str | None = None

    def as_dict(self) -> dict[str, Any]:
        return asdict(self)


class _CompletenessTracker:
    """Acumula completitud de campos críticos a lo largo de los lotes (R-02)."""

    def __init__(self, fields: list[str]) -> None:
        self._fields = fields
        self._total = 0
        self._non_null = {f: 0 for f in fields}

    def update(self, rows: list[dict[str, Any]]) -> None:
        self._total += len(rows)
        for row in rows:
            for f in self._fields:
                val = row.get(f)
                if val is not None and str(val).strip().lower() not in _NULL_SENTINELS:
                    self._non_null[f] += 1

    @property
    def total(self) -> int:
        return self._total

    def report(self) -> dict[str, float]:
        # Sin filas procesadas en esta corrida -> no se recalcula (evita 0% engañoso).
        if self._total == 0:
            return {}
        return {f: round(100.0 * self._non_null[f] / self._total, 2) for f in self._fields}


def _read_last_corte(control_file: str) -> str | None:
    path = Path(control_file)
    if path.is_file():
        try:
            return json.loads(path.read_text(encoding="utf-8")).get("ultima_fecha_corte")
        except (json.JSONDecodeError, OSError):
            logger.warning("No se pudo leer el archivo de control incremental: %s", control_file)
    return None


def _write_last_corte(control_file: str, value: str | None) -> None:
    if not value:
        return
    path = Path(control_file)
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "ultima_fecha_corte": value,
        "actualizado": dt.datetime.now(dt.timezone.utc).isoformat(),
    }
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    logger.info("Corte incremental actualizado a %s en %s", value, control_file)


def _build_incremental_where(settings: Settings) -> str | None:
    """Construye el filtro SoQL para carga incremental (usa '>=', corrige R-06)."""
    inc = settings.incremental
    last = _read_last_corte(inc.control_file)
    if not last:
        logger.info("Sin corte previo: la carga incremental se comporta como backfill.")
        return None
    op = ">=" if inc.inclusive else ">"
    where = f"{inc.cursor_field} {op} '{last}'"
    logger.info("Filtro incremental: %s", where)
    return where


def run_ingestion(
    mode: str = "backfill",
    settings: Settings | None = None,
    settings_path: str | None = None,
) -> IngestionSummary:
    """Ejecuta la ingesta completa del Milestone 1.

    Args:
        mode: ``"backfill"`` o ``"incremental"``.
        settings: settings ya cargados (para tests); si es ``None`` se cargan.
        settings_path: ruta alternativa de settings.

    Returns:
        IngestionSummary con métricas de la ejecución.
    """
    if mode not in ("backfill", "incremental"):
        raise ValueError(f"Modo desconocido: {mode!r} (usa 'backfill' o 'incremental').")

    settings = settings or load_settings(settings_path)
    fecha_descarga = dt.date.today().isoformat()

    expected = load_expected_schema(settings.schema_validation.expected_schema_file)
    storage = RawStorage(settings.storage, settings.api.dataset_id)
    completeness = _CompletenessTracker(expected.get("critical_completeness_fields", []))

    where = _build_incremental_where(settings) if mode == "incremental" else None

    with SocrataClient(settings.api) as client:
        # 1-3. Metadatos, validación de esquema (fail-fast) y diccionario.
        metadata = client.fetch_metadata()
        report = validate_schema(
            metadata,
            expected,
            fail_on_missing_required=settings.schema_validation.fail_on_missing_required,
            warn_on_new_columns=settings.schema_validation.warn_on_new_columns,
        )
        api_total = client.count_total(where=where)
        logger.info("Conteo de referencia de la API (count(*)): %d", api_total)
        generate_data_dictionary(
            metadata,
            expected,
            settings.schema_validation.data_dictionary_md,
            total_rows=api_total,
            report=report,
        )

        # 4. Preparar/reanudar descarga.
        manifest = storage.load_manifest(fecha_descarga)
        manifest.api_total_rows = api_total
        cursor = manifest.last_cursor
        max_rows = settings.ingestion.max_rows
        batch_size = settings.ingestion.batch_size
        order_field = settings.ingestion.order_field
        max_cursor_value: str | None = None
        cursor_field = settings.incremental.cursor_field

        if max_rows is not None:
            logger.info(
                "MODO MUESTRA: límite de %d filas (R-01). null => backfill completo.",
                max_rows,
            )

        # 5. Bucle de descarga por lotes.
        while True:
            if max_rows is not None and manifest.rows_written >= max_rows:
                logger.info("Alcanzado el límite de muestra (%d filas).", max_rows)
                break

            remaining = None
            if max_rows is not None:
                remaining = max_rows - manifest.rows_written
            page_limit = batch_size if remaining is None else min(batch_size, remaining)

            rows = client.fetch_page(
                limit=page_limit, order_field=order_field, after_cursor=cursor, where=where
            )
            if not rows:
                manifest.completed = True
                logger.info("No hay más filas: descarga completa.")
                break

            batch_number = manifest.next_batch_number
            file_path, n = storage.write_batch(rows, batch_number, fecha_descarga)

            completeness.update(rows)
            for row in rows:
                cv = row.get(cursor_field)
                if cv and (max_cursor_value is None or str(cv) > max_cursor_value):
                    max_cursor_value = str(cv)

            cursor = rows[-1].get(order_field if order_field != ":id" else ":id")
            manifest.last_cursor = cursor
            manifest.batches_written = batch_number
            manifest.rows_written += n
            manifest.files.append(str(file_path))
            storage.save_manifest(manifest)

            if len(rows) < page_limit:
                manifest.completed = True
                storage.save_manifest(manifest)
                logger.info("Última página parcial recibida: descarga completa.")
                break

    # 6. Control de integridad (PRD 11.2, 18 HU-A1; acción configurable, IC-09).
    integrity_diff_pct = 0.0
    integrity_ok = True
    if max_rows is None and api_total > 0:
        diff = abs(manifest.rows_written - api_total)
        integrity_diff_pct = round(100.0 * diff / api_total, 4)
        integrity_ok = integrity_diff_pct <= settings.ingestion.integrity_tolerance_pct
        tol = settings.ingestion.integrity_tolerance_pct
        msg = (
            f"Integridad: descargadas={manifest.rows_written} vs API={api_total} "
            f"(diff={integrity_diff_pct}% , tolerancia={tol}%)"
        )
        if integrity_ok:
            logger.info(msg + " -> OK")
        elif settings.ingestion.integrity_on_mismatch == "fail":
            logger.error(msg + " -> supera tolerancia (fail)")
            raise RuntimeError(msg)
        else:
            logger.warning(msg + " -> supera tolerancia (warn)")
    else:
        logger.info("Modo muestra: se omite el control de integridad de conteo total.")

    # Actualizar corte incremental con la fecha máxima observada.
    if mode == "incremental" or max_rows is None:
        _write_last_corte(settings.incremental.control_file, max_cursor_value)

    comp = completeness.report()
    if not comp:
        logger.info("Sin filas nuevas en esta corrida; completitud no recalculada.")
    for fname, pct in comp.items():
        level = logger.info if pct >= 30 else logger.warning
        level("Completitud '%s': %.2f%%", fname, pct)

    summary = IngestionSummary(
        mode=mode,
        fecha_descarga=fecha_descarga,
        api_total_rows=api_total,
        rows_written=manifest.rows_written,
        batches_written=manifest.batches_written,
        completed=manifest.completed,
        integrity_ok=integrity_ok,
        integrity_diff_pct=integrity_diff_pct,
        completeness=comp,
        max_cursor_field_value=max_cursor_value,
    )

    # Persistir el reporte de la corrida junto a la partición.
    report_path = storage.partition_dir(fecha_descarga) / "_ingestion_summary.json"
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(
        json.dumps(summary.as_dict(), ensure_ascii=False, indent=2), encoding="utf-8"
    )
    logger.info("Resumen de ingesta: %s", summary.as_dict())
    return summary
