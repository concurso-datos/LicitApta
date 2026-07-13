"""Interfaz de línea de comandos del módulo de ingesta (Milestone 1).

Ejemplos:
    # Validar esquema y (re)generar el diccionario de datos, sin descargar datos.
    licitapta-ingest generar-diccionario

    # Solo validar el esquema contra la API (fail-fast si falta una columna requerida).
    licitapta-ingest validar-esquema

    # Descargar una muestra representativa (según max_rows en settings) a la Raw Layer.
    licitapta-ingest descargar --modo backfill

    # Carga incremental (registros nuevos desde el último corte).
    licitapta-ingest descargar --modo incremental
"""

from __future__ import annotations

import argparse
import sys

from ingestion.api_client import SocrataClient
from ingestion.data_dictionary import generate_data_dictionary
from ingestion.download import run_ingestion
from ingestion.schema_validation import (
    SchemaValidationError,
    load_expected_schema,
    validate_schema,
)
from utils.config import load_settings
from utils.logging_config import get_logger

logger = get_logger("ingestion.cli")


def _cmd_validar_esquema(args: argparse.Namespace) -> int:
    settings = load_settings(args.settings)
    expected = load_expected_schema(settings.schema_validation.expected_schema_file)
    with SocrataClient(settings.api) as client:
        metadata = client.fetch_metadata()
    try:
        report = validate_schema(
            metadata,
            expected,
            fail_on_missing_required=settings.schema_validation.fail_on_missing_required,
            warn_on_new_columns=settings.schema_validation.warn_on_new_columns,
        )
    except SchemaValidationError as exc:
        logger.error("Validación de esquema FALLIDA: %s", exc)
        return 2
    logger.info("Validación de esquema OK: %s", report.summary())
    return 0


def _cmd_generar_diccionario(args: argparse.Namespace) -> int:
    settings = load_settings(args.settings)
    expected = load_expected_schema(settings.schema_validation.expected_schema_file)
    with SocrataClient(settings.api) as client:
        metadata = client.fetch_metadata()
        report = validate_schema(
            metadata,
            expected,
            fail_on_missing_required=settings.schema_validation.fail_on_missing_required,
            warn_on_new_columns=settings.schema_validation.warn_on_new_columns,
        )
        total = client.count_total()
    path = generate_data_dictionary(
        metadata,
        expected,
        settings.schema_validation.data_dictionary_md,
        total_rows=total,
        report=report,
    )
    logger.info("Diccionario de datos generado en %s", path)
    return 0


def _cmd_descargar(args: argparse.Namespace) -> int:
    summary = run_ingestion(mode=args.modo, settings_path=args.settings)
    logger.info(
        "Ingesta finalizada: modo=%s filas=%d lotes=%d completa=%s integridad_ok=%s",
        summary.mode,
        summary.rows_written,
        summary.batches_written,
        summary.completed,
        summary.integrity_ok,
    )
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="licitapta-ingest",
        description="Ingesta de SECOP II (SODA2) — Milestone 1 de LicitApta.",
    )
    parser.add_argument(
        "--settings", default=None, help="Ruta a un archivo de settings YAML alternativo."
    )
    sub = parser.add_subparsers(dest="comando", required=True)

    sub.add_parser("validar-esquema", help="Valida el esquema contra la API (fail-fast).")
    sub.add_parser("generar-diccionario", help="Genera docs/diccionario_datos.md.")

    p_desc = sub.add_parser("descargar", help="Descarga por lotes hacia la Raw Layer.")
    p_desc.add_argument(
        "--modo",
        choices=["backfill", "incremental"],
        default="backfill",
        help="backfill (histórico) o incremental (desde el último corte).",
    )

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    dispatch = {
        "validar-esquema": _cmd_validar_esquema,
        "generar-diccionario": _cmd_generar_diccionario,
        "descargar": _cmd_descargar,
    }
    try:
        return dispatch[args.comando](args)
    except KeyboardInterrupt:
        logger.warning("Interrumpido por el usuario. El progreso ya escrito es reanudable.")
        return 130


if __name__ == "__main__":
    sys.exit(main())
