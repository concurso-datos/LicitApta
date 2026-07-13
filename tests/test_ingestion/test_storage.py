"""Pruebas del almacenamiento en Parquet y del manifiesto de reanudación."""

from __future__ import annotations

import pandas as pd

from ingestion.storage import RawStorage
from utils.config import StorageConfig


def _storage(tmp_path) -> RawStorage:
    cfg = StorageConfig(
        raw_dir=str(tmp_path / "raw"),
        raw_partition_template="fecha_descarga={fecha}",
        batch_file_template="lote_{n:04d}.parquet",
        parquet_compression="zstd",
    )
    return RawStorage(cfg, dataset_id="p6dx-8zbt")


def test_write_batch_creates_partitioned_parquet(tmp_path):
    storage = _storage(tmp_path)
    rows = [{":id": "row-a", "precio_base": "1000"}, {":id": "row-b", "precio_base": "2000"}]
    path, n = storage.write_batch(rows, batch_number=1, fecha_descarga="2026-07-12")

    assert n == 2
    assert path.name == "lote_0001.parquet"
    assert "fecha_descarga=2026-07-12" in str(path)
    df = pd.read_parquet(path)
    assert list(df.columns) == [":id", "precio_base"]
    assert len(df) == 2
    # Raw fidelity: todo se guarda como texto.
    assert df["precio_base"].dtype == "string"


def test_manifest_roundtrip_enables_resume(tmp_path):
    storage = _storage(tmp_path)
    manifest = storage.load_manifest("2026-07-12")
    assert manifest.rows_written == 0
    assert manifest.next_batch_number == 1

    manifest.last_cursor = "row-xyz"
    manifest.batches_written = 3
    manifest.rows_written = 150
    storage.save_manifest(manifest)

    reloaded = storage.load_manifest("2026-07-12")
    assert reloaded.last_cursor == "row-xyz"
    assert reloaded.rows_written == 150
    assert reloaded.next_batch_number == 4
