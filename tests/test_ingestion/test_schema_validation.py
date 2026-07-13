"""Pruebas de la validación de esquema (fail-fast) y su reporte."""

from __future__ import annotations

import copy

import pytest

from ingestion.schema_validation import (
    SchemaValidationError,
    extract_columns,
    validate_schema,
)


def test_extract_columns_from_real_metadata(real_metadata):
    cols = extract_columns(real_metadata)
    # El dataset real tenía 59 columnas en el momento de la validación (Milestone 1).
    assert len(cols) == 59
    assert "id_del_proceso" in cols
    assert cols["conteo_de_respuestas_a_ofertas"]["data_type"] == "number"


def test_valid_schema_passes(real_metadata, expected_schema):
    report = validate_schema(real_metadata, expected_schema)
    assert report.ok is True
    assert report.missing_required == []


def test_missing_required_column_fails_fast(real_metadata, expected_schema):
    meta = copy.deepcopy(real_metadata)
    # Simula que la API dejó de exponer una columna requerida por el pipeline.
    meta["columns"] = [c for c in meta["columns"] if c.get("fieldName") != "id_del_proceso"]
    with pytest.raises(SchemaValidationError) as exc:
        validate_schema(meta, expected_schema, fail_on_missing_required=True)
    assert "id_del_proceso" in str(exc.value)


def test_new_column_only_warns(real_metadata, expected_schema, caplog):
    meta = copy.deepcopy(real_metadata)
    meta["columns"].append(
        {"fieldName": "columna_nueva_x", "name": "Columna Nueva X", "dataTypeName": "text"}
    )
    report = validate_schema(meta, expected_schema)
    assert report.ok is True
    assert "columna_nueva_x" in report.new_columns


def test_missing_required_can_be_downgraded(real_metadata, expected_schema):
    meta = copy.deepcopy(real_metadata)
    meta["columns"] = [c for c in meta["columns"] if c.get("fieldName") != "precio_base"]
    # Con fail_on_missing_required=False no lanza, pero reporta ok=False.
    report = validate_schema(meta, expected_schema, fail_on_missing_required=False)
    assert report.ok is False
    assert "precio_base" in report.missing_required
