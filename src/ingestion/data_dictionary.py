"""Generación del diccionario de datos validado (PRD 20, Milestone 1).

Produce ``docs/diccionario_datos.md`` a partir de los metadatos reales de la API
y del baseline de esquema esperado. El diccionario es el entregable central del
Milestone 1 y la fuente de verdad de qué columnas existen y cuáles usa el pipeline
(regla de oro, PRD 7.2).
"""

from __future__ import annotations

import datetime as dt
from pathlib import Path
from typing import Any

from ingestion.schema_validation import SchemaReport, extract_columns
from utils.logging_config import get_logger

logger = get_logger("ingestion.data_dictionary")


def _fmt_ts(epoch: Any) -> str:
    try:
        return dt.datetime.fromtimestamp(int(epoch), tz=dt.timezone.utc).strftime(
            "%Y-%m-%d %H:%M UTC"
        )
    except (TypeError, ValueError):
        return "desconocido"


def generate_data_dictionary(
    metadata: dict[str, Any],
    expected: dict[str, Any],
    output_path: str | Path,
    *,
    total_rows: int | None = None,
    report: SchemaReport | None = None,
) -> Path:
    """Escribe el diccionario de datos en Markdown y devuelve la ruta.

    Args:
        metadata: metadatos crudos de la API (con ``columns``).
        expected: baseline de esquema esperado (``config/schema_expected.yaml``).
        output_path: ruta destino del ``.md``.
        total_rows: conteo total reportado por la API (count(*)), si se conoce.
        report: reporte de validación de esquema, si se ejecutó.
    """
    actual = extract_columns(metadata)
    expected_by_name = {c["field_name"]: c for c in expected.get("columns", [])}
    required_names = {c["field_name"] for c in expected.get("columns", []) if c.get("required")}

    generated_at = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    lines: list[str] = []
    lines.append("# Diccionario de Datos — SECOP II (p6dx-8zbt)")
    lines.append("")
    lines.append(
        "> Generado automáticamente por el módulo de ingesta de LicitApta "
        "(Milestone 1). **No editar a mano**: regenerar con "
        "`licitapta-ingest generar-diccionario`."
    )
    lines.append("")
    lines.append(f"- **Dataset:** {metadata.get('name', 'desconocido')}")
    lines.append(f"- **Identificador Socrata:** `{metadata.get('id', 'p6dx-8zbt')}`")
    lines.append(f"- **Columnas reportadas por la API:** {len(actual)}")
    if total_rows is not None:
        lines.append(f"- **Total de registros (count(*)):** {total_rows:,}")
    rows_updated = _fmt_ts(metadata.get("rowsUpdatedAt"))
    lines.append(f"- **Última actualización de filas en origen:** {rows_updated}")
    lines.append(f"- **Diccionario generado:** {generated_at}")
    lines.append("")

    # --- Resumen de validación de esquema ---
    if report is not None:
        lines.append("## Estado de validación de esquema")
        lines.append("")
        estado = "OK ✅" if report.ok else "FALLA ❌ (columnas requeridas ausentes)"
        lines.append(f"- **Estado:** {estado}")
        lines.append(f"- **Requeridas ausentes:** {report.missing_required or 'ninguna'}")
        lines.append(f"- **Opcionales ausentes:** {report.missing_optional or 'ninguna'}")
        lines.append(f"- **Columnas nuevas (no esperadas):** {report.new_columns or 'ninguna'}")
        if report.type_mismatches:
            lines.append(f"- **Diferencias de tipo:** {report.type_mismatches}")
        lines.append("")

    # --- Tabla principal de columnas ---
    lines.append("## Columnas del dataset")
    lines.append("")
    lines.append(
        "| # | field_name (API) | Nombre visible | Tipo | ¿Requerida por pipeline? | Notas |"
    )
    lines.append("|---|---|---|---|---|---|")
    for i, (fname, info) in enumerate(sorted(actual.items()), start=1):
        exp = expected_by_name.get(fname, {})
        if fname in required_names:
            is_required = "Sí"
        elif fname in expected_by_name:
            is_required = "Opcional"
        else:
            is_required = "No usada"
        note = exp.get("note", "")
        note = " ".join(note.split()) if note else info.get("description", "")
        note = note.replace("|", "\\|")
        lines.append(
            f"| {i} | `{fname}` | {info['visible_name']} | "
            f"{info['data_type']} | {is_required} | {note} |"
        )
    lines.append("")

    # --- Proxies de competencia y campos críticos ---
    proxies = expected.get("competition_proxy_fields", [])
    critical = expected.get("critical_completeness_fields", [])
    if proxies:
        lines.append("## Proxies de competencia (orden de preferencia)")
        lines.append("")
        for p in proxies:
            present = "presente" if p in actual else "**AUSENTE en la API**"
            lines.append(f"1. `{p}` — {present}")
        lines.append("")
    if critical:
        lines.append(
            "## Campos críticos para el scoring (completitud reportada en cada ingesta)"
        )
        lines.append("")
        for c in critical:
            present = "presente" if c in actual else "**AUSENTE en la API**"
            lines.append(f"- `{c}` — {present}")
        lines.append("")

    # --- Discrepancias documentadas contra el PRD ---
    lines.append("## Discrepancias detectadas contra los supuestos del PRD")
    lines.append("")
    lines.append(
        "Estas diferencias entre los nombres asumidos en el PRD (sección 7.2) y los "
        "campos reales de la API deben tenerse en cuenta al construir el modelo de datos "
        "(Milestone 2). Se documentan aquí por la regla de oro (no inventar columnas):"
    )
    lines.append("")
    lines.append("| Supuesto del PRD | Realidad en la API | Impacto |")
    lines.append("|---|---|---|")
    lines.append(
        "| \"Departamento y Municipio de Ejecución del Contrato\" | **No existe** ese campo. "
        "Los más cercanos son `departamento_proveedor` / `ciudad_proveedor` (geografía del "
        "proveedor adjudicado, no de ejecución) | La dimensión `id_geografia_ejecucion` del "
        "star schema (PRD 12.2) **no puede construirse como se diseñó**; revisar en M2 |"
    )
    lines.append(
        "| \"Proveedores Únicos que Manifestaron Interés\" | Campo real: "
        "`proveedores_unicos_con` = \"Proveedores Unicos con Respuestas\" | Semántica distinta "
        "(respuestas, no manifestaciones de interés) |"
    )
    lines.append(
        "| \"Entidad Centralizada\" | Nombre visible correcto, pero `field_name` = `codigo_pci` | "
        "Validar semántica del campo antes de usarlo como segmentación |"
    )
    lines.append("")

    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    Path(output_path).write_text("\n".join(lines), encoding="utf-8")
    logger.info("Diccionario de datos escrito en %s (%d columnas)", output_path, len(actual))
    return Path(output_path)
