# LicitApta

Motor de inteligencia de oportunidades de contratación pública para PYMES
colombianas, basado en el dataset abierto **SECOP II — Procesos de Contratación**
(`p6dx-8zbt`) de datos.gov.co.

> Fuente única de verdad del proyecto: [`PRD_LicitApta.md`](PRD_LicitApta.md).
> Revisión técnica: [`docs/technical-review.md`](docs/technical-review.md).

## Estado actual: Milestone 1 — Fundación de datos

Implementado en este milestone (solo ingesta; sin limpieza, DuckDB, features, ML ni dashboard):

- Módulo de ingesta por lotes desde la API SODA2 (`src/ingestion/`).
- Validación de esquema **fail-fast** contra los nombres de campo reales de la API.
- Generación automática del diccionario de datos (`docs/diccionario_datos.md`).
- Almacenamiento en la **Raw Layer** en Parquet, particionado por fecha de descarga.
- Control de integridad de conteo y reporte de completitud de campos críticos.

## Requisitos

- Python >= 3.10

## Instalación

```bash
python -m venv .venv && source .venv/bin/activate

# Opción A: solo runtime
pip install -r requirements.txt

# Opción B: desarrollo (incluye pytest, ruff)
pip install -e ".[dev]"
```

## Configuración

```bash
cp .env.example .env               # coloca tu SOCRATA_APP_TOKEN (opcional pero recomendado)
cp config/settings.example.yaml config/settings.yaml
```

Parámetros clave en `config/settings.yaml`:

- `ingestion.max_rows`: límite de muestra para desarrollo (pon `null` para el
  backfill completo de ~8.8M de filas; ver riesgo R-01 del technical-review).
- `ingestion.batch_size`: filas por lote (`$limit`, por defecto 50 000).
- `incremental.cursor_field`: campo real para cargas incrementales
  (`fecha_de_ultima_publicaci`).

## Uso (CLI)

```bash
# 1. Validar el esquema de la API (falla si falta una columna requerida)
licitapta-ingest validar-esquema

# 2. Generar el diccionario de datos validado
licitapta-ingest generar-diccionario

# 3. Descargar una muestra representativa hacia data/raw/ (según max_rows)
licitapta-ingest descargar --modo backfill

# 4. Carga incremental (registros nuevos desde el último corte)
licitapta-ingest descargar --modo incremental
```

Si no instalas el paquete, puedes ejecutar el módulo directamente:

```bash
PYTHONPATH=src python -m ingestion.cli generar-diccionario
```

## Estructura

Ver [`architecture.md`](architecture.md) y la sección 10 del PRD.

## Pruebas

```bash
pytest
```

Las pruebas usan una fixture con los **metadatos reales** del dataset
(`tests/fixtures/p6dx-8zbt.metadata.json`) capturados durante el Milestone 1, por
lo que la validación de esquema se prueba contra el esquema real de la API.
