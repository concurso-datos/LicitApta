"""Verificación de integridad: reglas de negocio, consistencia entre columnas."""

from __future__ import annotations

import pandas as pd

_NULL_SENTINELS = {"no definido", "no aplica", "null", "none", ""}


def _is_blank(series: pd.Series) -> pd.Series:
    return series.isna() | series.str.strip().str.lower().isin(_NULL_SENTINELS)


def _to_float(series: pd.Series) -> pd.Series:
    return pd.to_numeric(series.astype(str).str.strip(), errors="coerce")


def analyze_integrity(df: pd.DataFrame) -> list[dict]:
    """Evalúa reglas de negocio entre columnas relacionadas.

    Cada regla devuelve:
      - rule_id, description, severity, n_violations, pct_violations, sample_ids
    """
    rules: list[dict] = []
    n = len(df)
    id_col = "id_del_proceso"

    def _sample_ids(mask: pd.Series, k: int = 5) -> list[str]:
        if id_col not in df.columns:
            return []
        return df.loc[mask, id_col].dropna().head(k).tolist()

    # ------------------------------------------------------------------ #
    # R01: Procesos adjudicados sin proveedor adjudicado
    # ------------------------------------------------------------------ #
    if "adjudicado" in df.columns and "nombre_del_proveedor" in df.columns:
        adjudicado = ~_is_blank(df["adjudicado"]) & (
            df["adjudicado"].str.strip().str.lower().isin({"sí", "si", "true", "1", "yes"})
        )
        sin_proveedor = _is_blank(df["nombre_del_proveedor"])
        mask = adjudicado & sin_proveedor
        rules.append(
            {
                "rule_id": "R01",
                "description": "Proceso marcado como adjudicado pero sin proveedor adjudicado registrado",
                "severity": "Alto",
                "n_violations": int(mask.sum()),
                "pct_violations": round(100.0 * mask.sum() / n, 2),
                "sample_ids": _sample_ids(mask),
            }
        )

    # ------------------------------------------------------------------ #
    # R02: precio_base = 0 o negativo
    # ------------------------------------------------------------------ #
    if "precio_base" in df.columns:
        pb = _to_float(df["precio_base"])
        mask = pb.notna() & (pb <= 0)
        rules.append(
            {
                "rule_id": "R02",
                "description": "Precio base igual a cero o negativo (valor imposible para un presupuesto)",
                "severity": "Alto",
                "n_violations": int(mask.sum()),
                "pct_violations": round(100.0 * mask.sum() / n, 2),
                "sample_ids": _sample_ids(mask),
            }
        )

    # ------------------------------------------------------------------ #
    # R03: fecha_de_ultima_publicaci < fecha_de_publicacion_del
    # ------------------------------------------------------------------ #
    if "fecha_de_publicacion_del" in df.columns and "fecha_de_ultima_publicaci" in df.columns:
        fp = pd.to_datetime(df["fecha_de_publicacion_del"], errors="coerce")
        fu = pd.to_datetime(df["fecha_de_ultima_publicaci"], errors="coerce")
        both = fp.notna() & fu.notna()
        mask = both & (fu < fp)
        rules.append(
            {
                "rule_id": "R03",
                "description": "Fecha de última publicación ANTERIOR a la fecha de publicación inicial",
                "severity": "Alto",
                "n_violations": int(mask.sum()),
                "pct_violations": round(100.0 * mask.sum() / n, 2),
                "sample_ids": _sample_ids(mask),
            }
        )

    # ------------------------------------------------------------------ #
    # R04: Procesos cerrados sin estado_del_procedimiento definido
    # ------------------------------------------------------------------ #
    if "estado_de_apertura_del_proceso" in df.columns and "estado_del_procedimiento" in df.columns:
        cerrado = df["estado_de_apertura_del_proceso"].str.strip().str.lower() == "cerrado"
        sin_estado = _is_blank(df["estado_del_procedimiento"])
        mask = cerrado & sin_estado
        rules.append(
            {
                "rule_id": "R04",
                "description": "Proceso con apertura 'Cerrado' pero sin estado del procedimiento definido",
                "severity": "Medio",
                "n_violations": int(mask.sum()),
                "pct_violations": round(100.0 * mask.sum() / n, 2),
                "sample_ids": _sample_ids(mask),
            }
        )

    # ------------------------------------------------------------------ #
    # R05: conteo_ofertas > 0 pero proveedores_manifestaron = 0
    # ------------------------------------------------------------------ #
    if "conteo_de_respuestas_a_ofertas" in df.columns and "proveedores_que_manifestaron" in df.columns:
        ofertas = _to_float(df["conteo_de_respuestas_a_ofertas"])
        interes = _to_float(df["proveedores_que_manifestaron"])
        both = ofertas.notna() & interes.notna()
        mask = both & (ofertas > 0) & (interes == 0)
        rules.append(
            {
                "rule_id": "R05",
                "description": "Hay ofertas recibidas pero cero proveedores manifestaron interés (inverso de lo esperado)",
                "severity": "Medio",
                "n_violations": int(mask.sum()),
                "pct_violations": round(100.0 * mask.sum() / n, 2),
                "sample_ids": _sample_ids(mask),
            }
        )

    # ------------------------------------------------------------------ #
    # R06: duracion = 0 o negativa
    # ------------------------------------------------------------------ #
    if "duracion" in df.columns:
        dur = _to_float(df["duracion"])
        mask = dur.notna() & (dur <= 0)
        rules.append(
            {
                "rule_id": "R06",
                "description": "Duración del contrato igual a cero o negativa",
                "severity": "Medio",
                "n_violations": int(mask.sum()),
                "pct_violations": round(100.0 * mask.sum() / n, 2),
                "sample_ids": _sample_ids(mask),
            }
        )

    # ------------------------------------------------------------------ #
    # R07: URLProceso vacía para procesos activos
    # ------------------------------------------------------------------ #
    if "urlproceso" in df.columns and "estado_de_apertura_del_proceso" in df.columns:
        activo = df["estado_de_apertura_del_proceso"].str.strip().str.lower() == "abierto"
        sin_url = _is_blank(df["urlproceso"])
        mask = activo & sin_url
        rules.append(
            {
                "rule_id": "R07",
                "description": "Proceso activo (estado Abierto) sin URLProceso — no se puede enlazar desde el dashboard",
                "severity": "Alto",
                "n_violations": int(mask.sum()),
                "pct_violations": round(100.0 * mask.sum() / n, 2),
                "sample_ids": _sample_ids(mask),
            }
        )

    # ------------------------------------------------------------------ #
    # R08: id_del_proceso vacío
    # ------------------------------------------------------------------ #
    if id_col in df.columns:
        mask = _is_blank(df[id_col])
        rules.append(
            {
                "rule_id": "R08",
                "description": "Registros sin ID del Proceso (clave primaria del hecho vacía)",
                "severity": "Crítico",
                "n_violations": int(mask.sum()),
                "pct_violations": round(100.0 * mask.sum() / n, 2),
                "sample_ids": [],
            }
        )

    # ------------------------------------------------------------------ #
    # R09: código UNSPSC con formato incorrecto
    # SECOP II almacena los códigos con el prefijo "V1." (ej. "V1.80111500").
    # La longitud esperada es 11 (2 + 1 + 8).  Valores que no coincidan
    # con este patrón son códigos malformados o de versión distinta.
    # ------------------------------------------------------------------ #
    if "codigo_principal_de_categoria" in df.columns:
        import re as _re
        s = df["codigo_principal_de_categoria"].dropna()
        s = s[~s.str.strip().str.lower().isin(_NULL_SENTINELS)]
        # Patrón válido: "V<n>.<8 dígitos>" ej. "V1.80111500"
        _valid_pattern = _re.compile(r"^V\d+\.\d{8}$")
        bad_fmt = s[~s.str.strip().map(lambda v: bool(_valid_pattern.match(v)))]
        desc = (
            "Código UNSPSC con formato distinto a 'V<n>.XXXXXXXX' "
            "(SECOP usa prefijo 'V1.' + 8 dígitos, ej. 'V1.80111500')"
        )
        rules.append(
            {
                "rule_id": "R09",
                "description": desc,
                "severity": "Medio",
                "n_violations": len(bad_fmt),
                "pct_violations": round(100.0 * len(bad_fmt) / n, 2),
                "sample_ids": bad_fmt.head(5).index.tolist(),
            }
        )

    return rules
