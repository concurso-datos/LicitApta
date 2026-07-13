# Revisión Técnica — LicitApta PRD v1.0

**Autor:** Technical Lead Review (AI)
**Fecha:** 2026-07-12
**Documento revisado:** `PRD_LicitApta.md` v1.0
**Estado del repositorio al momento de la revisión:** Solo existen `PRD_LicitApta.md`, `architecture.md` (desactualizado), `src/ingestion/download.py` (vacío) y `.vscode/settings.json`. El proyecto está en fase pre-implementación.

---

## Índice

1. [Veredicto ejecutivo](#1-veredicto-ejecutivo)
2. [Inconsistencias técnicas](#2-inconsistencias-técnicas)
3. [Riesgos de implementación](#3-riesgos-de-implementación)
4. [Decisiones pendientes bloqueantes](#4-decisiones-pendientes-bloqueantes)
5. [Verificación de coherencia arquitectónica](#5-verificación-de-coherencia-arquitectónica)
6. [Verificación de ejecutabilidad del roadmap](#6-verificación-de-ejecutabilidad-del-roadmap)
7. [Verificación del modelo de datos para el MVP](#7-verificación-del-modelo-de-datos-para-el-mvp)
8. [Propuestas de mejora al PRD](#8-propuestas-de-mejora-al-prd)
9. [Checklist de bloqueos previos al Milestone 1](#9-checklist-de-bloqueos-previos-al-milestone-1)

---

## 1. Veredicto ejecutivo

El PRD está bien estructurado, es coherente en su propósito y tiene una filosofía técnica sólida (evolución incremental, separación de capas, explicabilidad). Es un documento de referencia de calidad superior a la media para un proyecto de hackathon.

Sin embargo, la revisión identifica **10 inconsistencias técnicas concretas**, **10 riesgos de implementación** (3 de ellos de severidad alta), **7 decisiones que deben tomarse antes de comenzar a codificar** y **un desacoplamiento total entre `architecture.md` y el PRD** que, de no corregirse, generará confusión inmediata durante la implementación.

El proyecto **es ejecutable** hasta el Milestone 4 (score heurístico) sin riesgos críticos. Los Milestones 5 y 6 (embeddings y recomendación) tienen riesgo alto de no completarse en el tiempo de un hackathon típico y deben tratarse como opcionales reforzados, no como compromisos de entrega.

---

## 2. Inconsistencias técnicas

### IC-01 · `architecture.md` completamente desincronizado con el PRD

**Severidad: Alta**

El archivo `architecture.md` en la raíz del repositorio describe una estructura de carpetas diferente a la del PRD:

| Elemento | `architecture.md` (actual) | PRD sección 10 (fuente de verdad) |
|---|---|---|
| Capas de datos | `data/raw/`, `data/processed/`, `data/external/` | `data/raw/`, `data/curated/`, `data/features/`, `data/warehouse/` |
| Módulo de transformación | `src/preprocessing/clean.py` | `src/transform/` |
| Módulos faltantes | — | `src/modeling_data/`, `src/scoring/`, `src/dashboard/`, `src/utils/` |
| Notebooks | 2 notebooks | 7 notebooks |
| Carpetas faltantes | — | `models/`, `tests/`, `config/` |

**Acción requerida:** reescribir `architecture.md` o borrarlo y dejar que el PRD (sección 10) sea la fuente de verdad hasta que se cree el archivo `docs/arquitectura.md` especificado en la sección 24.

---

### IC-02 · Doble FK de geografía no documentada en el diagrama ER

**Severidad: Media**

La tabla `fact_proceso_contratacion` (sección 12.2) define dos claves foráneas hacia geografía:
- `id_geografia_entidad` → derivado de `Departamento Entidad / Ciudad Entidad`
- `id_geografia_ejecucion` → derivado de `Departamento y Municipio de Ejecución del Contrato`

Sin embargo, el diagrama ER (sección 12.4) muestra una sola conexión entre `fact_proceso_contratacion` y `dim_geografia`, omitiendo la segunda relación. Este patrón (role-playing dimension) es válido en star schema, pero **debe documentarse explícitamente** o generará errores de modelado durante la implementación.

**Acción requerida:** actualizar el diagrama ER para mostrar las dos FKs con sus alias (`dim_geografia AS dim_geografia_entidad` y `dim_geografia AS dim_geografia_ejecucion`).

---

### IC-03 · Campos de texto libre ausentes del modelo de datos

**Severidad: Media**

Los campos `Nombre del Procedimiento` y `Descripción del Procedimiento` se identifican en la sección 7.2 como insumo para la Fase 5 (embeddings), pero no aparecen en la tabla `fact_proceso_contratacion` de la sección 12.2. Tampoco se define una tabla satélite para texto libre.

Si estos campos no se persisten en la Curated Layer, la Fase 5 tendrá que volver a la Raw Layer para obtenerlos, rompiendo el principio de separación estricta de capas (sección 9.3).

Adicionalmente, el campo `Referencia del Proceso` aparece en la sección 7.2 con uso "trazabilidad" pero tampoco figura en la fact table.

**Acción requerida:** agregar `nombre_procedimiento`, `descripcion_procedimiento` y `referencia_proceso` a `fact_proceso_contratacion`, o documentar explícitamente una tabla satélite `fact_proceso_texto` para los campos de texto largo.

---

### IC-04 · `fecha_ultima_publicacion` ausente del modelo de datos

**Severidad: Media**

La sección 11.4 especifica que la deduplicación conserva "el registro con `Fecha de Última Publicación` más reciente". La sección 11.2 basa las cargas incrementales en este campo. Sin embargo, `fecha_ultima_publicacion` **no figura en `fact_proceso_contratacion`** (sección 12.2).

Esto significa que, una vez construida la Curated Layer, no se puede determinar cuándo fue actualizado por última vez un proceso, imposibilitando el modo incremental sobre datos ya curados.

**Acción requerida:** agregar `fecha_ultima_publicacion` a `fact_proceso_contratacion`.

---

### IC-05 · Particionamiento de la Curated Layer no especificado

**Severidad: Media**

La sección 11.2 especifica que la Raw Layer se particiona por `fecha_descarga=YYYY-MM-DD`. La sección 11.8 menciona "particionamiento de Parquet por año de publicación del proceso" como optimización de rendimiento.

Sin embargo, no queda claro a qué capa aplica el particionamiento por año: si es solo para la Curated Layer, solo para la Raw Layer, o para ambas. La sección 12 no especifica el esquema de particionamiento de los archivos Parquet de la Curated Layer.

**Acción requerida:** documentar explícitamente en la sección 12 o en `docs/modelo_datos.md` que la Curated Layer se particiona por `anio_publicacion` y que la Raw Layer se particiona por `fecha_descarga`.

---

### IC-06 · Estrategia de paginación por cursor `:id` necesita validación temprana

**Severidad: Media**

La sección 11.2 propone usar `$order=:id` con `$where :id > <último_id>` como estrategia de paginación estable. El campo `:id` de Socrata es un identificador de fila del sistema, no del dataset. En datasets con actualizaciones frecuentes (no solo inserciones), los registros modificados pueden recibir un nuevo `:id` o mantener el mismo; el comportamiento varía por implementación de Socrata.

Además, para cargas **incrementales** (no solo backfill), la sección 11.2 describe filtrar por `Fecha de Última Publicación`, que es el enfoque correcto para actualizaciones. Pero el cursor de `:id` del backfill inicial y el filtro de fecha del incremental son estrategias ortogonales que no se integran explícitamente en un algoritmo unificado.

**Acción requerida:** incluir en el Milestone 1 una prueba explícita de que `$order=:id` funciona establemente en el endpoint `p6dx-8zbt`. Documentar el algoritmo unificado de paginación (backfill por `:id`, incremental por fecha) en `docs/flujo_etl.md`.

---

### IC-07 · Separación entre `src/transform` y `src/modeling_data` ambigua en el diagrama de arquitectura

**Severidad: Baja**

El diagrama de flujo (sección 9.1) agrupa limpieza + normalización + construcción del esquema en estrella bajo el mismo nodo "Módulo de Transformación (src/transform)". Sin embargo, la sección 10 separa explícitamente `src/transform/` (limpieza) de `src/modeling_data/` (star schema).

Quien implemente el Milestone 2 basándose solo en el diagrama de la sección 9.1 podría colocar la lógica del star schema dentro de `src/transform/`, violando la separación de módulos de la sección 10.

**Acción requerida:** actualizar el diagrama de sección 9.1 para mostrar dos nodos separados: "Limpieza/Normalización (src/transform)" y "Star Schema (src/modeling_data)".

---

### IC-08 · `dim_categoria` referencia una tabla de códigos UNSPSC externa no documentada

**Severidad: Baja**

La sección 12.3 especifica que `dim_categoria` puede incluir `descripcion_categoria` "si disponible en el dataset o en tabla de referencia pública de códigos UNSPSC", y que `nivel_jerarquico_unspsc` es "derivable de la estructura del código".

No se documenta:
- La URL o fuente de la tabla de referencia UNSPSC a usar.
- Si los códigos UNSPSC en SECOP II corresponden a la versión estándar internacional o a una adaptación colombiana.
- El comportamiento esperado cuando un código UNSPSC del dataset no aparece en la tabla de referencia.

**Acción requerida:** documentar explícitamente en la sección 12.3 si se usará una tabla de referencia externa (con URL), o si `descripcion_categoria` se derivará únicamente del propio dataset (campo de descripción en el recurso de la API, si existe).

---

### IC-09 · Criterio de tolerancia de integridad inconsistente

**Severidad: Baja**

La sección 18 (criterio de aceptación de HU-A1) define una tolerancia de `±0.1%` en el conteo de filas descargadas vs. conteo de la API. Sin embargo, el texto dice "por concurrencia de actualizaciones", lo cual implica que el dataset puede actualizarse durante la descarga.

Con 8.4M de filas y actualizaciones concurrentes, una diferencia de 0.1% representa hasta ~8,400 filas faltantes o extra, que podrían incluir procesos activos relevantes para el Índice de Oportunidad. No se documenta qué acción debe tomar el pipeline si la discrepancia supera ese umbral.

**Acción requerida:** definir explícitamente la acción cuando el conteo supera el umbral (reintentar descarga, notificar y continuar, o detener con error).

---

### IC-10 · Nombre del proyecto en estructura de repositorio

**Severidad: Baja**

La sección 10 describe la estructura con `licitapta/` (minúsculas) como directorio raíz. El repositorio real se llama `LicitApta` (CamelCase). Esta discrepancia puede generar confusión en referencias a rutas relativas en scripts y configuración.

**Acción requerida:** unificar la convención de nombres. Sugerencia: usar `licitapta/` como nombre del package Python interno (`src/`) y `LicitApta` como nombre del repositorio Git (ya existente).

---

## 3. Riesgos de implementación

### R-01 · Tiempo de descarga de 8.4M de filas en un hackathon [ALTO]

**Descripción:** Con lotes de 50,000 filas, se necesitan aproximadamente 168 requests. Asumiendo 1-3 segundos por request con App Token, la descarga completa tomaría entre 3 y 9 horas. En un hackathon de 48-72 horas, esto consume una fracción significativa del tiempo disponible, especialmente si la descarga debe interrumpirse y reanudarse.

**Mitigación propuesta:**
- Definir un subconjunto de referencia explícito para desarrollo (~500K-1M filas, últimos 3-5 años) y reservar la descarga completa para la fase final de validación.
- Documentar el tiempo estimado de descarga medido en el Milestone 1 como parte del entregable.
- Evaluar si el concurso acepta un subconjunto estadísticamente representativo en lugar del dataset completo.

---

### R-02 · Alta tasa de nulos en el campo clave de competencia [ALTO]

**Descripción:** El campo `numero_ofertas_recibidas` (o su equivalente confirmado en el diccionario real) es la variable objetivo central del sistema. Si su tasa de completitud es inferior al 40-50%, el Índice de Oportunidad perdería su base estadística y el sistema no podría demostrar valor real.

No existe en el PRD un criterio mínimo de completitud para los campos críticos del scoring que, de no cumplirse, detenga o reformule el diseño del Índice.

**Mitigación propuesta:**
- Agregar al Milestone 1 una validación explícita: "si la tasa de completitud de los campos `proveedores_manifestaron_interes`, `numero_ofertas_recibidas` y `proveedores_invitados` es inferior al X% (definir umbral), notificar y revisar el diseño del score".
- Definir una jerarquía de fallback: si `numero_ofertas_recibidas` tiene muchos nulos, usar `proveedores_manifestaron_interes` como proxy secundario, y `proveedores_invitados` como proxy terciario (solo para modalidades donde aplica).

---

### R-03 · Mapa coroplético de Colombia sin fuente de datos geoespaciales [ALTO]

**Descripción:** El módulo 4 del dashboard ("Mapa de Calor Colombia") requiere un GeoJSON o shapefile con los polígonos de los 32 departamentos de Colombia para renderizar el mapa coroplético. Esta dependencia **no está documentada en ninguna parte del PRD**: no aparece en el modelo de datos, no en las dependencias del dashboard, no en la estructura del repositorio.

Sin este archivo, el módulo de mapa no puede implementarse.

**Mitigación propuesta:**
- Agregar `data/external/colombia_departamentos.geojson` a la estructura del repositorio (sección 10) con una nota sobre su origen: el GeoJSON oficial de los departamentos está disponible públicamente (IGAC/DANE).
- Agregar la fuente al diccionario de datos y a `docs/modelo_datos.md` como "dato geoespacial de referencia".

---

### R-04 · Concurrencia de escritura en DuckDB [MEDIO]

**Descripción:** DuckDB en modo archivo `.duckdb` admite **un solo escritor concurrente** y múltiples lectores, pero no escrituras concurrentes. Si el dashboard (lector) y el pipeline de actualización (escritor) corren simultáneamente en el mismo archivo, se producirá un error de bloqueo.

El PRD no documenta este comportamiento ni establece una estrategia para manejar actualizaciones mientras el dashboard está activo.

**Mitigación propuesta:**
- Documentar que el pipeline de actualización debe correr con el dashboard detenido, o implementar un patrón de escritura en un archivo temporal + swap atómico.
- Alternativamente, usar DuckDB en modo in-memory para el dashboard y reconstruirlo desde Parquet al inicio de cada sesión, aceptando un tiempo de carga inicial.

---

### R-05 · Validación de pesos del score heurístico sin criterio objetivo [MEDIO]

**Descripción:** La sección 14.3 propone pesos `w1..w5` configurables y dice que se validarán "con el equipo durante el Milestone 4". Sin embargo, no existe un criterio objetivo para determinar si los pesos son correctos antes de tener el modelo supervisado de la Fase 4.

Sin un criterio de validación, los pesos son arbitrarios y la "Fase 3 funcional" del roadmap no está realmente validada.

**Mitigación propuesta:**
- Definir un proceso de validación heurística: calcular el score con los pesos iniciales propuestos sobre el 20% de datos históricos más recientes y verificar manualmente que los procesos con mayor score corresponden intuitivamente a procesos de baja competencia (revisión cualitativa con 20-30 casos).
- Documentar este proceso como criterio de aceptación de HU-C1.

---

### R-06 · Cargas incrementales con posible pérdida de registros actualizados [MEDIO]

**Descripción:** El modo incremental filtra por `Fecha de Última Publicación > última_fecha_corte`. Si el campo de fecha no incluye componente de hora (o si su precisión es solo a nivel de día), y se procesan registros en la misma fecha del corte, el filtro `>` puede excluirlos.

Un proceso publicado el mismo día del corte pero después de la hora de ejecución del pipeline quedaría fuera hasta la próxima ejecución. Si el corte es diario esto es aceptable, pero no está documentado.

**Mitigación propuesta:**
- Usar `>=` en lugar de `>` para el filtro incremental, más una lógica de deduplicación robusta que garantice idempotencia (ya prevista en la sección 11.4).
- Documentar la frecuencia mínima recomendada de ejecución del modo incremental (ej. diaria).

---

### R-07 · Embeddings sobre 8.4M de textos sin GPU [MEDIO]

**Descripción:** La generación de embeddings con modelos sentence-transformers en CPU para 8.4M de registros puede tomar entre 24 y 96 horas dependiendo del modelo. El PRD reconoce esto en la sección 22.4 y propone usar un subconjunto, pero el Milestone 6 del roadmap lo trata como un entregable planificado, no como un riesgo contingente.

**Mitigación propuesta:**
- Reclasificar el Milestone 6 explícitamente como "condicional a disponibilidad de GPU o tiempo de cómputo suficiente".
- Documentar el tamaño máximo de subconjunto viable para embeddings en CPU (estimado: ~100K-200K registros en tiempo razonable) y establecer ese subconjunto como el alcance de la Fase 5 en el contexto del hackathon.

---

### R-08 · Normalización DIVIPOLA puede fallar para datos geográficos de ejecución [BAJO]

**Descripción:** La sección 11.4 especifica enriquecimiento geográfico con DIVIPOLA para `Departamento Entidad`. Sin embargo, el campo `Departamento y Municipio de Ejecución del Contrato` (usado para `id_geografia_ejecucion`) puede tener formatos distintos, incluyendo registros "extranjeros" o valores combinados que no tienen código DIVIPOLA válido.

**Mitigación propuesta:**
- Aplicar la normalización DIVIPOLA como transformación con fallback a `NULL` (sin fallar) cuando un valor no matchea, registrando la tasa de fallos como métrica de calidad de datos.

---

### R-09 · `dim_tiempo` sin rango definido puede crecer indefinidamente [BAJO]

**Descripción:** La sección 12.3 describe `dim_tiempo` como "tabla de calendario estándar" pero no especifica el rango de fechas a generar (ej. 2014–2030). Si se genera dinámicamente a partir de los datos reales, no habrá filas para fechas futuras de procesos activos. Si se genera estáticamente, debe definirse el rango.

**Mitigación propuesta:**
- Definir el rango de `dim_tiempo` como 2014–2030 (o el año del concurso + 4 años), cubrir fechas pasadas y futuras relevantes.

---

### R-10 · Modelo supervisado: fuga de información temporal si el split no es riguroso [BAJO]

**Descripción:** La sección 13 (Fase 4) especifica "split temporal (entrenar con años anteriores, validar con el año más reciente disponible)". Esto es correcto, pero las features como `competencia_promedio_categoria` (Fase 2) deben calcularse **solo con datos del conjunto de entrenamiento** antes de ser aplicadas al conjunto de validación. Si se calculan sobre el dataset completo y luego se splittea, hay fuga de información.

**Mitigación propuesta:**
- Documentar en el módulo `src/features/` que todas las features de tipo "promedio histórico" deben calcularse con un cutoff temporal antes de ser aplicadas a datos fuera de ese cutoff.

---

## 4. Decisiones pendientes bloqueantes

Las siguientes decisiones **deben tomarse antes de iniciar el desarrollo** del milestone correspondiente. No tomarlas a tiempo generará retrabajo.

### D-01 · Framework del dashboard: Streamlit vs. Plotly Dash [Antes de Milestone 3]

El PRD menciona ambas opciones sin elegir. Las diferencias materiales son:

| Criterio | Streamlit | Plotly Dash |
|---|---|---|
| Curva de aprendizaje | Menor | Mayor |
| Manejo de estado de sesión | Limitado (rerun completo) | Flexible (callbacks) |
| Filtros encadenados complejos | Requiere `st.session_state` | Nativo con callbacks |
| Mapa coroplético (Plotly) | Integración directa | Integración directa |
| Velocidad de prototipado | Mayor | Menor |

**Recomendación:** Streamlit para el contexto de hackathon, dado que el dashboard no tiene requisitos de estado de sesión complejo (sin autenticación, sin perfiles persistentes). El único módulo que requiere atención especial es el de "Top Oportunidades personalizadas" (Fase 6), que puede implementarse con `st.session_state`.

---

### D-02 · Problema supervisado: regresión vs. clasificación en bandas [Antes de Milestone 5]

La Fase 4 no elige entre predecir `numero_ofertas_recibidas` directamente (regresión) o predecir bandas (baja/media/alta competencia) (clasificación).

**Recomendación:** comenzar con **clasificación en 3 bandas** (ej. 1 oferta = baja competencia, 2-5 = media, 6+ = alta), ya que:
1. Es más fácil de comunicar en el dashboard.
2. Es más robusta frente a valores atípicos (procesos con 50+ ofertas que distorsionarían una regresión).
3. Se alinea directamente con las categorías cualitativas del Índice de Oportunidad (sección 14.5).

Definir los umbrales de las bandas debe hacerse **después** de la Fase 1 (analítica descriptiva), una vez que se conozca la distribución real de `numero_ofertas_recibidas`.

---

### D-03 · Modelo de embeddings específico para español [Antes de Milestone 6]

Opciones viables (open-source, sin API externa):

| Modelo | Tamaño | Velocidad CPU | Calidad ES |
|---|---|---|---|
| `paraphrase-multilingual-MiniLM-L12-v2` | 118M params | Rápido | Buena |
| `distiluse-base-multilingual-cased-v2` | 135M params | Moderado | Buena |
| `hiiamsid/sentence_similarity_spanish_es` | ~110M params | Rápido | Muy buena (ES-nativo) |

**Recomendación:** `paraphrase-multilingual-MiniLM-L12-v2` como primera opción (buen balance velocidad/calidad para el contexto del hackathon).

---

### D-04 · Gestión de entorno: `requirements.txt` vs. `pyproject.toml` [Antes de Milestone 1]

El PRD lista ambas opciones. Para reproducibilidad en un hackathon donde el jurado necesita ejecutar el código:

**Recomendación:** `pyproject.toml` con dependencias fijas (compatible con `pip install -e .`), más un `requirements.txt` generado (`pip freeze`) para reproducibilidad exacta del entorno. Esto permite que el agente de Cursor y el jurado instalen el proyecto de forma estándar.

---

### D-05 · Umbral mínimo de completitud para campos críticos [Antes de Milestone 2]

El PRD menciona documentar tasas de completitud pero no define cuándo un campo con demasiados nulos invalida el diseño. Necesita definirse antes de construir la Curated Layer.

**Recomendación:** definir como criterio de aceptación del Milestone 2:
- Si `numero_ofertas_recibidas` tiene completitud < 30%: rediseñar el score usando como variable primaria `proveedores_manifestaron_interes`.
- Si ambos campos tienen completitud < 20%: escalar el riesgo y revisar el alcance del Índice de Oportunidad con el equipo.

---

### D-06 · Fuente del GeoJSON de departamentos de Colombia [Antes de Milestone 3]

El módulo de Mapa de Calor requiere este archivo. No está documentado en el PRD.

**Recomendación:** usar el GeoJSON oficial del IGAC (Instituto Geográfico Agustín Codazzi) disponible en datos abiertos, o el GeoJSON del repositorio público de Natural Earth simplificado a nivel de departamentos colombianos. Documentar la fuente en `data/external/README.md` y en el diccionario de datos.

---

### D-07 · Estrategia de demo para el concurso [Antes de Milestone 7]

El PRD no especifica si el dashboard se presentará:
- (a) Ejecutado en vivo desde el repositorio clonado localmente.
- (b) Desplegado en una URL pública (ej. Streamlit Community Cloud, Hugging Face Spaces).
- (c) Grabado en video con capturas de pantalla.

Esta decisión afecta la configuración de `requirements.txt`, las rutas de datos (absolutas vs. relativas), y si los datos curados deben incluirse en el repositorio o descargarse en el momento de la demo.

**Recomendación:** preparar dos modos: (b) con un subconjunto de datos para la demo pública y (a) con el dataset completo local para validación técnica. Documentar ambos en el `README.md`.

---

## 5. Verificación de coherencia arquitectónica

### Estado general: **Coherente en el PRD, desacoplada del código existente**

La arquitectura descrita en el PRD (secciones 9, 10, 11) es internamente coherente:
- El flujo Raw → Curated → Feature Store → Modelo → Dashboard está bien definido.
- Los principios (separación de capas, idempotencia, fail-fast) son correctos y están bien justificados.
- La elección de DuckDB + Parquet es apropiada y bien fundamentada para el volumen objetivo.

**Problema crítico:** el archivo `architecture.md` (actualmente la única documentación técnica persistida en el repositorio aparte del PRD) describe una arquitectura diferente y más simple. Cualquier agente de IA o desarrollador que lea `architecture.md` antes del PRD tomará decisiones incorrectas de estructura de carpetas.

**Acción inmediata recomendada:** antes de escribir cualquier código, mover `architecture.md` a `docs/arquitectura.md` y reescribirlo completamente para que refleje la arquitectura del PRD.

### Puntos de coherencia verificados:

| Aspecto | ¿Coherente? | Observación |
|---|---|---|
| Flujo de datos (sección 9 vs 11) | Sí | El diagrama de sección 9.1 y el flujo de sección 11.1 son consistentes |
| Modelo de datos vs. preguntas de negocio (sección 4.4 vs 12) | Sí | Todas las dimensiones necesarias para las preguntas de negocio existen en el star schema |
| Features de ML vs. campos disponibles (sección 13 vs 7.2) | Sí | Todas las features propuestas son derivables de columnas existentes en el dataset |
| Roadmap vs. backlog (sección 20 vs 19) | Sí | La priorización P0/P1/P2 se alinea con los milestones |
| Dashboard vs. preguntas de negocio (sección 15 vs 4.4) | Sí | Trazabilidad documentada en el Anexo 26.1 |
| Criterios de aceptación vs. historias de usuario (sección 18 vs 17) | Parcial | No todas las HU tienen un criterio de aceptación formal. Las épicas A y C están bien cubiertas; las épicas B, D y E necesitan más criterios |

---

## 6. Verificación de ejecutabilidad del roadmap

### Análisis por Milestone

| Milestone | Ejecutabilidad | Observación |
|---|---|---|
| M1 — Fundación de datos | **Alta** | Bien acotado. El único riesgo es el comportamiento de `:id` para paginación (R-06), detectable en las primeras horas. |
| M2 — Pipeline completo | **Media-Alta** | Depende de cuántos datos se decidan descargar (R-01). El subconjunto de 1M filas es viable. El star schema está bien especificado (salvo IC-02, IC-03, IC-04). |
| M3 — Analítica descriptiva | **Alta** | Bien especificado. Bloqueado por D-03 (GeoJSON) para el módulo de mapa. |
| M4 — Feature Engineering + Score | **Alta** | Bien especificado. Bloqueado por D-05 (validación de pesos) y R-05. |
| M5 — Modelo supervisado | **Media** | Bloqueado por D-02 (regresión vs clasificación). El riesgo de fuga temporal (R-10) debe gestionarse. Viable en tiempo de hackathon si el dataset de entrenamiento es un subconjunto manejable. |
| M6 — Embeddings + Recomendación | **Baja** | Riesgo alto de tiempo computacional (R-07). Debe tratarse explícitamente como condicional. El sistema de recomendación sin retroalimentación real de usuarios tiene valor demostrativo limitado. |
| M7 — Documentación y empaquetado | **Alta** | Bien acotado. Bloqueado por D-07 (estrategia de demo). |

### Observación crítica sobre la secuencia

El roadmap describe una escalera lineal de complejidad, lo cual es correcto. Sin embargo, los Milestones 5 y 6 se describen en la sección 19 como P1 y P2 respectivamente, lo que los hace "deseables" pero no obligatorios. Esta inconsistencia entre el backlog (P1/P2 = opcionales) y el roadmap (M5/M6 = planificados) puede generar expectativas falsas.

**Recomendación:** etiquetar explícitamente en la sección 20 que los Milestones 5, 6 y 7 son condicionales al tiempo disponible, y que el producto es demostrable y concursa desde el Milestone 4.

---

## 7. Verificación del modelo de datos para el MVP

### Veredicto: **Suficiente para MVP con 4 gaps que deben corregirse**

El star schema es apropiado y bien diseñado para las consultas analíticas previstas. Las vistas materializadas de la sección 12.5 cubren todas las preguntas de negocio de la sección 4.4.

### Gaps identificados (ver también secciones IC-02 a IC-05):

**Gap 1 — Campos de texto libre para Fase 5**
`nombre_procedimiento` y `descripcion_procedimiento` deben estar en la Curated Layer. Opción A: agregar a `fact_proceso_contratacion`. Opción B (preferida si los textos son largos): tabla `fact_proceso_texto` con FK a `id_proceso`.

**Gap 2 — Doble geografía en la fact table**
El modelo soporta dos dimensiones geográficas (entidad y ejecución) pero el diagrama no lo refleja. Debe documentarse el patrón role-playing dimension.

**Gap 3 — `fecha_ultima_publicacion` en fact table**
Necesaria para el modo incremental y para ordenar snapshots duplicados.

**Gap 4 — Metadatos de confianza estadística por dimensión**
Las vistas analíticas (sección 12.5) calculan promedios por departamento/categoría/modalidad, pero no guardan el tamaño de muestra (conteo `n`). El score heurístico calculado sobre 5 observaciones históricas tiene mucho menos confianza que uno calculado sobre 5,000. Se recomienda que todas las vistas incluyan `n_observaciones` junto a cada métrica agregada, para que el dashboard pueda mostrar el nivel de confianza (sección 22.1 ya documenta el riesgo de sesgos por bajo volumen en departamentos pequeños).

### Suficiencia para las preguntas de negocio (sección 4.4):

| Pregunta de negocio | ¿Cubierta por el modelo? |
|---|---|
| ¿Dónde hay menos competencia? | Sí — `vw_competencia_por_departamento` |
| ¿Qué sectores tienen mayor crecimiento? | Sí — `vw_tendencia_temporal_categoria` |
| ¿Qué departamentos presentan mejores oportunidades? | Sí — combinación de vistas |
| ¿Qué rango de presupuesto es más frecuente? | Sí — `vw_distribucion_presupuesto` |
| ¿Cuántos competidores suele haber? | Sí — `vw_competencia_por_modalidad` + `vw_competencia_por_categoria` |
| ¿Qué modalidades generan menos competencia? | Sí — `vw_competencia_por_modalidad` |
| ¿Qué categorías UNSPSC presentan mejores condiciones? | Sí — `vw_competencia_por_categoria` |

---

## 8. Propuestas de mejora al PRD

Las siguientes mejoras se proponen para incorporarse en una versión 1.1 del PRD antes de comenzar la implementación. Se presentan ordenadas por prioridad.

### M-01 · Agregar `fecha_ultima_publicacion`, campos de texto y `referencia_proceso` a la fact table [ALTA]

Sección a modificar: 12.2. Ver detalle en IC-03 y IC-04.

---

### M-02 · Documentar fuente de GeoJSON y agregarlo a la estructura del repositorio [ALTA]

Sección a modificar: 10 y 15.2. Agregar `data/external/` con los archivos geoespaciales de referencia y su fuente documentada.

---

### M-03 · Actualizar el diagrama ER para mostrar el patrón role-playing dimension [ALTA]

Sección a modificar: 12.4. Ver IC-02.

---

### M-04 · Agregar `n_observaciones` a todas las vistas analíticas y al Feature Store [MEDIA]

Todas las métricas agregadas (promedios de competencia por categoría, departamento, modalidad) deben incluir el conteo de observaciones. Esto es necesario para:
1. El dashboard (mostrar confianza junto al score).
2. El score heurístico (posiblemente penalizar scores basados en muy pocas observaciones).

Sección a modificar: 12.5 y 13 (Fase 2, features candidatas).

---

### M-05 · Agregar criterio mínimo de completitud de campos críticos como go/no-go del Milestone 2 [MEDIA]

Sección a modificar: 18 (Criterios de aceptación) y 20 (Milestone 2). Ver D-05.

---

### M-06 · Especificar el framework del dashboard (Streamlit) [MEDIA]

Sección a modificar: 9.2 (tabla de decisiones tecnológicas). Agregar la decisión de Streamlit sobre Dash con su justificación. Ver D-01.

---

### M-07 · Documentar el algoritmo unificado de paginación (backfill + incremental) [MEDIA]

Sección a modificar: 11.2. El algoritmo debe describir explícitamente cómo el modo backfill (cursor por `:id`) y el modo incremental (filtro por `Fecha de Última Publicación`) se integran en un único módulo de ingesta con lógica de bifurcación clara.

---

### M-08 · Reclasificar Milestones 5 y 6 como condicionales [MEDIA]

Sección a modificar: 20. Agregar una nota explícita indicando que M5 y M6 son condicionales al tiempo disponible, y que el producto está en estado de concurso desde M4.

---

### M-09 · Definir estrategia de demo para el concurso [BAJA]

Sección a modificar: 24 (Entregables). Ver D-07. Agregar un entregable `docs/guia_demo.md` que documente cómo ejecutar el dashboard para la presentación al jurado.

---

### M-10 · Agregar tabla de dependencias de librerías por módulo [BAJA]

El PRD menciona DuckDB, Parquet, sentence-transformers, LightGBM/XGBoost, FAISS, Streamlit pero no en una tabla de dependencias centralizada que permita estimar el `requirements.txt` antes de comenzar. Agregar como Anexo 26.4.

Dependencias sugeridas a documentar:
- `duckdb`, `pyarrow`, `pandas`, `requests`
- `scikit-learn`, `lightgbm` o `xgboost`
- `sentence-transformers`, `faiss-cpu`
- `streamlit`, `plotly`
- `pyyaml`, `python-dotenv`

---

## 9. Checklist de bloqueos previos al Milestone 1

Antes de escribir la primera línea de código de producción, los siguientes puntos deben estar resueltos:

- [ ] **`architecture.md` actualizado** para reflejar la arquitectura del PRD (IC-01).
- [ ] **Framework del dashboard elegido** (D-01 — recomendación: Streamlit).
- [ ] **Decisión sobre gestión de entorno** tomada (D-04 — recomendación: `pyproject.toml` + `requirements.txt`).
- [ ] **Socrata App Token obtenido** y configurado en `.env.example`.
- [ ] **GeoJSON de departamentos de Colombia** localizado y su fuente documentada (D-06, R-03).
- [ ] **Estructura del repositorio creada** según sección 10 del PRD (carpetas `data/`, `src/`, `notebooks/`, `models/`, `docs/`, `tests/`, `config/`).
- [ ] **`.gitignore` configurado** para excluir `data/` (excepto muestras de prueba), `.env`, artefactos de modelos grandes.
- [ ] **`fact_proceso_contratacion` actualizado** para incluir `fecha_ultima_publicacion`, `nombre_procedimiento`, `descripcion_procedimiento` (IC-03, IC-04).
- [ ] **Criterio mínimo de completitud** de campos críticos definido como go/no-go del Milestone 2 (D-05).

---

*Fin del documento — LicitApta Technical Review v1.0*
*Próxima revisión recomendada: al finalizar el Milestone 1, una vez obtenido el diccionario de datos real de la API.*
