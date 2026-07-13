"""Fixtures compartidas para las pruebas de LicitApta."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

FIXTURES = Path(__file__).parent / "fixtures"


@pytest.fixture
def real_metadata() -> dict:
    """Metadatos reales del dataset p6dx-8zbt capturados de la API (Milestone 1)."""
    with (FIXTURES / "p6dx-8zbt.metadata.json").open("r", encoding="utf-8") as fh:
        return json.load(fh)


@pytest.fixture
def expected_schema() -> dict:
    """Baseline de esquema esperado del proyecto."""
    import yaml

    with (Path("config/schema_expected.yaml")).open("r", encoding="utf-8") as fh:
        return yaml.safe_load(fh)
