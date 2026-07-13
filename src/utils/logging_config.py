"""Configuración de logging estructurado para LicitApta.

Carga la configuración declarativa desde ``config/logging.yaml`` (PRD 10, `config/`).
Si el archivo no existe, aplica una configuración básica equivalente para que el
pipeline nunca se quede sin logging (principio de observabilidad de la ingesta).
"""

from __future__ import annotations

import logging
import logging.config
from pathlib import Path

import yaml

_CONFIGURED = False


def setup_logging(config_file: str | Path = "config/logging.yaml") -> None:
    """Inicializa el logging una sola vez por proceso.

    Args:
        config_file: ruta al YAML de configuración de logging.
    """
    global _CONFIGURED
    if _CONFIGURED:
        return

    path = Path(config_file)
    if path.is_file():
        with path.open("r", encoding="utf-8") as fh:
            logging.config.dictConfig(yaml.safe_load(fh))
    else:
        logging.basicConfig(
            level=logging.INFO,
            format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
            datefmt="%Y-%m-%dT%H:%M:%S",
        )
    _CONFIGURED = True


def get_logger(name: str) -> logging.Logger:
    """Devuelve un logger bajo el namespace ``licitapta``.

    Garantiza que el logging esté configurado antes de entregar el logger.
    """
    setup_logging()
    if not name.startswith("licitapta"):
        name = f"licitapta.{name}"
    return logging.getLogger(name)
