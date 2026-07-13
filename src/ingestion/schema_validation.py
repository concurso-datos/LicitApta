"""Validación de esquema fail-fast contra la API SODA2 (PRD 9.3, 11.3).

Compara el esquema esperado (``config/schema_expected.yaml``) contra las columnas
reales devueltas por el endpoint de metadatos:

- Columna REQUERIDA ausente  -> se detiene el pipeline (SchemaValidationError).
- Columna nueva no esperada   -> advertencia (no bloquea), va al backlog del diccionario.
- Columna opcional ausente    -> advertencia.

Nunca se procesa silenciosamente un esquema inesperado.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

from utils.logging_config import get_logger

logger = get_logger("ingestion.schema_validation")


class SchemaValidationError(RuntimeError):
    """Se lanza cuando falta una columna requerida por el pipeline (fail-fast)."""


@dataclass
class SchemaReport:
    """Resultado de la validación de esquema."""

    ok: bool
    expected_total: int
    actual_total: int
    missing_required: list[str] = field(default_factory=list)
    missing_optional: list[str] = field(default_factory=list)
    new_columns: list[str] = field(default_factory=list)
    type_mismatches: list[dict[str, str]] = field(default_factory=list)

    def summary(self) -> str:
        return (
            f"esquema ok={self.ok} | esperadas={self.expected_total} "
            f"actuales={self.actual_total} | requeridas_faltantes={len(self.missing_required)} "
            f"opcionales_faltantes={len(self.missing_optional)} "
            f"nuevas={len(self.new_columns)} tipos_distintos={len(self.type_mismatches)}"
        )


def load_expected_schema(path: str | Path) -> dict[str, Any]:
    """Carga el baseline de esquema esperado desde YAML."""
    p = Path(path)
    if not p.is_file():
        raise FileNotFoundError(
            f"No existe el esquema esperado: {p}. Genera el diccionario primero "
            f"(licitapta-ingest generar-diccionario)."
        )
    with p.open("r", encoding="utf-8") as fh:
        return yaml.safe_load(fh) or {}


def extract_columns(metadata: dict[str, Any]) -> dict[str, dict[str, str]]:
    """Extrae {field_name: {name, dataTypeName}} desde los metadatos de la API."""
    columns: dict[str, dict[str, str]] = {}
    for col in metadata.get("columns", []):
        fname = col.get("fieldName")
        if not fname:
            continue
        columns[fname] = {
            "visible_name": col.get("name", ""),
            "data_type": col.get("dataTypeName", ""),
            "description": (col.get("description") or "").strip(),
        }
    return columns


def validate_schema(
    metadata: dict[str, Any],
    expected: dict[str, Any],
    *,
    fail_on_missing_required: bool = True,
    warn_on_new_columns: bool = True,
) -> SchemaReport:
    """Compara metadatos reales contra el esquema esperado.

    Raises:
        SchemaValidationError: si falta una columna requerida y
            ``fail_on_missing_required`` es True.
    """
    actual = extract_columns(metadata)
    actual_names = set(actual)

    expected_cols = expected.get("columns", [])
    expected_names = {c["field_name"] for c in expected_cols}
    required_names = {c["field_name"] for c in expected_cols if c.get("required")}

    missing_required = sorted(required_names - actual_names)
    missing_optional = sorted((expected_names - required_names) - actual_names)
    new_columns = sorted(actual_names - expected_names)

    type_mismatches: list[dict[str, str]] = []
    for col in expected_cols:
        fname = col["field_name"]
        exp_type = col.get("data_type")
        if fname in actual and exp_type and actual[fname]["data_type"] != exp_type:
            type_mismatches.append(
                {
                    "field_name": fname,
                    "expected": exp_type,
                    "actual": actual[fname]["data_type"],
                }
            )

    report = SchemaReport(
        ok=not missing_required,
        expected_total=len(expected_names),
        actual_total=len(actual_names),
        missing_required=missing_required,
        missing_optional=missing_optional,
        new_columns=new_columns,
        type_mismatches=type_mismatches,
    )

    # --- Reporte y decisiones ---
    if new_columns and warn_on_new_columns:
        logger.warning(
            "Columnas NUEVAS no esperadas (%d) -> revisar diccionario: %s",
            len(new_columns),
            ", ".join(new_columns),
        )
    if missing_optional:
        logger.warning(
            "Columnas OPCIONALES ausentes (%d): %s",
            len(missing_optional),
            ", ".join(missing_optional),
        )
    for tm in type_mismatches:
        logger.warning(
            "Tipo distinto en '%s': esperado=%s actual=%s",
            tm["field_name"],
            tm["expected"],
            tm["actual"],
        )

    if missing_required:
        used_note = (
            "Columnas REQUERIDAS por el pipeline que YA NO existen en la API: "
            f"{', '.join(missing_required)}. El pipeline se detiene (fail-fast, PRD 9.3)."
        )
        logger.error(used_note)
        if fail_on_missing_required:
            raise SchemaValidationError(used_note)

    logger.info("Validación de esquema: %s", report.summary())
    return report
