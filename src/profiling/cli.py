"""CLI del módulo de profiling.

Uso:
    licitapta-profile           # profiling completo con defaults
    licitapta-profile --raw-dir data/raw --profile-dir data/profile --docs-dir docs
"""

from __future__ import annotations

import argparse
import sys

from profiling.runner import run_profile
from utils.logging_config import get_logger

logger = get_logger("profiling.cli")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="licitapta-profile",
        description="Data Profiling de la Raw Layer SECOP II — Milestone 1.5.",
    )
    parser.add_argument("--raw-dir", default="data/raw", help="Directorio de la Raw Layer.")
    parser.add_argument("--profile-dir", default="data/profile", help="Directorio de artefactos.")
    parser.add_argument("--docs-dir", default="docs", help="Directorio de documentos Markdown.")
    args = parser.parse_args(argv)

    try:
        run_profile(
            raw_dir=args.raw_dir,
            profile_dir=args.profile_dir,
            docs_dir=args.docs_dir,
        )
        return 0
    except FileNotFoundError as exc:
        logger.error("%s", exc)
        return 1


if __name__ == "__main__":
    sys.exit(main())
