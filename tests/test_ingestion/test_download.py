"""Pruebas de integración del orquestador de ingesta (bucle de lotes, reanudación)."""

from __future__ import annotations

import dataclasses
import json

import pandas as pd

from ingestion import download as dl
from utils.config import load_settings


def _make_rows(n: int) -> list[dict]:
    return [
        {
            ":id": f"row-{i:03d}",
            "id_del_proceso": f"CO1.REQ.{i}",
            "precio_base": str(1000 + i),
            "fecha_de_ultima_publicaci": f"2024-01-{(i % 28) + 1:02d}T00:00:00.000",
        }
        for i in range(1, n + 1)
    ]


class _FakeClient:
    """Cliente falso que pagina sobre un dataset en memoria por cursor :id."""

    def __init__(self, metadata: dict, rows: list[dict]):
        self._metadata = metadata
        self._rows = rows

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def fetch_metadata(self):
        return self._metadata

    def count_total(self, where=None):
        return len(self._rows)

    def fetch_page(self, limit, order_field=":id", after_cursor=None, where=None):
        start = 0
        if after_cursor is not None:
            ids = [r[":id"] for r in self._rows]
            start = ids.index(after_cursor) + 1 if after_cursor in ids else len(ids)
        return self._rows[start : start + limit]


def _settings_for(tmp_path):
    s = load_settings("config/settings.example.yaml")
    s = dataclasses.replace(
        s,
        ingestion=dataclasses.replace(s.ingestion, batch_size=2, max_rows=None),
        storage=dataclasses.replace(s.storage, raw_dir=str(tmp_path / "raw")),
        incremental=dataclasses.replace(
            s.incremental, control_file=str(tmp_path / "raw/_control/corte.json")
        ),
        # Aislar la escritura del diccionario para no tocar el docs/ real del proyecto.
        schema_validation=dataclasses.replace(
            s.schema_validation, data_dictionary_md=str(tmp_path / "diccionario_datos.md")
        ),
    )
    return s


def test_full_ingestion_writes_all_batches(tmp_path, real_metadata, monkeypatch):
    rows = _make_rows(5)
    monkeypatch.setattr(dl, "SocrataClient", lambda cfg: _FakeClient(real_metadata, rows))
    settings = _settings_for(tmp_path)

    summary = dl.run_ingestion(mode="backfill", settings=settings)

    assert summary.rows_written == 5
    assert summary.completed is True
    assert summary.integrity_ok is True
    # 5 filas / batch_size 2 => 3 lotes (2 + 2 + 1).
    assert summary.batches_written == 3
    # Completitud de un campo crítico presente al 100%.
    assert summary.completeness["id_del_proceso"] == 100.0


def test_ingestion_resumes_from_manifest(tmp_path, real_metadata, monkeypatch):
    rows = _make_rows(6)
    monkeypatch.setattr(dl, "SocrataClient", lambda cfg: _FakeClient(real_metadata, rows))
    settings = _settings_for(tmp_path)

    # Primera corrida limitada a 2 filas (simula interrupción).
    partial = dataclasses.replace(
        settings, ingestion=dataclasses.replace(settings.ingestion, max_rows=2)
    )
    s1 = dl.run_ingestion(mode="backfill", settings=partial)
    assert s1.rows_written == 2

    # Segunda corrida completa: debe reanudar y no duplicar.
    s2 = dl.run_ingestion(mode="backfill", settings=settings)
    assert s2.rows_written == 6
    assert s2.completed is True

    # No hay ids duplicados en el conjunto de Parquet resultante.
    files = list((tmp_path / "raw").rglob("lote_*.parquet"))
    all_ids = pd.concat([pd.read_parquet(f)[":id"] for f in files])
    assert all_ids.is_unique


def test_incremental_writes_control_file(tmp_path, real_metadata, monkeypatch):
    rows = _make_rows(3)
    monkeypatch.setattr(dl, "SocrataClient", lambda cfg: _FakeClient(real_metadata, rows))
    settings = _settings_for(tmp_path)

    dl.run_ingestion(mode="incremental", settings=settings)
    control = json.loads((tmp_path / "raw/_control/corte.json").read_text(encoding="utf-8"))
    assert "ultima_fecha_corte" in control
