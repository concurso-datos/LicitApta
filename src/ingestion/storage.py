"""Almacenamiento de la Raw Layer en Parquet (PRD 11.2, 11.8).

Cada lote descargado se escribe inmediatamente a disco en:
    data/raw/fecha_descarga=YYYY-MM-DD/lote_NNNN.parquet

Se mantiene un manifiesto por partición (``_manifest.json``) con el último cursor
procesado, para poder reanudar una descarga interrumpida sin duplicar registros
(criterio de aceptación HU-A1). La Raw Layer preserva los datos tal como llegan
(todas las columnas como texto); el tipado ocurre en la capa de transformación
(Milestone 2), no aquí.
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

import pandas as pd

from utils.config import StorageConfig
from utils.logging_config import get_logger

logger = get_logger("ingestion.storage")

_MANIFEST_NAME = "_manifest.json"


@dataclass
class DownloadManifest:
    """Estado persistente de una descarga (permite reanudar)."""

    dataset_id: str
    fecha_descarga: str
    last_cursor: str | None = None
    batches_written: int = 0
    rows_written: int = 0
    completed: bool = False
    api_total_rows: int | None = None
    files: list[str] = field(default_factory=list)

    @property
    def next_batch_number(self) -> int:
        return self.batches_written + 1


class RawStorage:
    """Gestiona la escritura de lotes y el manifiesto de la Raw Layer."""

    def __init__(self, config: StorageConfig, dataset_id: str) -> None:
        self._cfg = config
        self._dataset_id = dataset_id

    def partition_dir(self, fecha_descarga: str) -> Path:
        partition = self._cfg.raw_partition_template.format(fecha=fecha_descarga)
        return Path(self._cfg.raw_dir) / partition

    def _manifest_path(self, fecha_descarga: str) -> Path:
        return self.partition_dir(fecha_descarga) / _MANIFEST_NAME

    def load_manifest(self, fecha_descarga: str) -> DownloadManifest:
        """Carga el manifiesto de la partición, o crea uno nuevo si no existe."""
        path = self._manifest_path(fecha_descarga)
        if path.is_file():
            data = json.loads(path.read_text(encoding="utf-8"))
            logger.info(
                "Manifiesto existente: %d lotes, %d filas, último cursor=%s",
                data.get("batches_written", 0),
                data.get("rows_written", 0),
                data.get("last_cursor"),
            )
            return DownloadManifest(**data)
        return DownloadManifest(dataset_id=self._dataset_id, fecha_descarga=fecha_descarga)

    def save_manifest(self, manifest: DownloadManifest) -> None:
        path = self._manifest_path(manifest.fecha_descarga)
        path.parent.mkdir(parents=True, exist_ok=True)
        payload = json.dumps(asdict(manifest), ensure_ascii=False, indent=2)
        path.write_text(payload, encoding="utf-8")

    def write_batch(
        self, rows: list[dict[str, Any]], batch_number: int, fecha_descarga: str
    ) -> tuple[Path, int]:
        """Escribe un lote a Parquet preservando fidelidad (todo como texto).

        Returns:
            (ruta_del_archivo, número_de_filas_escritas)
        """
        if not rows:
            raise ValueError("write_batch recibió un lote vacío.")

        # Raw fidelity: normalizamos todo a string para evitar inferencias de tipo
        # inconsistentes entre lotes (el tipado real ocurre en transform, M2).
        df = pd.DataFrame(rows).astype("string")

        partition = self.partition_dir(fecha_descarga)
        partition.mkdir(parents=True, exist_ok=True)
        filename = self._cfg.batch_file_template.format(n=batch_number)
        file_path = partition / filename
        df.to_parquet(
            file_path,
            engine="pyarrow",
            compression=self._cfg.parquet_compression,
            index=False,
        )
        logger.info("Lote %04d escrito: %s (%d filas)", batch_number, file_path, len(df))
        return file_path, len(df)
