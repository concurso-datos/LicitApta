# Arquitectura — LicitApta

> **Nota (corrige IC-01 del technical-review):** este archivo estaba
> desincronizado con el PRD (describía `data/processed/`, `src/preprocessing/`
> y solo 2 notebooks). Se reescribe para reflejar la arquitectura real del PRD
> (sección 9 y 10). La fuente de verdad es `PRD_LicitApta.md`; la expansión
> formal vivirá en `docs/arquitectura.md` (entregable de la sección 24).

## Capas del pipeline (PRD 9.3)

```
API SODA2 (SECOP II) ──► Raw (Parquet) ──► Curated (star schema) ──► DuckDB
                                                     └──► Feature Store ──► Modelo/Score ──► Dashboard
```

Separación estricta de capas: Raw → Curated → Feature Store → Modelo → Presentación.

## Estructura del repositorio (implementada en Milestone 1)

```
LicitApta/
├── data/
│   ├── raw/          # Parquet crudo, particionado por fecha_descarga (Milestone 1)
│   ├── curated/      # star schema (Milestone 2)
│   ├── features/     # Feature Store ligero (Milestone 4+)
│   ├── warehouse/    # DuckDB (Milestone 2)
│   └── external/     # datos de referencia (ej. GeoJSON departamentos)
│
├── src/
│   ├── ingestion/    # [M1] descarga SODA2, validación de esquema, diccionario, Parquet
│   │   ├── api_client.py
│   │   ├── download.py
│   │   ├── schema_validation.py
│   │   ├── data_dictionary.py
│   │   ├── storage.py
│   │   └── cli.py
│   └── utils/        # config, logging (compartido)
│
├── config/           # settings.example.yaml, logging.yaml, schema_expected.yaml
├── docs/             # PRD derivados, technical-review, diccionario_datos (generado)
├── notebooks/        # exploración (no es fuente de verdad de producción)
├── tests/            # pruebas por módulo (+ fixtures)
├── pyproject.toml / requirements.txt
├── .env.example
└── README.md
```

## Estado por Milestone

- **Milestone 1 (implementado):** módulo `src/ingestion/` completo — descarga por
  lotes con cursor `:id`, validación de esquema fail-fast, diccionario de datos y
  Raw Layer en Parquet.
- **Milestones 2+ (pendientes):** transformación, star schema, DuckDB, features,
  scoring, ML y dashboard — fuera del alcance del Milestone 1.
