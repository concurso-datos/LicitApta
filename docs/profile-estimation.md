# Estimación de Procesamiento — Data Profiling LicitApta

**Fecha:** 2026-07-13
**Milestone:** 1.5 — Data Profiling
**Muestra medida:** 5,000 filas (8 archivos Parquet, descarga 2026-07-12)
**Dataset completo:** 8,815,647 registros (count(*) validado contra la API)

---

## 1. Metodología

Las estimaciones se obtienen midiendo el comportamiento real del pipeline sobre la
muestra de 5,000 filas y extrapolando linealmente al dataset completo.
Se asume que la distribución de valores, cardinalidad y nulos es representativa de
la población (sesgo de orden potencial documentado en §6).

### Mediciones directas sobre la muestra

| Métrica | Valor medido | Fuente |
|---|---|---|
| Filas en la muestra | 5,000 | `data/raw/` actual |
| Archivos Parquet | 8 | `data/raw/fecha_descarga=2026-07-12/` |
| Tamaño en disco (zstd) | 1.51 MB | `os.path.getsize` |
| **Bytes/fila comprimido** | **301.8** | Disco / filas |
| RAM consumida en pandas | 7.40 MB | `df.memory_usage(deep=True).sum()` |
| **Bytes/fila en memoria** | **1,479** | RAM / filas |
| **Ratio de compresión** | **4.9×** | RAM / Disco |
| Tiempo de carga (8 files) | 0.11 s | `time.time()` |
| **Tiempo de carga/fila** | **22 µs** | 0.11 s / 5,000 |
| Columnas | 58 | `df.shape[1]` |
| Tipos pandas | 58 StringDtype | `df.dtypes` |

---

## 2. Estimaciones para el dataset completo (8,815,647 filas)

### 2.1 Tamaño en disco

```
8,815,647 filas × 301.8 bytes/fila = 2.66 GB (comprimido, zstd)
```

A 50,000 filas/lote → ~177 archivos Parquet al completar el backfill.

### 2.2 Memoria RAM

```
8,815,647 filas × 1,479 bytes/fila = ~13.0 GB en memoria (pandas StringDtype)
```

> **Cuello de botella #1 (crítico):** Cargar el dataset completo en un solo
> DataFrame requiere ~13 GB de RAM. Una máquina con 8–16 GB no puede cargar
> todo en memoria simultáneamente. El módulo de profiling debe procesar en
> **chunks** o usar agregación incremental para cada análisis.

### 2.3 Tiempo de carga

```
8,815,647 filas × 22 µs/fila ≈ 194 s (~3.2 min) solo carga I/O
```

Con chunking (leer un archivo a la vez) y SSD, se estima **2–5 minutos** de
carga pura. Con HDD, podría ser 10–20 minutos.

### 2.4 Tiempo de profiling completo

Estimación según tipo de análisis:

| Análisis | Estrategia | Tiempo estimado (full) |
|---|---|---|
| Esquema / nulos / cardinalidad | Chunked, acumulativo | 3–6 min |
| Estadísticas numéricas | Chunked, `pd.concat` final | 4–8 min |
| Top-N categóricas | Chunked, `Counter` acumulativo | 3–5 min |
| Duplicados por `id_del_proceso` | Sort + groupby en chunks | 5–10 min |
| Análisis temporal | Chunked, distribución por año/mes | 3–5 min |
| Embeddings / correlaciones | Sólo sobre muestra | < 1 min |
| **Total estimado** | — | **20–40 min** |

> Para la **muestra de 5,000 filas** el profiling completo se ejecuta en
> **< 10 segundos**.

---

## 3. Estrategia de procesamiento adoptada

Dado que el objetivo de este milestone es establecer la línea base de calidad de
datos **antes** de diseñar las reglas de limpieza del Milestone 2, el profiling se
ejecuta sobre la **muestra disponible (5,000 filas)** con las siguientes
consideraciones:

1. El módulo está diseñado para procesar la raw layer completa en modo chunked
   (configurable en `config/settings.yaml` vía `profiling.chunk_size`), pero en
   esta primera ejecución usa todos los archivos disponibles en memoria.
2. Todos los resultados intermedios se guardan en `data/profile/` como CSV/Parquet
   para que puedan compararse cuando se descargue el dataset completo.
3. El profiling es **100% de solo lectura** sobre `data/raw/`; no escribe ni modifica
   ningún archivo de la Raw Layer.

---

## 4. Posibles cuellos de botella

| # | Cuello de botella | Severidad | Mitigación |
|---|---|---|---|
| 1 | RAM para 8.8M filas en memoria (~13 GB) | Alta | Procesar por chunks; usar DuckDB en M2 |
| 2 | Tiempo de carga I/O (~3 min para full) | Media | Procesar un archivo a la vez; ignorar columnas no necesarias por análisis |
| 3 | Cardinalidad alta en texto libre (`nombre_del_procedimiento`, `descripci_n_del_procedimiento`) | Media | Calcular solo cardinalidad y muestras, no frecuencias completas |
| 4 | Sesgo de orden en la muestra | Media | Los primeros 5,000 `:id` pueden no ser representativos del rango temporal completo; resultados son orientativos, no definitivos |
| 5 | Fechas almacenadas como StringDtype | Baja | Conversión lazy en el módulo de profiling, sin modificar la raw layer |

---

## 5. Supuestos

1. La distribución de nulos, cardinalidad y rangos de valores es **aproximadamente
   uniforme** a lo largo del dataset ordenado por `:id` (no validado).
2. El valor de bytes/fila es estable; en la práctica puede variar si los lotes
   más nuevos tienen más texto libre o campos adicionales completados.
3. Las estimaciones de tiempo asumen un SSD NVMe; con HDD multiplicar por 3–5×.
4. La muestra incluye registros desde los primeros `:id` del dataset, que
   corresponden a procesos más **antiguos**. El análisis temporal puede no
   reflejar la distribución actual.

---

## 6. Nota sobre representatividad de la muestra

La paginación por cursor `:id` descarga registros en orden de inserción en Socrata,
no en orden cronológico. Los primeros `:id` del dataset corresponden a los procesos
más antiguos registrados en la plataforma. Esto implica:

- Los patrones de modalidad/categoría/departamento pueden diferir respecto al
  periodo reciente.
- El análisis de competencia puede estar sesgado hacia comportamientos históricos
  más tempranos (potencialmente menor número de oferentes, diferentes rangos de
  presupuesto).

**Recomendación para el Milestone 2:** descargar al menos 100,000 filas con una
distribución temporal más amplia (por ejemplo, filtrando por año reciente) antes
de fijar las reglas de limpieza definitivas.
