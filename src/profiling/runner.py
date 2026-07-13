"""Orquestador del Data Profiling — Milestone 1.5.

Ejecuta todos los analizadores sobre la Raw Layer, escribe los artefactos
CSV/Parquet en data/profile/ y genera los documentos Markdown en docs/.

Modo 100% lectura sobre data/raw/.
"""

from __future__ import annotations

import json
import time
from pathlib import Path

import pandas as pd

from profiling.budget import analyze_budget
from profiling.categoricals import analyze_categoricals
from profiling.competition import analyze_competition
from profiling.dates import analyze_dates
from profiling.duplicates import analyze_duplicates
from profiling.geography import analyze_geography
from profiling.integrity import analyze_integrity
from profiling.loader import load_raw_layer, split_column_types
from profiling.numerics import analyze_numerics
from profiling.schema_analysis import analyze_schema
from utils.logging_config import get_logger

logger = get_logger("profiling.runner")


def run_profile(
    raw_dir: str = "data/raw",
    profile_dir: str = "data/profile",
    docs_dir: str = "docs",
) -> dict:
    """Ejecuta el profiling completo y escribe todos los artefactos."""
    t_start = time.time()
    Path(profile_dir).mkdir(parents=True, exist_ok=True)
    Path(docs_dir).mkdir(parents=True, exist_ok=True)

    # ------------------------------------------------------------------ #
    # 1. Carga
    # ------------------------------------------------------------------ #
    logger.info("=== DATA PROFILING — Milestone 1.5 ===")
    df = load_raw_layer(raw_dir)
    split_column_types(df)

    # ------------------------------------------------------------------ #
    # 2. Análisis
    # ------------------------------------------------------------------ #
    logger.info("[1/8] Esquema y calidad...")
    schema = analyze_schema(df)
    _save_csv(schema["per_column"], profile_dir, "schema_quality.csv")

    logger.info("[2/8] Duplicados...")
    dupes = analyze_duplicates(df)
    _save_json(dupes, profile_dir, "duplicates.json",
               exclude_keys=["top_multi_snapshot_processes"])
    if isinstance(dupes.get("top_multi_snapshot_processes"), pd.DataFrame):
        _save_csv(dupes["top_multi_snapshot_processes"], profile_dir, "duplicates_top.csv")

    logger.info("[3/8] Variables numéricas...")
    numerics = analyze_numerics(df)
    _save_json(numerics, profile_dir, "numerics.json",
               exclude_keys=["distribution_bins"])

    logger.info("[4/8] Variables categóricas...")
    cats = analyze_categoricals(df)
    cats_flat = _flatten_categoricals(cats)
    _save_csv(pd.DataFrame(cats_flat), profile_dir, "categoricals_top.csv")
    _save_json({"categoricals": cats}, profile_dir, "categoricals_full.json")

    logger.info("[5/8] Variables temporales...")
    dates = analyze_dates(df)
    _save_json({"dates": dates}, profile_dir, "dates.json")

    logger.info("[6/8] Competencia...")
    competition = analyze_competition(df)
    _save_json(competition, profile_dir, "competition.json")

    logger.info("[7/8] Geografía...")
    geo = analyze_geography(df)
    _save_json({"geography": geo}, profile_dir, "geography.json")

    logger.info("[8/8] Presupuesto e integridad...")
    budget = analyze_budget(df)
    _save_json(budget, profile_dir, "budget.json")
    integrity = analyze_integrity(df)
    _save_csv(pd.DataFrame(integrity).drop(columns=["sample_ids"], errors="ignore"),
              profile_dir, "integrity_rules.csv")

    elapsed = time.time() - t_start
    logger.info("Profiling completado en %.1fs", elapsed)

    # ------------------------------------------------------------------ #
    # 3. Documentos Markdown
    # ------------------------------------------------------------------ #
    results = {
        "df": df,
        "schema": schema,
        "dupes": dupes,
        "numerics": numerics,
        "cats": cats,
        "dates": dates,
        "competition": competition,
        "geo": geo,
        "budget": budget,
        "integrity": integrity,
        "elapsed_s": elapsed,
    }

    logger.info("Generando docs/data-profile.md ...")
    _write_data_profile(results, docs_dir)

    logger.info("Generando docs/data-quality-report.md ...")
    _write_quality_report(results, docs_dir)

    logger.info("Generando docs/data-anomalies.md ...")
    _write_anomalies(results, docs_dir)

    logger.info("=== Profiling finalizado. Documentos en %s/ ===", docs_dir)
    return results


# ======================================================================== #
#  Helpers de escritura
# ======================================================================== #

def _save_csv(df_or_list, profile_dir: str, filename: str) -> None:
    if isinstance(df_or_list, pd.DataFrame):
        df_or_list.to_csv(Path(profile_dir) / filename, index=False, encoding="utf-8")
    elif isinstance(df_or_list, list):
        pd.DataFrame(df_or_list).to_csv(Path(profile_dir) / filename, index=False, encoding="utf-8")


def _save_json(data: dict, profile_dir: str, filename: str,
               exclude_keys: list[str] | None = None) -> None:
    clean = _json_serializable(data, exclude_keys or [])
    (Path(profile_dir) / filename).write_text(
        json.dumps(clean, ensure_ascii=False, indent=2), encoding="utf-8"
    )


def _json_serializable(obj, exclude_keys: list[str]) -> object:
    if isinstance(obj, dict):
        return {
            k: _json_serializable(v, exclude_keys)
            for k, v in obj.items()
            if k not in exclude_keys
        }
    if isinstance(obj, list):
        return [_json_serializable(i, exclude_keys) for i in obj]
    if isinstance(obj, pd.DataFrame):
        return obj.to_dict(orient="records")
    if hasattr(obj, "item"):
        return obj.item()
    if isinstance(obj, float):
        return round(obj, 6)
    return obj


def _flatten_categoricals(cats: list[dict]) -> list[dict]:
    rows = []
    for c in cats:
        for tv in c.get("top_values", []):
            rows.append({
                "column": c["column"],
                "value": tv["value"],
                "count": tv["count"],
                "pct": tv["pct"],
                "cardinality": c["cardinality"],
            })
    return rows


# ======================================================================== #
#  Generadores de documentos Markdown
# ======================================================================== #

def _md_table(headers: list[str], rows: list[list]) -> str:
    header_row = "| " + " | ".join(headers) + " |"
    sep_row = "|" + "|".join(["---"] * len(headers)) + "|"
    data_rows = ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join([header_row, sep_row] + data_rows)


def _write_data_profile(r: dict, docs_dir: str) -> None:
    r["df"]
    schema = r["schema"]
    dupes = r["dupes"]
    numerics = r["numerics"]
    dates = r["dates"]
    competition = r["competition"]
    geo = r["geo"]
    budget = r["budget"]
    cats = r["cats"]
    elapsed = r["elapsed_s"]
    sm = schema["summary"]

    lines: list[str] = []
    a = lines.append

    a("# Data Profile — SECOP II (p6dx-8zbt)")
    a("")
    a("> Generado automáticamente por `licitapta-profile`. Raw Layer: `data/raw/`.")
    a(f"> Análisis de solo lectura. Tiempo de ejecución: **{elapsed:.1f}s**.")
    a("")

    # ---- Resumen ejecutivo ----
    a("## 1. Resumen ejecutivo del dataset")
    a("")
    a(_md_table(
        ["Métrica", "Valor"],
        [
            ["Filas totales (muestra)", f"{sm['total_rows']:,}"],
            ["Columnas", sm["total_columns"]],
            ["Columnas completamente completas (0% nulos)", sm["columns_100pct_complete"]],
            ["Columnas con algún nulo", sm["columns_with_any_null"]],
            ["Columnas completamente vacías", sm["completely_empty_columns"]],
            ["Columnas constantes (un solo valor)", sm["constant_columns"]],
            ["Columnas de baja cardinalidad (≤20 valores únicos)", sm["low_cardinality_columns"]],
            ["IDs de proceso únicos", dupes.get("unique_processes", "N/A")],
            ["Filas duplicadas por id_del_proceso", dupes.get("extra_snapshot_rows", "N/A")],
            ["% filas redundantes (snapshots extra)", f"{dupes.get('pct_redundant_rows', 0):.1f}%"],
        ],
    ))
    a("")

    # ---- Esquema por columna ----
    a("## 2. Calidad por columna")
    a("")
    a("Columnas ordenadas por % de nulos semánticos (descendente). "
      "Los nulos semánticos incluyen `NA`, `'No Definido'`, `'No Aplica'`, cadena vacía.")
    a("")
    pc = schema["per_column"].sort_values("pct_null_semantic", ascending=False)
    table_rows = []
    for _, row in pc.iterrows():
        req = "✅" if row["required"] else ""
        const = "⚠️ CONST" if row["is_constant"] else ""
        empty = "❌ VACÍA" if row["is_completely_empty"] else ""
        table_rows.append([
            f"`{row['column']}`",
            req,
            f"{row['pct_null_semantic']:.1f}%",
            f"{row['pct_empty_string']:.1f}%",
            row["cardinality"],
            f"{row['pct_unique']:.1f}%",
            const or empty or "",
        ])
    a(_md_table(
        ["Columna", "Req.", "% Nulo semántico", "% Vacío", "Cardinalidad", "% Únicos", "Flags"],
        table_rows,
    ))
    a("")

    # ---- Duplicados ----
    a("## 3. Duplicados")
    a("")
    a(_md_table(
        ["Métrica", "Valor"],
        [
            ["Duplicados exactos (todas las columnas)", dupes.get("exact_duplicates", "N/A")],
            ["Duplicados por :id de Socrata", dupes.get("socrata_id_duplicates", "N/A")],
            ["Procesos únicos (id_del_proceso)", f"{dupes.get('unique_processes', 0):,}"],
            ["Procesos con más de 1 snapshot", dupes.get("process_id_duplicates_count", "N/A")],
            ["Filas extra (snapshots adicionales)", dupes.get("extra_snapshot_rows", "N/A")],
            ["% filas redundantes", f"{dupes.get('pct_redundant_rows', 0):.2f}%"],
        ],
    ))
    a("")
    a("**Distribución de versiones** (cuántos registros por proceso):")
    a("")
    vd = dupes.get("version_distribution", {})
    a(_md_table(
        ["Versiones por proceso", "Cantidad de procesos"],
        [[k, v] for k, v in sorted(vd.items())],
    ))
    a("")
    a(f"> {dupes.get('note', '')}")
    a("")

    # ---- Numéricas ----
    a("## 4. Variables numéricas")
    a("")
    for stat in numerics.get("stats", []):
        col = stat["column"]
        if "error" in stat:
            a(f"### `{col}` — sin valores")
            continue
        a(f"### `{col}`")
        a("")
        a(_md_table(
            ["Estadístico", "Valor"],
            [
                ["N válidos", f"{stat['n_valid']:,}"],
                ["% Nulos", f"{stat['pct_null']:.1f}%"],
                ["% Ceros", f"{stat['pct_zero']:.1f}%"],
                ["% Negativos", f"{stat['pct_negative']:.1f}%"],
                ["Mínimo", stat["min"]],
                ["Q1", stat["q1"]],
                ["Mediana", stat["median"]],
                ["Media", stat["mean"]],
                ["Q3", stat["q3"]],
                ["P95", stat["p95"]],
                ["P99", stat["p99"]],
                ["Máximo", stat["max"]],
                ["Desviación estándar", stat["std"]],
                ["IQR", stat["iqr"]],
                ["Outliers (IQR)", f"{stat['n_outliers_iqr']} ({stat['pct_outliers_iqr']:.1f}%)"],
            ],
        ))
        a("")

    # ---- Categóricas (top-5 por columna) ----
    a("## 5. Variables categóricas — top 5 valores")
    a("")
    for cat in cats:
        col = cat["column"]
        top = cat["top_values"][:5]
        a(f"### `{col}` (cardinalidad: {cat['cardinality']})")
        if cat.get("ortho_suspects"):
            a(f"> ⚠️ Variantes ortográficas detectadas: {', '.join(cat['ortho_suspects'][:3])}")
        if top:
            a(_md_table(
                ["Valor", "Conteo", "%"],
                [[t["value"], t["count"], f"{t['pct']:.1f}%"] for t in top],
            ))
        a(f"Valores raros (< 0.5%): **{cat.get('rare_values_count', 0)}**")
        a("")

    # ---- Temporales ----
    a("## 6. Variables temporales")
    a("")
    date_rows = []
    for d in dates:
        if d.get("n_valid", 0) == 0:
            date_rows.append([f"`{d['column']}`", "vacía", "—", "—", "—", "—"])
            continue
        gaps = ", ".join(str(y) for y in d.get("gap_years", [])[:5]) or "ninguno"
        date_rows.append([
            f"`{d['column']}`",
            f"{d['pct_null']:.1f}%",
            d.get("min_date", ""),
            d.get("max_date", ""),
            d.get("n_future", 0),
            gaps,
        ])
    a(_md_table(
        ["Columna", "% Nulo", "Fecha mín", "Fecha máx", "Futuras", "Huecos de año"],
        date_rows,
    ))
    a("")

    # ---- Competencia ----
    a("## 7. Proxies de competencia")
    a("")
    a("### Completitud")
    a("")
    a(_md_table(
        ["Columna", "% Completa", "% Nulos", "% Ceros"],
        [
            [f"`{c['column']}`", f"{c['pct_complete']:.1f}%",
             f"{c['pct_null']:.1f}%", f"{c['pct_zero']:.1f}%"]
            for c in competition.get("completeness", [])
        ],
    ))
    a("")
    a("### Estadísticas descriptivas")
    a("")
    for stat in competition.get("stats", []):
        a(f"**`{stat['column']}`** — media: {stat['mean']} | mediana: {stat['median']} "
          f"| máx: {stat['max']} | p99: {stat['p99']}")
        db = stat.get("distribution_bands", {})
        a(
            f"  Bandas: 0 ofertas={db.get('0_offers', 0)} | 1={db.get('1_offer', 0)} "
            f"| 2-5={db.get('2_5_offers', 0)} | 6-10={db.get('6_10_offers', 0)} "
            f"| 11+={db.get('11_plus_offers', 0)}"
        )
    a("")
    a("### Inconsistencias entre proxies")
    a("")
    for inc in competition.get("inconsistencies", []):
        a(f"- **{inc['rule']}**: {inc['n_violations']} registros ({inc['pct_violations']:.1f}%) — {inc['description']}")
    a("")

    # ---- Geografía ----
    a("## 8. Geografía")
    a("")
    for g in geo:
        a(f"### `{g['column']}`")
        a(f"- Cardinalidad: **{g.get('cardinality', 'N/A')}** | % nulos: {g.get('pct_null_or_empty', 0):.1f}%")
        a(f"- Grupos con variantes ortográficas: **{g.get('n_case_variant_groups', 0)}**")
        a(f"- Valores con espacios extra: **{g.get('n_extra_spaces', 0)}**")
        a(f"- Valores con caracteres especiales: **{g.get('n_special_chars', 0)}**")
        a(f"- Valores en MAYÚSCULAS: {g.get('all_uppercase_count', 0)} | minúsculas: {g.get('all_lowercase_count', 0)} | mixtos: {g.get('mixed_case_count', 0)}")
        nc = g.get("n_not_canonical", 0)
        if nc:
            a(f"- ⚠️ Valores no presentes en lista canónica DIVIPOLA: **{nc}** → {g.get('not_canonical_departamentos', [])[:5]}")
        a("")

    # ---- Presupuesto ----
    a("## 9. Presupuesto")
    a("")
    for col in ["precio_base", "valor_total_adjudicacion"]:
        b = budget.get(col, {})
        if not b or b.get("n_valid", 0) == 0:
            continue
        a(f"### `{col}`")
        a(_md_table(
            ["Estadístico", "Valor"],
            [
                ["N válidos", f"{b['n_valid']:,}"],
                ["% Nulos", f"{b['pct_null']:.1f}%"],
                ["N ceros", b.get("n_zero", 0)],
                ["N negativos", b.get("n_negative", 0)],
                ["Mínimo", f"${b['min']:,.0f}"],
                ["Mediana", f"${b['median']:,.0f}"],
                ["Media", f"${b['mean']:,.0f}"],
                ["P95", f"${b['percentiles'].get('p95', 0):,.0f}"],
                ["P99", f"${b['percentiles'].get('p99', 0):,.0f}"],
                ["Máximo", f"${b['max']:,.0f}"],
                ["Outliers extremos (3×IQR)", f"{b.get('n_extreme_outliers_3iqr', 0)} ({b.get('pct_extreme_outliers', 0):.1f}%)"],
            ],
        ))
        a("")
    rel = budget.get("_relation", {})
    if rel:
        a("### Relación precio_base ↔ valor_total_adjudicacion")
        a("")
        a(_md_table(
            ["Métrica", "Valor"],
            [
                ["Registros con ambos campos", rel.get("n_both_present", 0)],
                ["Ratio adjudicado/base (mediana)", rel.get("ratio_adj_over_base_median", "N/A")],
                ["Adjudicado > 110% base", f"{rel.get('n_adjudicado_supera_base_10pct', 0)} ({rel.get('pct_adjudicado_supera_base_10pct', 0):.1f}%)"],
                ["Adjudicado < 10% base (sospechoso)", f"{rel.get('n_adjudicado_muy_bajo_vs_base', 0)} ({rel.get('pct_adjudicado_muy_bajo_vs_base', 0):.1f}%)"],
            ],
        ))
        a("")

    # ---- Integridad ----
    a("## 10. Integridad — reglas de negocio")
    a("")
    a(_md_table(
        ["ID", "Regla", "Severidad", "Violaciones", "%"],
        [
            [r["rule_id"], r["description"], r["severity"],
             r["n_violations"], f"{r['pct_violations']:.2f}%"]
            for r in r["integrity"]
        ],
    ))
    a("")

    Path(docs_dir, "data-profile.md").write_text("\n".join(lines), encoding="utf-8")


def _write_quality_report(r: dict, docs_dir: str) -> None:
    schema = r["schema"]
    dupes = r["dupes"]
    competition = r["competition"]
    geo = r["geo"]
    r["budget"]
    integrity = r["integrity"]
    df = r["df"]
    len(df)

    lines: list[str] = []
    a = lines.append

    a("# Reporte de Calidad de Datos — SECOP II")
    a("")
    a("> Generado automáticamente — Milestone 1.5. Solo lectura sobre `data/raw/`.")
    a("")

    # Resumen de problemas
    critical_issues = [i for i in integrity if i["severity"] == "Crítico" and i["n_violations"] > 0]
    high_issues = [i for i in integrity if i["severity"] == "Alto" and i["n_violations"] > 0]
    pc = schema["per_column"]

    a("## Resumen de problemas de calidad")
    a("")
    a(_md_table(
        ["Categoría", "Problemas detectados"],
        [
            ["Reglas de integridad CRÍTICAS con violaciones", len(critical_issues)],
            ["Reglas de integridad ALTAS con violaciones", len(high_issues)],
            ["Columnas con > 50% nulos semánticos", int((pc["pct_null_semantic"] > 50).sum())],
            ["Columnas completamente vacías", int(pc["is_completely_empty"].sum())],
            ["Columnas constantes", int(pc["is_constant"].sum())],
            ["Grupos de variantes ortográficas (geografía)", sum(g.get("n_case_variant_groups", 0) for g in geo)],
            ["% filas redundantes por snapshots", f"{dupes.get('pct_redundant_rows', 0):.1f}%"],
        ],
    ))
    a("")

    # Campos críticos de scoring
    a("## Completitud de campos críticos del scoring")
    a("")
    critical_fields = [
        "id_del_proceso", "conteo_de_respuestas_a_ofertas",
        "respuestas_al_procedimiento", "proveedores_que_manifestaron",
        "precio_base", "modalidad_de_contratacion",
        "codigo_principal_de_categoria", "departamento_entidad",
        "fecha_de_publicacion_del", "fecha_de_ultima_publicaci",
    ]
    rows = []
    for field in critical_fields:
        row = pc[pc["column"] == field]
        if row.empty:
            rows.append([f"`{field}`", "N/A", "N/A", "⚠️ ausente"])
            continue
        pct_valid = float(row["pct_valid"].iloc[0])
        pct_null = float(row["pct_null_semantic"].iloc[0])
        flag = "✅" if pct_valid >= 90 else ("⚠️" if pct_valid >= 50 else "❌")
        rows.append([f"`{field}`", f"{pct_valid:.1f}%", f"{pct_null:.1f}%", flag])
    a(_md_table(["Campo", "% Completo", "% Nulo sem.", "Estado"], rows))
    a("")

    # Detalle de proxies de competencia
    a("## Proxies de competencia — estado de calidad")
    a("")
    for c in competition.get("completeness", []):
        icon = "✅" if c["pct_complete"] >= 90 else ("⚠️" if c["pct_complete"] >= 50 else "❌")
        a(f"- `{c['column']}`: {icon} **{c['pct_complete']:.1f}%** completo | {c['n_zero']} ceros ({c['pct_zero']:.1f}%)")
    a("")

    # Anomalías geográficas
    a("## Problemas de calidad geográfica")
    a("")
    for g in geo:
        if g.get("n_case_variant_groups", 0) > 0 or g.get("n_extra_spaces", 0) > 0:
            a(f"### `{g['column']}`")
            a(f"- Variantes ortográficas: **{g['n_case_variant_groups']}** grupos")
            if g.get("case_variants"):
                for cv in g["case_variants"][:5]:
                    a(f"  - `{cv['variants']}`")
            a(f"- Espacios extra: **{g.get('n_extra_spaces', 0)}**")
            a(f"- Sin normalización canónica: **{g.get('n_not_canonical', 0)}**")
            a("")

    # Reglas de integridad
    a("## Reglas de integridad — detalle")
    a("")
    for rule in integrity:
        sev = rule["severity"]
        icon = {"Crítico": "🔴", "Alto": "🟠", "Medio": "🟡", "Bajo": "🟢"}.get(sev, "⚪")
        a(f"### {icon} [{rule['rule_id']}] {rule['description']}")
        a(f"- Severidad: **{sev}**")
        a(f"- Violaciones: **{rule['n_violations']}** ({rule['pct_violations']:.2f}%)")
        if rule.get("sample_ids"):
            a(f"- Muestra de IDs afectados: `{', '.join(str(i) for i in rule['sample_ids'][:5])}`")
        a("")

    Path(docs_dir, "data-quality-report.md").write_text("\n".join(lines), encoding="utf-8")


def _write_anomalies(r: dict, docs_dir: str) -> None:
    """Genera el reporte de anomalías, clasificación y propuesta para M2."""
    schema = r["schema"]
    dupes = r["dupes"]
    competition = r["competition"]
    geo = r["geo"]
    budget = r["budget"]
    integrity = r["integrity"]
    dates = r["dates"]
    df = r["df"]
    len(df)

    lines: list[str] = []
    a = lines.append

    a("# Anomalías y Propuesta de Reglas de Limpieza — M2")
    a("")
    a("> Generado automáticamente — Milestone 1.5.")
    a("> **Solo se proponen reglas; no se implementa ninguna en este milestone.**")
    a("> Cada regla está justificada con evidencia cuantitativa de este perfil.")
    a("")

    a("## Clasificación de problemas detectados")
    a("")
    a("| Severidad | Criterio |")
    a("|---|---|")
    a("| 🔴 Crítico | Afecta directamente la clave primaria o el cálculo del Índice de Oportunidad |")
    a("| 🟠 Alto | Introduce sesgo significativo o impide modelar variables clave |")
    a("| 🟡 Medio | Reduce calidad de análisis pero no invalida el sistema |")
    a("| 🟢 Bajo | Estético o menor; puede quedar para versiones posteriores |")
    a("")

    # ------------------------------------------------------------------ #
    # Problemas detectados y propuestas
    # ------------------------------------------------------------------ #
    pc = schema["per_column"]

    anomalies: list[tuple[str, str, str, str, str]] = []
    # (severidad, id, descripción, evidencia, regla M2 propuesta)

    # Snapshots / duplicados
    n_extra = dupes.get("extra_snapshot_rows", 0)
    pct_red = dupes.get("pct_redundant_rows", 0)
    anomalies.append((
        "🟠 Alto",
        "A01",
        f"Duplicados por id_del_proceso: {n_extra} filas redundantes ({pct_red:.1f}%)",
        f"{dupes.get('process_id_duplicates_count', 0)} procesos con múltiples snapshots. "
        f"Distribución de versiones: {dupes.get('version_distribution', {})}",
        "Deduplicar por `id_del_proceso`, conservando el registro con "
        "`fecha_de_ultima_publicaci` más reciente (PRD §11.4). Implementar como paso "
        "obligatorio al construir la Curated Layer en M2.",
    ))

    # Columnas con > 50% nulos
    high_null_cols = pc[pc["pct_null_semantic"] > 50].sort_values("pct_null_semantic", ascending=False)
    for _, row in high_null_cols.iterrows():
        sev = "🔴 Crítico" if row["required"] else "🟡 Medio"
        anomalies.append((
            sev,
            f"A02_{row['column'][:15]}",
            f"`{row['column']}`: {row['pct_null_semantic']:.1f}% nulos semánticos",
            f"Columna {'requerida' if row['required'] else 'opcional'}. Cardinalidad: {row['cardinality']}.",
            f"Documentar en diccionario la tasa real de completitud. "
            f"{'No usar como feature primaria en el Índice de Oportunidad.' if row['required'] else 'Usar como feature secundaria o excluir si nulos superan 70%.'}",
        ))

    # Geografía — variantes ortográficas
    for g in geo:
        nv = g.get("n_case_variant_groups", 0)
        if nv > 0:
            anomalies.append((
                "🟠 Alto",
                f"A03_{g['column'][:10]}",
                f"`{g['column']}`: {nv} grupos de variantes ortográficas detectadas",
                f"Ejemplo: {[cv['variants'] for cv in g.get('case_variants', [])[:2]]}. "
                f"{g.get('n_not_canonical', 0)} valores no presentes en lista DIVIPOLA canónica.",
                "Normalizar: (1) strip() de espacios, (2) title_case uniforme, "
                "(3) join por tabla DIVIPOLA oficial para obtener código departamento canónico. "
                "Sin modificar raw; aplicar solo en la Curated Layer.",
            ))

    # Precios sospechosos
    pb = budget.get("precio_base", {})
    if pb.get("n_zero", 0) > 0 or pb.get("n_negative", 0) > 0:
        anomalies.append((
            "🟠 Alto",
            "A04",
            f"`precio_base`: {pb.get('n_zero', 0)} ceros y {pb.get('n_negative', 0)} negativos",
            f"precio_base=0 imposible para un proceso con presupuesto. "
            f"Mín: {pb.get('min', 0)}, Máx: {pb.get('max', 0)}, Mediana: {pb.get('median', 0):.0f}",
            "Aplicar regla: si precio_base ≤ 0 → marcar como NULL (no usar en "
            "normalización de presupuesto para el score). Documentar tasa y excluir de "
            "estadísticas de presupuesto del Índice de Oportunidad.",
        ))

    outliers_pb = pb.get("n_extreme_outliers_3iqr", 0)
    if outliers_pb > 0:
        anomalies.append((
            "🟡 Medio",
            "A05",
            f"`precio_base`: {outliers_pb} outliers extremos (3×IQR)",
            f"P99: ${pb.get('percentiles', {}).get('p99', 0):,.0f}. Máximo: ${pb.get('max', 0):,.0f}. "
            "La distribución es altamente sesgada a la derecha.",
            "Aplicar escalamiento por percentiles (no z-score) al construir el "
            "`score_accesibilidad_presupuesto` del Índice de Oportunidad (PRD §14.2). "
            "Documentar los contratos de gran cuantía como categoría separada.",
        ))

    # Reglas de integridad violadas
    for rule in integrity:
        if rule["n_violations"] > 0:
            sev_map = {"Crítico": "🔴 Crítico", "Alto": "🟠 Alto",
                       "Medio": "🟡 Medio", "Bajo": "🟢 Bajo"}
            anomalies.append((
                sev_map.get(rule["severity"], "🟡 Medio"),
                f"A06_{rule['rule_id']}",
                f"Regla {rule['rule_id']}: {rule['description']}",
                f"{rule['n_violations']} violaciones ({rule['pct_violations']:.2f}%)",
                "Implementar validación en la transformación de M2 y registrar "
                "registros afectados en una tabla de excepciones (`curated/excepciones/`) "
                "sin eliminarlos del dataset principal.",
            ))

    # Fechas nulas críticas
    for d in dates:
        if d.get("column") in {"fecha_de_publicacion_del", "fecha_de_ultima_publicaci"}:
            if d.get("pct_null", 0) > 5:
                anomalies.append((
                    "🟠 Alto",
                    f"A07_{d['column'][:12]}",
                    f"`{d['column']}`: {d.get('pct_null', 0):.1f}% nulos",
                    "Columna de fecha requerida para el análisis temporal y el modo incremental.",
                    "Excluir registros sin fecha de publicación de los análisis temporales. "
                    "En modo incremental, usar como fallback `fecha_de_ultima_publicaci` → "
                    "`fecha_de_publicacion_del` → fecha de descarga del lote.",
                ))

    # Inconsistencias en proxies de competencia
    for inc in competition.get("inconsistencies", []):
        if inc["n_violations"] > 0:
            anomalies.append((
                "🟡 Medio",
                "A08",
                f"Inconsistencia entre proxies: {inc['rule']}",
                f"{inc['n_violations']} casos ({inc['pct_violations']:.1f}%). {inc['description']}",
                "Documentar en `docs/modelo_datos.md` que los proxies de competencia "
                "no son completamente coherentes entre sí. En M2, elegir `conteo_de_respuestas_a_ofertas` "
                "como proxy primario y usar los demás como validación cruzada.",
            ))

    # Columnas constantes
    const_cols = pc[pc["is_constant"] & pc["required"]]
    if len(const_cols) > 0:
        anomalies.append((
            "🟡 Medio",
            "A09",
            f"Columnas requeridas constantes en la muestra: {list(const_cols['column'])}",
            "En una muestra de 5,000 filas, estas columnas tienen un único valor. "
            "Puede ser representativo del dataset completo o un artefacto del subset.",
            "Verificar con el dataset completo. Si siguen siendo constantes tras el "
            "backfill completo, excluirlas del Feature Store (aportan cero varianza).",
        ))

    # ------------------------------------------------------------------ #
    # Tabla resumen de anomalías
    # ------------------------------------------------------------------ #
    a("## Tabla de anomalías detectadas")
    a("")
    a(_md_table(
        ["ID", "Severidad", "Descripción"],
        [[aid, sev, desc] for sev, aid, desc, _, _ in anomalies],
    ))
    a("")

    # ------------------------------------------------------------------ #
    # Detalle con evidencia y propuesta para cada anomalía
    # ------------------------------------------------------------------ #
    a("## Detalle de anomalías y propuestas de limpieza para M2")
    a("")
    for sev, aid, desc, evidencia, regla in anomalies:
        a(f"### {sev} — {aid}: {desc}")
        a(f"**Evidencia:** {evidencia}")
        a(f"**Regla propuesta para M2:** {regla}")
        a("")

    # ------------------------------------------------------------------ #
    # Síntesis ejecutiva para M2
    # ------------------------------------------------------------------ #
    a("## Síntesis ejecutiva para el Milestone 2")
    a("")
    a("El Milestone 2 (transformación y star schema) **debe implementar al menos** "
      "las siguientes reglas, en orden de prioridad, para que la Curated Layer sea "
      "analíticamente válida:")
    a("")
    a("### Obligatorio (sin esto el Índice de Oportunidad no es confiable)")
    a("")
    a("1. **Deduplicación** por `id_del_proceso` → mantener el snapshot más reciente "
      "(`fecha_de_ultima_publicaci` máxima). Registrar conteo de snapshots descartados.")
    a("2. **Tipado explícito**: convertir fechas (columnas `fecha_*`) a `datetime64`, "
      "numéricos (`precio_base`, conteos de competencia) a `float64`, "
      "categorías de baja cardinalidad a `category`.")
    a("3. **Normalización geográfica**: aplicar `str.strip().str.title()` mínimo; "
      "join opcional contra tabla DIVIPOLA oficial para obtener código canónico.")
    a("4. **Nulos semánticos**: reemplazar `'No Definido'`, `'No Aplica'`, strings vacías "
      "por `pd.NA` en todas las columnas, registrando tasa de nulos pre/post conversión.")
    a("5. **Proxy de competencia**: verificar que `conteo_de_respuestas_a_ofertas` sea "
      "el proxy primario; si supera 30% de nulos en el dataset completo, "
      "usar `respuestas_al_procedimiento` como alternativa según la D-05 del "
      "technical-review.")
    a("")
    a("### Importante (mejora significativa la calidad analítica)")
    a("")
    a("6. **precio_base ≤ 0**: marcar como NULL; no usar en distribución de presupuesto.")
    a("7. **Tabla de excepciones**: registrar los registros que violan R01–R09 en "
      "`data/curated/excepciones.parquet` (no eliminar del dataset principal).")
    a("8. **Escalamiento de precio_base**: normalizar por percentiles de la categoría "
      "para construir `score_accesibilidad_presupuesto` (PRD §14.2).")
    a("")
    a("### Deseable (Milestones posteriores)")
    a("")
    a("9. Enriquecimiento DIVIPOLA para `departamento_entidad` y `ciudad_entidad` "
      "(agrega el código DANE a la `dim_geografia`).")
    a("10. Texto libre: strip + collapse de espacios en `nombre_del_procedimiento` "
      "y `descripci_n_del_procedimiento` antes de la Fase 5 (embeddings).")
    a("")

    Path(docs_dir, "data-anomalies.md").write_text("\n".join(lines), encoding="utf-8")
