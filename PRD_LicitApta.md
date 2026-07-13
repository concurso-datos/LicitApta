# PRD — LicitApta
### Motor de Inteligencia de Oportunidades de Contratación Pública para PYMES colombianas, basado en SECOP II

**Documento:** Product Requirements Document (PRD) — Fuente única de verdad del proyecto
**Concurso:** Datos al Ecosistema 2026 — IA para Colombia (datos.gov.co)
**Dataset base:** SECOP II — Procesos de Contratación (`p6dx-8zbt`), API SODA2
**Herramienta de implementación:** Cursor IDE + Python
**Versión:** 1.0
**Estado:** Aprobado para desarrollo incremental
**Audiencia:** Equipo de desarrollo (humano + agente de IA en Cursor), jurado del concurso, stakeholders

---

## Tabla de contenido

1. [Resumen ejecutivo](#1-resumen-ejecutivo)
2. [Contexto del concurso y alineación estratégica](#2-contexto-del-concurso-y-alineación-estratégica)
3. [Problema](#3-problema)
4. [Visión y objetivos del producto](#4-visión-y-objetivos-del-producto)
5. [Usuarios objetivo y personas](#5-usuarios-objetivo-y-personas)
6. [Alcance del producto (MVP y fuera de alcance)](#6-alcance-del-producto-mvp-y-fuera-de-alcance)
7. [Dataset y fuente de datos: SECOP II](#7-dataset-y-fuente-de-datos-secop-ii)
8. [Restricciones, supuestos y principios de veracidad de datos](#8-restricciones-supuestos-y-principios-de-veracidad-de-datos)
9. [Arquitectura general del sistema](#9-arquitectura-general-del-sistema)
10. [Estructura del repositorio](#10-estructura-del-repositorio)
11. [Pipeline de datos (ETL/ELT)](#11-pipeline-de-datos-etlelt)
12. [Modelo de datos](#12-modelo-de-datos)
13. [Roadmap de Machine Learning por fases](#13-roadmap-de-machine-learning-por-fases)
14. [Índice de Oportunidad — diseño conceptual](#14-índice-de-oportunidad--diseño-conceptual)
15. [Especificación del Dashboard](#15-especificación-del-dashboard)
16. [Fase 2 futura: Índice de Empleabilidad Inteligente — diseño arquitectónico](#16-fase-2-futura-índice-de-empleabilidad-inteligente--diseño-arquitectónico)
17. [Historias de usuario](#17-historias-de-usuario)
18. [Criterios de aceptación](#18-criterios-de-aceptación)
19. [Backlog de producto](#19-backlog-de-producto)
20. [Roadmap por milestones](#20-roadmap-por-milestones)
21. [Métricas y KPIs](#21-métricas-y-kpis)
22. [Riesgos, limitaciones y sesgos](#22-riesgos-limitaciones-y-sesgos)
23. [Seguridad, privacidad y ética de datos](#23-seguridad-privacidad-y-ética-de-datos)
24. [Entregables del proyecto](#24-entregables-del-proyecto)
25. [Glosario](#25-glosario)
26. [Anexos](#26-anexos)

---

## 1. Resumen ejecutivo

**LicitApta** es un motor de inteligencia de datos que analiza el histórico de procesos de contratación pública publicados en **SECOP II** para calcular un **Índice de Oportunidad** por proceso de contratación activo, ayudando a pequeñas y medianas empresas (PYMES), consultores de contratación y cámaras de comercio a identificar en qué procesos existe una mayor probabilidad histórica de tener una competencia manejable, un ticket de entrada razonable y una modalidad de contratación favorable para negocios de menor tamaño.

LicitApta **no predice ganadores** ni asigna una probabilidad de adjudicación a una empresa específica. En su lugar, calcula un **índice relativo de atractivo/accesibilidad del proceso**, construido enteramente a partir de patrones históricos observables en los datos abiertos de SECOP II: número de oferentes, duración del proceso, modalidad de contratación, categoría UNSPSC, entidad contratante, departamento y rangos de presupuesto.

El proyecto se construye con una filosofía de **evolución analítica incremental**: comienza con analítica descriptiva pura (sin ningún modelo), avanza a ingeniería de características, luego a un score heurístico explicable, después a un modelo supervisado, posteriormente a embeddings semánticos sobre las descripciones de los procesos, y finalmente a un sistema de recomendación personalizado por perfil de empresa. Cada fase es funcional y demostrable por sí sola, lo cual reduce el riesgo de un hackathon con tiempo limitado y permite presentar un producto funcional en cualquier punto de corte del roadmap.

El pipeline de datos está diseñado para escalar a los aproximadamente 8.4 millones de registros del dataset, usando descargas por lotes contra la API SODA2, almacenamiento columnar en Parquet, y consultas analíticas de alto rendimiento con DuckDB, evitando la necesidad de infraestructura de big data pesada (Spark, clusters) que sería excesiva para el contexto de un hackathon pero manteniendo un diseño que **sí podría escalar** a producción.

El documento también deja diseñada arquitectónicamente (sin implementar) una **segunda fase** del proyecto, que integraría datos del Servicio Público de Empleo y el DANE para construir un índice de empleabilidad regional cruzado con dinámicas de contratación pública, extendiendo el impacto social de LicitApta más allá de las PYMES hacia la empleabilidad territorial.

---

## 2. Contexto del concurso y alineación estratégica

### 2.1 Concurso

**Datos al Ecosistema 2026 — IA para Colombia**, organizado en el marco de la plataforma de Datos Abiertos de Colombia (datos.gov.co), busca soluciones que utilicen Inteligencia Artificial sobre Datos Abiertos de Colombia para generar impacto social y económico.

### 2.2 Alineación de LicitApta con los criterios esperados del concurso

| Criterio típico de evaluación | Cómo lo aborda LicitApta |
|---|---|
| Uso de Datos Abiertos oficiales | Consumo directo de la API SODA2 de SECOP II, dataset oficial de Colombia Compra Eficiente publicado en datos.gov.co |
| Uso de Inteligencia Artificial | Roadmap de ML de 6 fases: heurísticas → modelo supervisado → embeddings → recomendación |
| Impacto social | Democratización del acceso a contratación pública para PYMES, reducción de asimetría de información |
| Impacto económico | Reducción del costo de búsqueda y postulación para empresas pequeñas; mejora en eficiencia del mercado de contratación pública |
| Escalabilidad / reproducibilidad | Pipeline documentado, arquitectura modular, código abierto potencial |
| Viabilidad técnica en tiempo de hackathon | Roadmap por fases con entregables funcionales independientes en cada milestone |
| Extensibilidad futura | Diseño arquitectónico de integración con DANE y Servicio Público de Empleo (Fase 2) |

### 2.3 Narrativa de impacto

Colombia publica de forma abierta uno de los datasets de contratación pública más grandes de la región (SECOP II), pero el volumen (~8.4M de registros) y la complejidad técnica de acceder a él mediante API hacen que, en la práctica, sea inaccesible para la mayoría de las PYMES, que no cuentan con equipos de datos. LicitApta traduce ese volumen de datos abiertos en una señal simple y accionable: **dónde vale la pena mirar primero**.

---

## 3. Problema

Las pequeñas y medianas empresas colombianas que desean participar en contratación pública enfrentan las siguientes barreras:

1. **Sobrecarga de información**: miles de procesos publicados simultáneamente en SECOP II, sin forma sencilla de filtrarlos por relevancia estratégica.
2. **Desconocimiento de competencia histórica**: no existe una forma accesible de saber cuántos oferentes suelen presentarse a procesos similares antes de invertir tiempo en una propuesta.
3. **Desconocimiento de patrones geográficos**: no se sabe qué departamentos o entidades territoriales tienen mercados de contratación menos saturados.
4. **Desconocimiento de patrones por modalidad**: modalidades como mínima cuantía, contratación directa o licitación pública tienen dinámicas de competencia muy distintas, y esa información no está sintetizada en ningún lugar.
5. **Costo de oportunidad alto**: el tiempo invertido preparando una propuesta para un proceso con baja probabilidad relativa de éxito es tiempo no invertido en procesos más viables.
6. **Barrera técnica de acceso a datos abiertos**: consumir la API SODA2 directamente requiere conocimientos de SoQL, paginación, manejo de grandes volúmenes de datos — conocimientos que la PYME promedio no tiene ni debería necesitar.

### 3.1 Problema central (statement)

> Las PYMES colombianas no tienen forma eficiente de identificar, dentro del universo masivo de procesos de contratación pública, aquellos donde existe una mayor probabilidad histórica de competir en condiciones razonables, lo que genera desperdicio de tiempo, subparticipación en el mercado de compras públicas y perpetuación de la concentración de contratos en un grupo reducido de proveedores recurrentes.

---

## 4. Visión y objetivos del producto

### 4.1 Visión

Convertir el histórico masivo de SECOP II en una capa de inteligencia accesible que democratice el acceso al mercado de contratación pública colombiano, priorizando la información sobre la intuición.

### 4.2 Objetivo general

Construir un sistema analítico y de Machine Learning que, a partir del histórico de SECOP II, calcule un **Índice de Oportunidad** por proceso de contratación activo o por categoría/segmento, y lo exponga mediante un dashboard interactivo.

### 4.3 Objetivos específicos

1. Diseñar e implementar un pipeline de datos capaz de ingerir el dataset completo de SECOP II (~8.4M de filas) por lotes desde la API SODA2, sin descargas manuales.
2. Construir un modelo de datos analítico (esquema en estrella) optimizado para consultas agregadas de competencia histórica.
3. Diseñar un Índice de Oportunidad explicable, evolucionando de heurística a modelo estadístico/ML.
4. Responder de forma sistemática a las preguntas de negocio identificadas en la sección 4.4.
5. Exponer los resultados en un dashboard profesional, navegable por perfil de usuario.
6. Dejar diseñada (no implementada) la arquitectura de integración con DANE y el Servicio Público de Empleo para una futura Fase 2 de empleabilidad.

### 4.4 Preguntas de negocio que el sistema debe poder responder

El sistema (a través del dashboard y/o de consultas analíticas subyacentes) debe permitir responder:

- ¿Dónde hay menos competencia? (por departamento, entidad, categoría UNSPSC, modalidad)
- ¿Qué sectores/categorías tienen mayor crecimiento en número de procesos a lo largo del tiempo?
- ¿Qué departamentos presentan mejores oportunidades relativas para PYMES?
- ¿Qué rango de presupuesto (Precio Base) es el más frecuente por categoría/departamento?
- ¿Cuántos competidores (proveedores que manifestaron interés / presentaron oferta) suele haber, en promedio y en distribución, por tipo de proceso?
- ¿Qué modalidades de contratación generan históricamente menos competencia?
- ¿Qué categorías UNSPSC presentan, según el histórico, mejores condiciones relativas de acceso para empresas pequeñas?

> **Nota de honestidad estadística:** todas las respuestas a estas preguntas son de naturaleza **descriptiva e inferencial sobre el pasado**, no son garantías ni predicciones deterministas sobre procesos futuros. Este principio se repite explícitamente en la sección 8 y debe respetarse en todo el copy del producto.

---

## 5. Usuarios objetivo y personas

### 5.1 Segmentos de usuario

1. **PYMES** que desean iniciar o incrementar su participación en contratación pública.
2. **Consultores independientes en contratación pública** que asesoran a varias empresas y necesitan agilizar la etapa de búsqueda de oportunidades.
3. **Cámaras de comercio** interesadas en orientar a su base de afiliados hacia oportunidades reales de mercado.
4. **Entidades gubernamentales** interesadas en entender la concentración de su propia demanda y su atractivo relativo para el mercado de proveedores pequeños (uso secundario, no es el foco primario del MVP).

### 5.2 Personas

**Persona 1 — "Andrea, gerente de una PYME de servicios de TI"**
- Empresa de 12 empleados, sin equipo de licitaciones dedicado.
- Ha participado en 2 procesos de contratación pública en 3 años, ambos sin éxito.
- No sabe si sus fracasos se deben a que compitió en procesos con 40 oferentes o si simplemente su propuesta fue débil.
- Necesita: una lista corta de oportunidades filtradas, con contexto de competencia esperada.

**Persona 2 — "Carlos, consultor independiente de contratación estatal"**
- Asesora a 8 empresas pequeñas simultáneamente.
- Su cuello de botella es el tiempo de investigación manual en SECOP II.
- Necesita: poder comparar rápidamente departamentos/categorías para orientar a cada cliente.

**Persona 3 — "Cámara de Comercio Regional"**
- Quiere ofrecer a sus afiliados un servicio de valor agregado de inteligencia de mercado.
- Necesita: un dashboard presentable, exportable, con hallazgos por región.

---

## 6. Alcance del producto (MVP y fuera de alcance)

### 6.1 Dentro de alcance del MVP (hackathon)

- Pipeline de ingesta por lotes de SECOP II vía API SODA2 hacia almacenamiento local en Parquet.
- Modelo de datos analítico consultable con DuckDB.
- Analítica descriptiva completa (Fase 1 de ML) sobre el histórico.
- Feature engineering documentado (Fase 2 de ML).
- Score heurístico de Índice de Oportunidad, explicable y auditable (Fase 3 de ML).
- Dashboard interactivo con los módulos descritos en la sección 15.
- Documentación completa (este PRD y sus entregables asociados).

### 6.2 Dentro de alcance extendido (si el tiempo del hackathon lo permite)

- Modelo supervisado (Fase 4 de ML) para estimar nivel de competencia esperado.
- Embeddings sobre descripciones de procesos (Fase 5 de ML) para búsqueda semántica de procesos similares.
- Sistema de recomendación básico por perfil de empresa (Fase 6 de ML).

### 6.3 Fuera de alcance del MVP (explícitamente)

- Predicción de probabilidad de que una empresa específica gane una licitación.
- Automatización de la presentación de propuestas ante SECOP II.
- Integración en tiempo real transaccional con SECOP II (el sistema trabaja sobre snapshots por lotes, no sobre streaming).
- Implementación funcional de la Fase 2 (empleabilidad, DANE, Servicio Público de Empleo) — **solo se diseña arquitectónicamente**.
- Autenticación multiusuario, roles, facturación o cualquier característica de producto comercial SaaS.
- Análisis legal o de cumplimiento normativo de los procesos de contratación.

---

## 7. Dataset y fuente de datos: SECOP II

### 7.1 Identificación del dataset

- **Nombre:** SECOP II - Procesos de Contratación
- **Publicador:** Colombia Compra Eficiente, vía datos.gov.co
- **Identificador Socrata:** `p6dx-8zbt`
- **URL del portal:** `https://www.datos.gov.co/Estad-sticas-Nacionales/SECOP-II-Procesos-de-Contrataci-n/p6dx-8zbt`
- **Endpoint de datos (SODA2):** `https://www.datos.gov.co/resource/p6dx-8zbt.json`
- **Volumen aproximado:** ~8.4 millones de registros (uno por proceso de contratación, no por contrato final).
- **Formato de acceso:** API JSON mediante Socrata Open Data API (SODA2), soporta SoQL (Socrata Query Language) para filtrado, paginación (`$limit` / `$offset`), selección de columnas (`$select`) y agregaciones simples del lado del servidor.

### 7.2 Campos observados en el dataset (referencia, sujeta a validación contra el diccionario oficial)

A partir de la inspección del recurso público, el dataset expone (entre otros) los siguientes campos. **Esta lista es una referencia inicial obtenida por inspección directa del recurso; el equipo de desarrollo DEBE validarla contra el endpoint de metadatos de Socrata (`/api/views/p6dx-8zbt.json`, campo `columns`) antes de fijar el esquema definitivo, dado que Socrata permite adición o renombramiento de columnas por parte del publicador.**

| Campo (nombre visible en el recurso) | Descripción funcional | Uso previsto en LicitApta |
|---|---|---|
| Entidad | Nombre de la entidad estatal contratante | Dimensión de entidad |
| Nit Entidad | NIT de la entidad contratante | Clave de unicidad de entidad |
| Departamento Entidad | Departamento de la entidad contratante | Dimensión geográfica |
| Ciudad Entidad | Ciudad de la entidad contratante | Dimensión geográfica |
| OrdenEntidad | Orden administrativo (Nacional/Territorial) | Segmentación |
| Entidad Centralizada | Naturaleza administrativa de la entidad | Segmentación |
| ID del Proceso | Identificador único del proceso de contratación | Clave primaria del hecho |
| Referencia del Proceso | Referencia interna asignada por la entidad | Identificación / trazabilidad |
| Nombre del Procedimiento | Título del proceso | Insumo para embeddings (Fase 5) |
| Descripción del Procedimiento | Objeto contractual en texto libre | Insumo para embeddings (Fase 5) y categorización |
| Fase | Fase actual del proceso dentro de SECOP II | Filtrado de procesos activos vs. históricos |
| Fecha de Publicación del Proceso | Fecha de publicación inicial | Dimensión temporal, features de tendencia |
| Fecha de Última Publicación | Última actualización del proceso | Vigencia |
| Precio Base | Presupuesto oficial estimado del proceso | Dimensión de presupuesto, segmentación por ticket |
| Modalidad de Contratación | Tipo de modalidad (ej. Mínima cuantía, Licitación pública, Contratación directa, Selección abreviada, Concurso de méritos) | Feature clave del Índice de Oportunidad |
| Justificación Modalidad de Contratación | Sustento normativo de la modalidad elegida | Feature secundaria / contexto |
| Duración / Unidad de Duración | Plazo estimado de ejecución del contrato | Feature de complejidad del proceso |
| Fecha de Recepción de Respuestas / Apertura de Respuesta / Apertura Efectiva | Fechas del ciclo del proceso | Cálculo de duración efectiva del proceso |
| Proveedores Invitados | Nº de proveedores invitados (cuando aplica, ej. mínima cuantía) | Proxy de competencia potencial |
| Proveedores que Manifestaron Interés | Nº de proveedores que expresaron interés | Proxy de competencia real (temprana) |
| Respuestas al Procedimiento / Conteo de Respuestas a Ofertas | Nº de ofertas efectivamente presentadas | **Variable objetivo primaria de "competencia"** |
| Proveedores Únicos que Manifestaron Interés | Nº de proveedores únicos interesados | Proxy adicional de competencia |
| Estado de Apertura del Proceso | Estado del proceso (Abierto, Cerrado, etc.) | Filtrado de vigencia |
| Adjudicado / Estado del Procedimiento | Resultado final del proceso | Variable de desenlace, uso en Fase 4 (modelo supervisado) con extremo cuidado ético (ver sección 8.3) |
| Tipo de Contrato / Subtipo de Contrato | Naturaleza del contrato (obra, prestación de servicios, suministro, etc.) | Dimensión de categorización |
| Código Principal de Categoría (UNSPSC) | Código de clasificación de bienes/servicios de Naciones Unidas | Dimensión de categoría de producto/servicio |
| Departamento y Municipio de Ejecución del Contrato | Geografía de ejecución (distinta de la entidad) | Dimensión geográfica de ejecución |
| URLProceso | Enlace al proceso en SECOP II / SECOP Community | Trazabilidad y enlace de salida desde el dashboard |

> **Regla de oro del proyecto**: si un campo no aparece confirmado en el diccionario de datos oficial obtenido programáticamente en el Milestone 1 (ver sección 20), **no se asume su existencia ni su semántica**. El pipeline debe fallar de forma explícita y visible (no silenciosa) si un campo esperado no está presente.

### 7.3 Consideraciones sobre la API SODA2

- Límite práctico de fila por request: se recomienda `$limit=50000` por lote (ajustable según latencia observada), con paginación vía `$offset` o, preferiblemente, mediante `$order` estable + `$where` sobre un campo tipo cursor (ej. `:id` de Socrata) para evitar los problemas de rendimiento de `$offset` en volúmenes grandes.
- Uso obligatorio de **App Token** de Socrata (`X-App-Token`) para evitar throttling agresivo en descargas masivas.
- El dataset puede tener actualizaciones incrementales; el pipeline debe soportar tanto una **carga histórica completa** (backfill) como **cargas incrementales** basadas en `Fecha de Última Publicación`.
- Se debe registrar (loggear) el total de filas descargadas por lote y compararlo contra el conteo total reportado por el endpoint de metadatos (`$select=count(*)`), como control de integridad.

---

## 8. Restricciones, supuestos y principios de veracidad de datos

### 8.1 Restricciones explícitas del proyecto

1. **No se inventan columnas.** Todo campo utilizado debe existir verificablemente en el dataset SECOP II y estar documentado en el diccionario de datos generado en el Milestone 1.
2. **No se asumen datos que SECOP II no posee**, tales como: información financiera de las empresas oferentes, calificaciones crediticias, historial judicial, tamaño de empresa (Mipyme/no Mipyme) salvo que exista un campo explícito y confirmado para ello, o cualquier dato de terceros no presente en el dataset.
3. **No se promete una probabilidad exacta de ganar una licitación.** Todo output del sistema debe enmarcarse como una medida relativa, histórica y agregada — nunca como una predicción individualizada de éxito.
4. **Solo se usa información inferible mediante datos abiertos.** No se incorporan fuentes cerradas, scraping no autorizado, ni datos personales no publicados oficialmente.

### 8.2 Supuestos de trabajo

- Se asume que el campo de conteo de ofertas/respuestas (o su proxy más cercano confirmado en el diccionario real) es una aproximación razonable — aunque imperfecta — del nivel de competencia de un proceso.
- Se asume que el comportamiento histórico agregado (2019–presente, sujeto a cobertura real del dataset) es representativo para inferencias sobre patrones estructurales de competencia, con la salvedad de que cambios normativos o coyunturales pueden alterar esos patrones (ver riesgos, sección 22).
- Se asume acceso estable a la API pública de datos.gov.co durante el desarrollo; el pipeline debe incorporar reintentos y backoff ante fallos transitorios.

### 8.3 Principio ético central del Índice de Oportunidad

El Índice de Oportunidad **es una medida de accesibilidad relativa del proceso**, no una predicción de victoria. Se prohíbe explícitamente en todo el producto (copy, UI, documentación, nombres de variables en el modelo):

- Cualquier lenguaje que sugiera "probabilidad de ganar".
- Cualquier score que se presente como "score de la empresa" en lugar de "score del proceso/categoría".
- Cualquier uso del histórico de adjudicación para inferir características protegidas o sensibles de proveedores específicos.

Esta restricción debe validarse explícitamente como criterio de aceptación (ver sección 18) en cada entregable de cara al usuario.

---

## 9. Arquitectura general del sistema

### 9.1 Vista de alto nivel

```
                         ┌────────────────────────────┐
                         │   API SODA2 (SECOP II)      │
                         │   datos.gov.co               │
                         └─────────────┬────────────────┘
                                       │  HTTPS / JSON (paginado, por lotes)
                                       ▼
                         ┌────────────────────────────┐
                         │  Módulo de Ingesta (src/ingestion) │
                         │  - Descarga por lotes         │
                         │  - Control de reintentos       │
                         │  - Validación de esquema       │
                         └─────────────┬────────────────┘
                                       ▼
                         ┌────────────────────────────┐
                         │  Raw Layer (data/raw)        │
                         │  Parquet particionado por fecha │
                         └─────────────┬────────────────┘
                                       ▼
                         ┌────────────────────────────┐
                         │  Módulo de Transformación (src/transform) │
                         │  Limpieza, tipado, normalización │
                         └─────────────┬────────────────┘
                                       ▼
                         ┌────────────────────────────┐
                         │  Curated Layer (data/curated) │
                         │  Modelo en estrella (Parquet) │
                         └─────────────┬────────────────┘
                                       ▼
                         ┌────────────────────────────┐
                         │  Capa analítica DuckDB        │
                         │  (data/warehouse/licitapta.duckdb) │
                         └───────┬───────────────┬────────┘
                                 ▼               ▼
                  ┌───────────────────┐   ┌───────────────────────┐
                  │ Notebooks (EDA,     │   │ Feature Store (src/features) │
                  │ analítica descriptiva)│   │ + Módulo ML (src/models)     │
                  └───────────────────┘   └────────────┬──────────────┘
                                                          ▼
                                             ┌────────────────────────┐
                                             │ Índice de Oportunidad     │
                                             │ (heurístico → ML)          │
                                             └────────────┬─────────────┘
                                                          ▼
                                             ┌────────────────────────┐
                                             │ Dashboard (src/dashboard)  │
                                             └────────────────────────┘
```

### 9.2 Justificación de decisiones tecnológicas

| Decisión | Alternativas consideradas | Justificación |
|---|---|---|
| **Parquet como formato de almacenamiento** | CSV, JSON crudo, base de datos relacional | Parquet es columnar, comprimido y con tipado — ideal para 8.4M de filas con lecturas analíticas selectivas por columna. CSV/JSON serían órdenes de magnitud más lentos y pesados en disco. |
| **DuckDB como motor analítico** | PostgreSQL, Spark, SQLite | DuckDB ejecuta SQL analítico de alto rendimiento directamente sobre archivos Parquet sin necesidad de un servidor de base de datos, ideal para el contexto de hackathon (cero infraestructura) y con rendimiento comparable a soluciones OLAP mucho más pesadas para este volumen de datos (single-node, millones de filas). |
| **Python como lenguaje único** | Mezcla Python/R, Node.js | Unifica ingesta, transformación, ML y dashboard en un solo stack, reduce fricción de desarrollo en Cursor IDE. |
| **Sin Spark / sin cluster** | Apache Spark, Dask distribuido | 8.4M de filas es un volumen perfectamente manejable en un solo nodo con Parquet + DuckDB; introducir Spark añadiría complejidad operativa injustificada para el contexto del hackathon. Dask se deja como alternativa documentada si el volumen creciera 10-100x en producción. |
| **Descarga por lotes vs. dataset completo manual** | Descarga única de un archivo CSV/Excel exportado manualmente | El requerimiento explícito del proyecto es demostrar un pipeline reproducible vía API, no una descarga manual; además permite cargas incrementales futuras. |
| **Feature Store simple basado en archivos Parquet versionados** | Feature Store gestionado (Feast, Tecton) | Para el alcance de un hackathon, un Feature Store gestionado es sobre-ingeniería; se documenta un "Feature Store ligero" basado en convención de carpetas y esquemas versionados, con nota de migración futura a Feast si el proyecto escala. |
| **Dashboard en Python (Streamlit o Plotly Dash)** | Frontend separado en JS (React) + backend API | Un dashboard en Python permite reutilizar directamente las consultas DuckDB y los artefactos de modelos sin construir una capa de API adicional, priorizando velocidad de entrega en el contexto del hackathon. Se documenta como decisión revisable si el proyecto migra a un producto comercial. |

### 9.3 Principios arquitectónicos

1. **Separación estricta de capas**: Raw → Curated → Feature Store → Modelo → Presentación. Ninguna capa debe saltarse a la anterior.
2. **Reproducibilidad**: cualquier tabla del modelo de datos debe poder regenerarse ejecutando los scripts del pipeline desde cero contra la Raw Layer.
3. **Idempotencia**: reejecutar un paso del pipeline sobre los mismos datos de entrada debe producir el mismo resultado, sin duplicados.
4. **Explicabilidad primero**: en cada fase de ML, el sistema debe poder explicar *por qué* un proceso recibe determinado Índice de Oportunidad.
5. **Fail-fast en validación de esquema**: si la API cambia su esquema, el pipeline debe detenerse y reportar el error, nunca continuar silenciosamente con datos corruptos o incompletos.

---

## 10. Estructura del repositorio

```
licitapta/
│
├── data/
│   ├── raw/                 # Datos crudos descargados de la API SODA2, particionados por fecha de descarga (formato Parquet)
│   ├── curated/              # Datos limpios y modelados en esquema en estrella (Parquet)
│   ├── features/             # Feature Store ligero: tablas de features versionadas por fase de ML
│   └── warehouse/            # Archivo(s) DuckDB materializados para consulta analítica rápida
│
├── src/
│   ├── ingestion/            # Módulo de descarga por lotes desde la API SODA2 (SoQL, paginación, reintentos)
│   ├── transform/            # Limpieza, tipado, normalización, deduplicación
│   ├── modeling_data/         # Construcción del esquema en estrella (dimensiones y hechos)
│   ├── features/              # Feature engineering (Fase 2 de ML en adelante)
│   ├── scoring/                # Cálculo del Índice de Oportunidad (heurístico y luego ML)
│   ├── models/                 # Entrenamiento, serialización y evaluación de modelos supervisados/embeddings
│   ├── dashboard/              # Código de la aplicación de visualización
│   └── utils/                  # Utilidades compartidas (logging, configuración, validación de esquema)
│
├── notebooks/
│   ├── 01_exploracion_inicial.ipynb
│   ├── 02_analitica_descriptiva.ipynb
│   ├── 03_feature_engineering.ipynb
│   ├── 04_score_heuristico.ipynb
│   ├── 05_modelo_supervisado.ipynb
│   ├── 06_embeddings.ipynb
│   └── 07_sistema_recomendacion.ipynb
│
├── models/
│   ├── heuristic/             # Definición versionada de reglas y pesos del score heurístico (config, no binarios)
│   ├── supervised/             # Artefactos serializados del modelo supervisado (ej. .pkl / .joblib) + metadata de entrenamiento
│   └── embeddings/             # Índices vectoriales y metadata de embeddings de descripciones de procesos
│
├── docs/
│   ├── PRD.md                  # Este documento
│   ├── arquitectura.md
│   ├── diccionario_datos.md    # Diccionario de datos validado contra la API (generado en Milestone 1)
│   ├── modelo_datos.md
│   ├── flujo_etl.md
│   ├── flujo_ml.md
│   ├── backlog.md
│   ├── historias_usuario.md
│   ├── criterios_aceptacion.md
│   ├── roadmap.md
│   ├── riesgos.md
│   ├── mvp.md
│   └── futuras_versiones.md
│
├── tests/
│   ├── test_ingestion/          # Pruebas del módulo de descarga (mocks de la API)
│   ├── test_transform/          # Pruebas de limpieza y normalización
│   ├── test_modeling_data/       # Pruebas de integridad del esquema en estrella
│   ├── test_scoring/              # Pruebas del cálculo del Índice de Oportunidad
│   └── test_features/             # Pruebas de generación de features
│
├── config/
│   ├── settings.example.yaml    # Configuración de entorno (endpoint, límites de lote, rutas), sin secretos
│   └── logging.yaml
│
├── .env.example                  # Variables de entorno esperadas (ej. SOCRATA_APP_TOKEN), sin valores reales
├── requirements.txt / pyproject.toml
└── README.md
```

### 10.1 Descripción funcional de cada carpeta

- **`data/`**: nunca se versiona en control de código (debe estar en `.gitignore`, salvo pequeñas muestras de prueba). Contiene los datos en las cuatro capas del pipeline.
- **`src/`**: todo el código de producción del pipeline y del producto, organizado por responsabilidad única por módulo.
- **`notebooks/`**: exploración y prototipado; **ningún notebook debe ser la fuente de verdad de lógica de producción** — todo lo validado en notebook debe "graduarse" hacia `src/`.
- **`models/`**: artefactos de modelos entrenados y su configuración versionada, separados del código que los genera.
- **`docs/`**: toda la documentación de especificación del proyecto, incluyendo este PRD y sus documentos derivados (ver sección 24).
- **`tests/`**: pruebas automatizadas por módulo, reflejando la estructura de `src/`.
- **`config/`**: configuración externalizada, sin credenciales embebidas en código.

---

## 11. Pipeline de datos (ETL/ELT)

### 11.1 Diagrama de flujo

```
[API SODA2 SECOP II]
        │  (1) Descarga por lotes vía SoQL + paginación por cursor
        ▼
[Raw Layer — Parquet particionado por fecha_descarga]
        │  (2) Validación de esquema contra diccionario oficial
        │  (3) Limpieza: tipado, normalización de texto, manejo de nulos
        │  (4) Deduplicación por ID del Proceso
        ▼
[Curated Layer — Esquema en estrella, Parquet]
        │  (5) Carga/materialización en DuckDB
        ▼
[DuckDB warehouse — consultas analíticas]
        │  (6) Feature engineering
        ▼
[Feature Store ligero — Parquet versionado por fase de ML]
        │  (7) Entrenamiento / scoring
        ▼
[Modelo / Score] ──► [Dashboard]
```

### 11.2 Etapa 1 — Ingesta (`src/ingestion`)

**Responsabilidad:** obtener el dataset completo (backfill) y soportar cargas incrementales posteriores.

**Diseño:**
- Cliente HTTP con manejo de `X-App-Token`, timeouts configurables y reintentos con backoff exponencial (máximo N reintentos configurables).
- Paginación mediante `$limit` fijo (configurable, valor por defecto sugerido: 50,000 filas) combinado con `$order=:id` y filtro `$where :id > <último_id_procesado>` para paginación estable a gran escala, evitando la degradación de rendimiento asociada a `$offset` en datasets grandes.
- Cada lote descargado se escribe inmediatamente a disco en `data/raw/fecha_descarga=YYYY-MM-DD/lote_NNNN.parquet`, permitiendo reanudar una descarga interrumpida sin perder el progreso ya obtenido.
- Registro (log) estructurado de: número de lote, filas descargadas, tiempo de respuesta, errores.
- Al finalizar la descarga completa, se compara el conteo total de filas descargadas contra `$select=count(*)` de la API, y se reporta cualquier discrepancia.
- Modo incremental: en ejecuciones posteriores, se filtra por `Fecha de Última Publicación` mayor a la última fecha de corte procesada, registrada en un archivo de control (`data/raw/_control/ultima_fecha_corte.json`).

### 11.3 Etapa 2 — Validación de esquema

**Responsabilidad:** garantizar que el pipeline nunca procese silenciosamente un esquema inesperado.

**Diseño:**
- Al inicio de cada ejecución del pipeline, se consulta el endpoint de metadatos de Socrata para el dataset (`columns` del recurso) y se compara contra el diccionario de datos documentado en `docs/diccionario_datos.md`.
- Si se detectan columnas nuevas: se registran como advertencia (no bloqueante) y se agregan al backlog de revisión del diccionario.
- Si se detecta que una columna esperada y utilizada por el pipeline ya no existe: **la ejecución debe detenerse** (fail-fast) y notificar claramente cuál columna falta y en qué módulos se usaba.

### 11.4 Etapa 3 — Limpieza y normalización (`src/transform`)

**Responsabilidad:** transformar los datos crudos en datos analíticamente utilizables.

**Tareas de limpieza documentadas:**
1. **Tipado explícito** de cada columna según su naturaleza real (fechas → datetime, montos → numérico, categóricas → string normalizado).
2. **Normalización de texto**: mayúsculas/minúsculas consistentes en campos categóricos (ej. `Departamento Entidad`, `Modalidad de Contratación`), eliminación de espacios redundantes, estandarización de tildes/encoding.
3. **Manejo de valores "No Definido" / vacíos**: estos valores, observados en el dataset real, deben tratarse explícitamente como nulos semánticos (no como una categoría válida por defecto), documentando su tasa de aparición por columna como métrica de calidad de datos.
4. **Parseo de montos** (ej. `Precio Base`) que en el export crudo pueden incluir símbolos de moneda y separadores de miles — deben convertirse a tipo numérico puro.
5. **Deduplicación** por `ID del Proceso`, conservando el registro con `Fecha de Última Publicación` más reciente en caso de duplicados (dado que un proceso puede tener múltiples snapshots si se descarga en distintas fechas).
6. **Enriquecimiento geográfico controlado**: normalización de nombres de departamento contra la codificación oficial DIVIPOLA del DANE, **únicamente como normalización de texto (no como incorporación de nuevas variables ajenas al dataset)**.

### 11.5 Etapa 4 — Modelo de datos / esquema en estrella (`src/modeling_data`)

Ver especificación completa en sección 12.

### 11.6 Etapa 5 — Materialización en DuckDB

- Las tablas de la Curated Layer (Parquet) se registran como vistas o tablas en un archivo DuckDB (`data/warehouse/licitapta.duckdb`), permitiendo consultas SQL de alto rendimiento tanto desde notebooks como desde el dashboard.
- Se documentan índices/estadísticas recomendadas (DuckDB gestiona la mayoría automáticamente al trabajar sobre Parquet particionado).

### 11.7 Etapa 6 — Feature engineering

Ver detalle en sección 13 (Fase 2 del roadmap de ML).

### 11.8 Consideraciones de rendimiento para 8.4M de filas

- Particionamiento de Parquet por año de publicación del proceso, reduciendo el volumen leído en consultas filtradas por rango temporal.
- Uso de tipos de datos de menor huella posible (ej. categorías como `category`/`dictionary encoding` en Parquet en lugar de strings repetidos).
- Procesamiento por lotes (chunking) en cualquier transformación que no quepa cómodamente en memoria, evitando cargar los 8.4M de filas completas en un DataFrame de pandas de una sola vez; se prioriza el uso de DuckDB para agregaciones grandes en lugar de pandas puro.

---

## 12. Modelo de datos

### 12.1 Enfoque: esquema en estrella

Se adopta un **esquema en estrella (star schema)** clásico de modelado dimensional, con una tabla de hechos centrada en el proceso de contratación y tablas de dimensión para las entidades analíticas recurrentes (entidad contratante, geografía, categoría, modalidad, tiempo).

### 12.2 Tabla de hechos: `fact_proceso_contratacion`

| Columna | Tipo | Origen / Descripción |
|---|---|---|
| `id_proceso` (PK) | string | `ID del Proceso` |
| `id_entidad` (FK) | string | Derivado de `Nit Entidad` |
| `id_categoria` (FK) | string | Derivado de `Código Principal de Categoría` (UNSPSC) |
| `id_modalidad` (FK) | string | Derivado de `Modalidad de Contratación` |
| `id_geografia_entidad` (FK) | string | Derivado de `Departamento Entidad` / `Ciudad Entidad` |
| `id_geografia_ejecucion` (FK) | string | Derivado de `Departamento y Municipio de Ejecución del Contrato` |
| `fecha_publicacion` (FK tiempo) | date | `Fecha de Publicación del Proceso` |
| `precio_base` | decimal | `Precio Base`, tipado y limpio |
| `duracion_valor` | numeric | `Duración` |
| `duracion_unidad` | string | `Unidad de Duración` |
| `proveedores_invitados` | int | `Proveedores Invitados` (cuando aplica) |
| `proveedores_manifestaron_interes` | int | `Proveedores que Manifestaron Interés` |
| `numero_ofertas_recibidas` | int | Proxy principal de competencia (campo de conteo de respuestas/ofertas, confirmado contra diccionario real) |
| `estado_apertura_proceso` | string | `Estado de Apertura del Proceso` |
| `estado_procedimiento` / `adjudicado` | string | Resultado del proceso (uso restringido, ver sección 8.3) |
| `tipo_contrato` | string | `Tipo de Contrato` |
| `subtipo_contrato` | string | `Subtipo de Contrato` |
| `url_proceso` | string | `URLProceso`, para enlace de salida desde el dashboard |
| `fecha_carga` | datetime | Metadato técnico interno: cuándo se cargó este registro al pipeline |

### 12.3 Tablas de dimensión

**`dim_entidad`**
`id_entidad (PK)`, `nombre_entidad`, `nit_entidad`, `orden_entidad` (Nacional/Territorial), `naturaleza_centralizada`, `departamento_entidad`, `ciudad_entidad`

**`dim_categoria`**
`id_categoria (PK)`, `codigo_unspsc`, `descripcion_categoria` (si disponible en el dataset o en tabla de referencia pública de códigos UNSPSC), `nivel_jerarquico_unspsc` (segmento/familia/clase, derivable de la estructura del código)

**`dim_modalidad`**
`id_modalidad (PK)`, `nombre_modalidad`, `justificacion_tipica` (agregada, no por registro)

**`dim_geografia`**
`id_geografia (PK)`, `departamento`, `municipio`, `codigo_divipola` (normalizado contra codificación oficial DANE)

**`dim_tiempo`**
`fecha (PK)`, `anio`, `mes`, `trimestre`, `dia_semana` — tabla de calendario estándar para facilitar agregaciones temporales

### 12.4 Diagrama entidad-relación (conceptual)

```
                     ┌───────────────┐
                     │  dim_tiempo    │
                     └───────┬────────┘
                             │
┌───────────────┐   ┌────────────────────────────┐   ┌───────────────┐
│  dim_entidad    │──│  fact_proceso_contratacion    │──│ dim_categoria  │
└───────────────┘   └────────────────────────────┘   └───────────────┘
                             │              │
                    ┌────────────────┐  ┌────────────────┐
                    │ dim_modalidad    │  │ dim_geografia    │
                    └────────────────┘  └────────────────┘
```

### 12.5 Vistas analíticas derivadas (materializadas en DuckDB)

- `vw_competencia_por_departamento`: promedio y distribución de `numero_ofertas_recibidas` agrupado por departamento.
- `vw_competencia_por_modalidad`: idem, agrupado por modalidad.
- `vw_competencia_por_categoria`: idem, agrupado por categoría UNSPSC (a nivel de segmento y familia).
- `vw_tendencia_temporal_categoria`: conteo de procesos por categoría y por periodo (mes/trimestre), para identificar sectores emergentes.
- `vw_distribucion_presupuesto`: distribución de `precio_base` por categoría/departamento (percentiles, no solo promedio, dado que se esperan distribuciones sesgadas).

---

## 13. Roadmap de Machine Learning por fases

El roadmap de ML de LicitApta está diseñado deliberadamente como una **escalera de complejidad creciente**, donde cada fase es un entregable funcional independiente. Esto responde a tres razones: (1) reduce el riesgo de que el hackathon termine sin nada demostrable si un modelo complejo falla, (2) permite validar la calidad de los datos y las hipótesis de negocio antes de invertir en modelos costosos, y (3) construye la narrativa técnica más creíble frente al jurado: mostrar la evolución de una solución simple y honesta hacia una más sofisticada, con justificación explícita en cada paso.

### Fase 1 — Analítica descriptiva

**Por qué existe esta fase:** antes de construir cualquier modelo, es indispensable entender la forma real de los datos: qué tan sesgada es la distribución de competencia, qué tan completos están los campos clave, y si existen suficientes patrones estructurales como para justificar la inversión en ML. Sin esta fase, cualquier modelo posterior sería una caja negra construida sobre supuestos no verificados.

**Entregable funcional:** notebook `02_analitica_descriptiva.ipynb` + vistas materializadas en DuckDB (sección 12.5) + primera versión del dashboard con estadísticas agregadas (sin ningún modelo).

**Contenido mínimo:**
- Distribución de procesos por departamento, modalidad, categoría, año.
- Distribución de `numero_ofertas_recibidas` (media, mediana, percentiles, proporción de procesos con 0, 1, 2-5, 6+ ofertas).
- Tasa de completitud (% de nulos) por columna clave.
- Identificación de las categorías UNSPSC y departamentos con mayor y menor competencia promedio histórica.

### Fase 2 — Feature Engineering

**Por qué existe esta fase:** los datos crudos no son directamente utilizables como entrada de un modelo o de un score; es necesario transformar variables categóricas de alta cardinalidad (ej. cientos de categorías UNSPSC, docenas de entidades) en representaciones agregadas y comparables, y construir variables derivadas que capturen la "historia" de una categoría o entidad más allá de un único proceso.

**Entregable funcional:** módulo `src/features/` + notebook `03_feature_engineering.ipynb` + tablas en `data/features/`.

**Features candidatas (todas derivadas exclusivamente de columnas confirmadas en el dataset):**
- `competencia_promedio_categoria`: promedio histórico de `numero_ofertas_recibidas` para la categoría UNSPSC del proceso.
- `competencia_promedio_departamento`: idem por departamento.
- `competencia_promedio_modalidad`: idem por modalidad.
- `volumen_historico_categoria`: número de procesos históricos en la misma categoría (proxy de mercado establecido vs. nicho).
- `tendencia_categoria`: variación porcentual del volumen de procesos de la categoría en los últimos N periodos vs. periodos anteriores (proxy de sector emergente).
- `ratio_precio_base_vs_mediana_categoria`: qué tan atípico es el presupuesto del proceso respecto a su categoría.
- `concentracion_entidad`: proporción del total de procesos de una categoría que provienen de una única entidad (proxy de dependencia de un solo comprador).

### Fase 3 — Score heurístico

**Por qué existe esta fase:** antes de entrenar cualquier modelo estadístico, se construye un score basado en reglas explícitas y ponderaciones documentadas sobre las features de la Fase 2. Esto entrega valor inmediato al usuario, es 100% explicable ("este proceso tiene score alto porque históricamente su categoría tiene baja competencia y su modalidad favorece a empresas pequeñas"), y sirve como **baseline** contra el cual se medirá objetivamente si un modelo de ML de la Fase 4 realmente aporta valor incremental.

**Entregable funcional:** módulo `src/scoring/heuristic.py` + configuración versionada de pesos en `models/heuristic/` + notebook `04_score_heuristico.ipynb` + integración en el dashboard (módulo "Índice de Oportunidad").

**Diseño conceptual:** ver sección 14 completa.

### Fase 4 — Modelo supervisado

**Por qué existe esta fase:** una vez validado que las features de la Fase 2 tienen poder explicativo real sobre la competencia observada (validado en la Fase 1 y 3), se formaliza el problema como uno de aprendizaje supervisado: predecir el **nivel esperado de competencia** (regresión sobre `numero_ofertas_recibidas`, o clasificación en bandas: baja/media/alta competencia) de un proceso a partir de sus características conocidas *antes* de que se reciban ofertas (categoría, modalidad, entidad, presupuesto, departamento, duración).

**Entregable funcional:** módulo `src/models/supervised.py` + notebook `05_modelo_supervisado.ipynb` + artefacto serializado en `models/supervised/` + métricas de evaluación documentadas.

**Consideraciones:**
- Modelos candidatos: Gradient Boosting (LightGBM/XGBoost) o Random Forest, por su buen desempeño en datos tabulares heterogéneos y su capacidad de reportar importancia de variables (explicabilidad).
- Validación: split temporal (entrenar con años anteriores, validar con el año más reciente disponible) para simular honestamente el escenario real de predicción sobre procesos futuros, evitando fuga de información temporal.
- El modelo predice **nivel de competencia del proceso**, nunca resultado de adjudicación de una empresa específica (ver restricción ética, sección 8.3).
- El Índice de Oportunidad en esta fase se recalcula combinando la predicción del modelo con las mismas reglas de negocio de la Fase 3, no reemplazándolas ciegamente.

### Fase 5 — Embeddings

**Por qué existe esta fase:** los campos `Nombre del Procedimiento` y `Descripción del Procedimiento` contienen información semántica rica que la clasificación UNSPSC (a menudo genérica o mal etiquetada por las entidades) no captura completamente. Generar embeddings de estos textos permite encontrar procesos **semánticamente similares** más allá de coincidencias exactas de categoría, mejorando tanto la calidad de las features (una "categoría semántica" más fina) como la experiencia de búsqueda del usuario ("procesos parecidos a este que ya conozco").

**Entregable funcional:** módulo `src/models/embeddings.py` + notebook `06_embeddings.ipynb` + índice vectorial en `models/embeddings/`.

**Diseño conceptual:**
- Generación de embeddings sobre `Nombre del Procedimiento` + `Descripción del Procedimiento` concatenados, usando un modelo de embeddings de texto en español (ej. de la familia de modelos multilingües open-source disponibles vía librerías como sentence-transformers; la elección exacta del modelo se documenta en el momento de implementación, evaluando calidad vs. costo computacional para 8.4M de textos, posiblemente aplicando el pipeline solo sobre una muestra representativa o sobre procesos activos/recientes para mantener viable el costo computacional en el contexto del hackathon).
- Almacenamiento en un índice vectorial ligero (ej. basado en librerías como FAISS) para búsqueda de vecinos más cercanos.
- Uso: (a) enriquecer el Feature Store con una "categoría semántica" (cluster de embeddings) adicional a la categoría UNSPSC declarada, (b) alimentar el módulo de búsqueda de "procesos similares" en el dashboard.

### Fase 6 — Sistema de recomendación

**Por qué existe esta fase:** es la culminación natural del roadmap: en lugar de que el usuario busque manualmente por categoría o departamento, el sistema recomienda proactivamente procesos activos con alto Índice de Oportunidad, ajustado al perfil declarado de la empresa (categorías de interés, departamento de operación, rango de presupuesto manejable), usando la similitud de embeddings (Fase 5) y las predicciones de competencia (Fase 4) como señales combinadas.

**Entregable funcional:** módulo `src/models/recommender.py` + notebook `07_sistema_recomendacion.ipynb` + módulo "Top Oportunidades personalizadas" en el dashboard.

**Diseño conceptual:**
- Entrada: perfil simple de empresa (categorías UNSPSC de interés, departamento(s) de operación, rango de presupuesto objetivo) — capturado mediante un formulario simple en el dashboard, sin necesidad de autenticación persistente en el MVP.
- Lógica: filtrar procesos activos que calzan con el perfil declarado, ordenar por Índice de Oportunidad, y opcionalmente reordenar incorporando similitud semántica con procesos que el usuario marque como "de interés" durante la sesión.
- Este sistema es un **recomendador basado en contenido** (content-based filtering), no colaborativo — no se dispone de datos de interacción histórica de usuarios reales del producto, y no se simulan ni inventan.

### 13.1 Resumen de la progresión

| Fase | Complejidad | Pregunta que responde | Depende de |
|---|---|---|---|
| 1. Analítica descriptiva | Ninguna (SQL/estadística básica) | ¿Cómo se ven los datos? | Curated Layer |
| 2. Feature Engineering | Baja | ¿Qué variables derivadas explican la competencia? | Fase 1 |
| 3. Score heurístico | Media (reglas explícitas) | ¿Cómo comunico una oportunidad de forma simple y explicable? | Fase 2 |
| 4. Modelo supervisado | Media-alta (ML clásico) | ¿Puedo predecir mejor el nivel de competencia que las reglas? | Fase 3 (baseline) |
| 5. Embeddings | Alta | ¿Qué procesos son semánticamente similares? | Curated Layer (texto) |
| 6. Sistema de recomendación | Alta (orquestación) | ¿Qué le muestro proactivamente a esta empresa? | Fases 4 y 5 |

---

## 14. Índice de Oportunidad — diseño conceptual

### 14.1 Definición

El **Índice de Oportunidad** es un puntaje normalizado (escala sugerida 0–100) calculado por proceso de contratación activo, que resume qué tan favorables son, según el histórico, las condiciones de acceso de ese proceso para una empresa pequeña o mediana. **No mide la probabilidad de que una empresa específica gane.**

### 14.2 Componentes del score heurístico (Fase 3)

| Componente | Lógica | Dirección |
|---|---|---|
| **Competencia esperada de la categoría** | Basado en `competencia_promedio_categoria` (Fase 2) | A menor competencia histórica, mayor score |
| **Competencia esperada de la modalidad** | Basado en `competencia_promedio_modalidad` | A menor competencia histórica, mayor score |
| **Accesibilidad del presupuesto** | Basado en si `precio_base` está en un rango donde históricamente participan más proveedores pequeños (proxy: procesos de menor precio base relativo dentro de su categoría, evitando extremos que sugieran barreras de escala) | Score más alto en rangos de "punto dulce", no simplemente "a menor presupuesto, mayor score" |
| **Concentración de la entidad** | Basado en `concentracion_entidad` (Fase 2) | A menor concentración histórica en pocos proveedores, mayor score |
| **Tendencia del sector** | Basado en `tendencia_categoria` (Fase 2) | Sectores en crecimiento reciente obtienen un ajuste positivo moderado (más oportunidades futuras esperadas en esa categoría) |

### 14.3 Fórmula conceptual (Fase 3, antes de introducir el modelo de la Fase 4)

```
Índice de Oportunidad = w1 * score_competencia_categoria
                       + w2 * score_competencia_modalidad
                       + w3 * score_accesibilidad_presupuesto
                       + w4 * score_baja_concentracion_entidad
                       + w5 * score_tendencia_sector
```

- Cada `score_*` se normaliza entre 0 y 1 mediante escalamiento por percentiles (para robustez frente a valores atípicos) antes de ponderarse.
- Los pesos `w1..w5` se documentan explícitamente y son configurables (archivo de configuración en `models/heuristic/`), no están hardcodeados en el código — permitiendo ajuste sin redeployar lógica.
- Pesos iniciales sugeridos (a validar con el equipo durante el Milestone 4): mayor peso a competencia de categoría y modalidad (señales más robustas estadísticamente por tener mayor volumen de observaciones históricas), menor peso a tendencia del sector (señal más ruidosa).

### 14.4 Evolución en la Fase 4

En la Fase 4, el componente `score_competencia_categoria/modalidad` puede reemplazarse (o combinarse mediante ensamble simple) por la predicción directa del modelo supervisado de nivel de competencia esperado, manteniendo los demás componentes heurísticos y la misma filosofía de transparencia: el dashboard debe poder mostrar, para cualquier proceso, el desglose de qué componentes contribuyeron a su score final.

### 14.5 Reglas de comunicación del Índice de Oportunidad (obligatorias en UI y copy)

- Siempre acompañado de una etiqueta de categoría cualitativa (ej. "Oportunidad alta / media / baja según histórico") en lugar de presentarse como un número aislado sin contexto.
- Siempre acompañado de un desglose de "por qué" (ver componentes arriba).
- Nunca titulado o descrito como "probabilidad de ganar" en ningún idioma o forma.
- Siempre debe incluir un disclaimer visible: *"Este índice se basa en patrones históricos de SECOP II y no garantiza ni predice el resultado de un proceso específico."*

---

## 15. Especificación del Dashboard

### 15.1 Principios de diseño del dashboard

- Priorizar claridad sobre densidad: cada módulo responde a una pregunta de negocio concreta de la sección 4.4.
- Todo gráfico debe permitir drill-down (departamento → entidad, categoría → subcategoría) cuando sea aplicable.
- Todo número relativo a competencia o presupuesto debe mostrar su base histórica (ej. "basado en 12,340 procesos entre 2021–2026") para transparencia.
- Enlace directo desde cualquier proceso listado hacia `URLProceso` (SECOP II / SECOP Community) para que el usuario pueda profundizar y actuar.

### 15.2 Módulos del dashboard

**1. Top Oportunidades**
Listado de procesos activos ordenados por Índice de Oportunidad, filtrable por departamento, categoría UNSPSC, modalidad y rango de presupuesto. Cada fila muestra: nombre del procedimiento, entidad, departamento, precio base, modalidad, Índice de Oportunidad (con desglose expandible), enlace al proceso original.

**2. Índice de Oportunidad (vista detalle de un proceso)**
Vista de detalle de un único proceso seleccionado, mostrando el desglose completo de los componentes del score (sección 14.2), comparación contra el promedio histórico de su categoría y modalidad, y procesos "similares" (alimentado por Fase 5 si está disponible, o por categoría UNSPSC como fallback en fases tempranas).

**3. Radar de Competencia**
Visualización tipo radar/spider chart comparando, para una categoría o modalidad seleccionada, múltiples dimensiones normalizadas de competencia: número promedio de ofertas, número promedio de proveedores interesados, concentración de entidad, volumen histórico.

**4. Mapa de Calor Colombia**
Mapa coroplético por departamento mostrando una métrica seleccionable por el usuario (volumen de procesos, competencia promedio, presupuesto promedio), permitiendo identificar visualmente regiones de interés.

**5. Distribución por Modalidad**
Gráfico de distribución (ej. boxplot o violin plot) del número de ofertas recibidas, segmentado por modalidad de contratación, para visualizar claramente qué modalidades tienden a atraer menos competidores.

**6. Sectores Emergentes**
Ranking de categorías UNSPSC con mayor crecimiento porcentual en volumen de procesos en los periodos recientes vs. periodos anteriores (alimentado por `tendencia_categoria`).

**7. Tendencias Históricas**
Series de tiempo de volumen de procesos, presupuesto agregado y competencia promedio, con capacidad de filtrar por categoría/departamento/modalidad.

**8. Comparación de Departamentos**
Vista comparativa lado a lado (tabla o gráfico de barras agrupadas) de 2 o más departamentos seleccionados por el usuario, en las dimensiones clave: volumen de procesos, competencia promedio, presupuesto promedio, categorías más frecuentes.

### 15.3 Filtros globales del dashboard

- Rango de fechas (por `fecha_publicacion`)
- Departamento(s)
- Categoría UNSPSC (con jerarquía segmento/familia/clase)
- Modalidad de contratación
- Rango de presupuesto (`precio_base`)

### 15.4 Consideraciones técnicas del dashboard

- El dashboard consulta directamente las vistas materializadas en DuckDB (sección 12.5) y las tablas del Feature Store, evitando recalcular agregaciones pesadas en cada interacción del usuario.
- Cacheo de consultas frecuentes (ej. agregaciones nacionales) para mantener tiempos de respuesta interactivos incluso sobre 8.4M de filas subyacentes.
- El módulo "Top Oportunidades personalizadas" (alimentado por la Fase 6 del roadmap de ML) es un módulo adicional, habilitado solo cuando el sistema de recomendación esté disponible; en fases tempranas el dashboard debe funcionar completamente sin él (degradación elegante).

---

## 16. Fase 2 futura: Índice de Empleabilidad Inteligente — diseño arquitectónico

> **Esta sección es exclusivamente de diseño arquitectónico. No se implementa en el alcance de este PRD ni del hackathon.**

### 16.1 Objetivo de la futura Fase 2

Extender LicitApta más allá de la oportunidad de contratación para PYMES hacia un **índice de empleabilidad territorial**, cruzando la dinámica de contratación pública (que genera demanda de mano de obra indirecta) con datos de empleo del Servicio Público de Empleo y datos socioeconómicos/demográficos del DANE, para identificar regiones donde el crecimiento de la contratación pública podría (o debería) traducirse en mayor generación de empleo formal.

### 16.2 Fuentes de datos adicionales previstas

| Fuente | Tipo de dato esperado | Uso previsto |
|---|---|---|
| Servicio Público de Empleo (datos abiertos) | Vacantes registradas, perfiles ocupacionales demandados, por región | Cruce con categorías UNSPSC de contratación pública para inferir demanda de perfiles laborales asociada |
| DANE (Datos Abiertos) | Indicadores de mercado laboral (ej. tasa de desempleo, ocupación por sector), división político-administrativa (DIVIPOLA) | Normalización geográfica y contexto socioeconómico regional |

### 16.3 Diseño arquitectónico de alto nivel (extensión del pipeline existente)

```
[Pipeline LicitApta existente]                [Nuevas fuentes]
        │                                    ┌────────────────────┐
        │                                    │ API Servicio Público │
        │                                    │ de Empleo             │
        │                                    └──────────┬────────────┘
        │                                                │
        │                                    ┌──────────▼────────────┐
        │                                    │ API DANE (Datos Abiertos) │
        │                                    └──────────┬────────────┘
        │                                                │
        ▼                                                ▼
┌────────────────────────────────────────────────────────────┐
│         Nueva Curated Layer extendida (star schema ampliado)    │
│         + dim_ocupacion, dim_indicador_dane                       │
│         + fact_vacante_empleo                                     │
└───────────────────────┬───────────────────────────────────────┘
                          ▼
              ┌────────────────────────────┐
              │  Módulo de cruce territorial   │
              │  (join por dim_geografia)       │
              └───────────────┬────────────────┘
                              ▼
              ┌────────────────────────────┐
              │  Índice de Empleabilidad       │
              │  Inteligente (nuevo score)      │
              └───────────────┬────────────────┘
                              ▼
                    [Dashboard extendido]
```

### 16.4 Principios de diseño para esta fase futura

- **Reutilización del modelo dimensional existente**: la tabla `dim_geografia` ya construida en la Fase 1 (sección 12.3) se convierte en el punto de integración natural (join key) entre los tres datasets, evitando rediseñar el core del modelo de datos.
- **Aislamiento**: las nuevas fuentes se ingestan mediante nuevos módulos independientes (`src/ingestion/spe.py`, `src/ingestion/dane.py`) sin modificar el pipeline de SECOP II ya construido, preservando el principio de separación de responsabilidades.
- **Mismo enfoque incremental de ML**: se recomienda replicar la filosofía de la sección 13 (descriptiva → features → heurística → modelo) para el nuevo Índice de Empleabilidad, en lugar de saltar directamente a un modelo complejo.
- **No se inventan supuestos causales**: el cruce entre contratación pública y empleo es correlacional y territorial, no se debe presentar como una relación causal validada sin el respectivo análisis estadístico dedicado a esa fase.

---

## 17. Historias de usuario

Formato: `Como <rol>, quiero <capacidad>, para <beneficio>.`

### Épica A — Ingesta y pipeline de datos

- **HU-A1.** Como ingeniero de datos, quiero descargar el dataset completo de SECOP II por lotes desde la API SODA2, para no depender de una descarga manual y poder reproducir la carga en cualquier momento.
- **HU-A2.** Como ingeniero de datos, quiero que el pipeline valide el esquema contra el diccionario oficial antes de procesar, para evitar que cambios en la API rompan silenciosamente el sistema.
- **HU-A3.** Como ingeniero de datos, quiero poder ejecutar cargas incrementales basadas en la fecha de última publicación, para mantener el sistema actualizado sin reprocesar todo el histórico.

### Épica B — Modelo de datos y analítica

- **HU-B1.** Como analista, quiero consultar el histórico de competencia por departamento, categoría y modalidad mediante SQL de alto rendimiento, para fundamentar el diseño del Índice de Oportunidad.
- **HU-B2.** Como analista, quiero conocer la tasa de completitud de cada campo clave, para entender las limitaciones de calidad de datos antes de construir cualquier modelo.

### Épica C — Índice de Oportunidad

- **HU-C1.** Como PYME, quiero ver un Índice de Oportunidad por cada proceso activo, para priorizar en qué procesos invertir tiempo de preparación de propuesta.
- **HU-C2.** Como PYME, quiero entender por qué un proceso recibió determinado Índice de Oportunidad, para confiar en la recomendación y no tratarla como una caja negra.
- **HU-C3.** Como consultor de contratación, quiero comparar el Índice de Oportunidad entre varios procesos similares, para asesorar a mis clientes sobre en cuáles enfocar esfuerzos.

### Épica D — Dashboard

- **HU-D1.** Como PYME, quiero filtrar oportunidades por mi departamento y categoría de interés, para no revisar procesos irrelevantes para mi negocio.
- **HU-D2.** Como cámara de comercio, quiero un mapa de calor por departamento, para identificar regiones de interés para mis afiliados.
- **HU-D3.** Como consultor, quiero comparar dos o más departamentos lado a lado, para fundamentar decisiones de expansión geográfica de mis clientes.
- **HU-D4.** Como cualquier usuario, quiero acceder al proceso original en SECOP II desde el dashboard con un clic, para poder actuar directamente sobre la oportunidad identificada.

### Épica E — Modelo supervisado y recomendación (fases avanzadas)

- **HU-E1.** Como PYME, quiero recibir una lista de oportunidades activas ajustadas a mi perfil declarado (categorías de interés, departamento, presupuesto manejable), para reducir el tiempo de búsqueda manual.
- **HU-E2.** Como PYME, quiero ver procesos "similares" a uno que me interesa, para descubrir oportunidades que no habría encontrado buscando solo por categoría exacta.

---

## 18. Criterios de aceptación

Formato Gherkin simplificado (Dado / Cuando / Entonces) para las historias de usuario más críticas.

**HU-A1 — Descarga por lotes**
- Dado que el pipeline de ingesta se ejecuta desde cero, Cuando finaliza la descarga completa, Entonces el número total de filas en `data/raw/` debe coincidir (±0.1% de tolerancia por concurrencia de actualizaciones) con el conteo reportado por `$select=count(*)` de la API en el momento de inicio de la ejecución.
- Dado que la descarga se interrumpe a la mitad, Cuando se reejecuta el pipeline, Entonces debe reanudar desde el último lote confirmado sin duplicar registros.

**HU-A2 — Validación de esquema**
- Dado que una columna esperada por el pipeline ya no existe en la respuesta de la API, Cuando se ejecuta la validación de esquema, Entonces el pipeline debe detenerse con un mensaje de error explícito indicando la columna faltante y los módulos afectados.

**HU-C1 / HU-C2 — Índice de Oportunidad**
- Dado un proceso activo con datos completos en sus campos clave, Cuando se calcula su Índice de Oportunidad, Entonces el dashboard debe mostrar el score junto con su categoría cualitativa y el desglose de al menos los 5 componentes definidos en la sección 14.2.
- Dado cualquier texto generado por el sistema alrededor del Índice de Oportunidad, Cuando se revisa el copy, Entonces no debe contener frases que sugieran una probabilidad de victoria de una empresa específica (validación manual de QA de contenido obligatoria antes de cada entrega).

**HU-D1 — Filtros del dashboard**
- Dado que el usuario aplica un filtro de departamento y categoría, Cuando se actualiza el módulo "Top Oportunidades", Entonces solo deben mostrarse procesos que cumplan ambos filtros simultáneamente, y el tiempo de respuesta debe ser perceptiblemente interactivo (objetivo: por debajo de 3 segundos sobre el volumen completo materializado).

**HU-D4 — Enlace al proceso original**
- Dado cualquier proceso listado en el dashboard, Cuando el usuario hace clic en el enlace asociado, Entonces debe abrirse la URL exacta contenida en el campo `URLProceso` del registro correspondiente.

**HU-A2 / Restricción 8.1 — No invención de columnas**
- Dado cualquier módulo del sistema (ingesta, features, scoring, dashboard), Cuando se revisa el código fuente, Entonces toda columna referenciada debe estar documentada en `docs/diccionario_datos.md` con su origen confirmado en la API.

---

## 19. Backlog de producto

Priorización sugerida (no estimación de tiempo, ver roadmap en sección 20 para eso):

### Prioridad P0 (bloqueante para cualquier demo)
- Módulo de ingesta por lotes funcional.
- Validación de esquema y generación del diccionario de datos real.
- Curated Layer con esquema en estrella.
- Materialización en DuckDB.
- Vistas analíticas de la sección 12.5.
- Dashboard mínimo con al menos: Top Oportunidades (basado en score heurístico), Mapa de Calor, Distribución por Modalidad.
- Score heurístico (Fase 3 de ML) funcional y documentado.

### Prioridad P1 (fortalece significativamente la demo)
- Módulos restantes del dashboard (Radar de Competencia, Sectores Emergentes, Tendencias Históricas, Comparación de Departamentos).
- Modelo supervisado (Fase 4) con métricas de evaluación documentadas y comparación explícita contra el baseline heurístico.
- Desglose interactivo del Índice de Oportunidad en la vista de detalle de proceso.

### Prioridad P2 (deseable si el tiempo lo permite)
- Embeddings de descripciones de procesos (Fase 5) y módulo de "procesos similares".
- Sistema de recomendación por perfil de empresa (Fase 6).
- Carga incremental automatizada (más allá de la carga inicial completa).

### Prioridad P3 (documentado, no implementado en este ciclo)
- Diseño arquitectónico de la Fase 2 (empleabilidad, DANE, Servicio Público de Empleo) — **solo diseño, según alcance de este PRD**.

---

## 20. Roadmap por milestones

Cada milestone está diseñado para ser **independiente y terminar en un entregable funcional**, de modo que el proyecto sea demostrable en cualquier punto de corte.

### Milestone 1 — Fundación de datos
**Entregable funcional:** diccionario de datos validado (`docs/diccionario_datos.md`) + módulo de ingesta funcional descargando una muestra representativa + Raw Layer poblada.
**Incluye:** conexión a la API SODA2, validación de esquema, primer lote de datos en Parquet, logging y control de integridad.

### Milestone 2 — Pipeline completo y modelo de datos
**Entregable funcional:** descarga completa (o de un subconjunto representativo suficientemente grande si el tiempo del hackathon no permite los 8.4M completos) + Curated Layer con esquema en estrella + base DuckDB consultable.
**Incluye:** limpieza, normalización, deduplicación, construcción de dimensiones y hechos, vistas analíticas.

### Milestone 3 — Analítica descriptiva y primer dashboard
**Entregable funcional:** notebook de analítica descriptiva completo + dashboard con módulos de exploración básica (Mapa de Calor, Distribución por Modalidad, Tendencias Históricas) sin ningún score todavía.
**Incluye:** Fase 1 del roadmap de ML.

### Milestone 4 — Feature Engineering y Score Heurístico
**Entregable funcional:** Feature Store poblado + Índice de Oportunidad heurístico funcional, integrado al módulo "Top Oportunidades" del dashboard con su desglose explicable.
**Incluye:** Fases 2 y 3 del roadmap de ML.

### Milestone 5 — Modelo supervisado
**Entregable funcional:** modelo entrenado y evaluado + comparación documentada contra el baseline heurístico + Índice de Oportunidad actualizado con el componente de modelo.
**Incluye:** Fase 4 del roadmap de ML.

### Milestone 6 — Embeddings y recomendación (extendido)
**Entregable funcional:** módulo de búsqueda de procesos similares + recomendador por perfil de empresa integrado al dashboard.
**Incluye:** Fases 5 y 6 del roadmap de ML.

### Milestone 7 — Documentación final y empaquetado para el concurso
**Entregable funcional:** todos los documentos de la sección 24 finalizados, dashboard pulido, narrativa de presentación (pitch) alineada con los criterios del concurso (sección 2.2), diseño arquitectónico de la Fase 2 documentado (sección 16).

---

## 21. Métricas y KPIs

### 21.1 KPIs de producto

- Número de módulos del dashboard completamente funcionales sobre el total diseñado (8).
- Cobertura de las preguntas de negocio de la sección 4.4 (cuántas de las 7 preguntas están respondidas con evidencia visible en el dashboard).
- Claridad percibida del Índice de Oportunidad (validación cualitativa: capacidad de un usuario no técnico de explicar en sus propias palabras qué significa el score, tras ver el desglose).

### 21.2 KPIs técnicos (pipeline)

- % de filas descargadas exitosamente vs. conteo total reportado por la API (objetivo: ≥99.5%).
- Tiempo total de ejecución del pipeline completo de ingesta (medido y documentado, no hay un objetivo arbitrario dado que depende del volumen final procesado en el tiempo del hackathon).
- Tasa de completitud (no nulos) de los campos clave usados en el scoring, documentada por campo.
- Número de discrepancias de esquema detectadas y resueltas durante el desarrollo.

### 21.3 KPIs del modelo (a partir de la Fase 4)

- Métrica de error del modelo supervisado sobre el conjunto de validación temporal (ej. MAE o RMSE si se plantea como regresión sobre `numero_ofertas_recibidas`; F1 macro si se plantea como clasificación en bandas de competencia).
- Mejora relativa del modelo supervisado frente al baseline heurístico (Fase 3), medida sobre el mismo conjunto de validación.
- Importancia de variables (feature importance) documentada, para sostener la explicabilidad del sistema.

### 21.4 KPIs del pipeline / infraestructura

- Tiempo de respuesta de las consultas del dashboard sobre el volumen completo materializado (objetivo orientativo: <3 segundos para agregaciones filtradas).
- Tamaño en disco de la Curated Layer vs. Raw Layer (para documentar la eficiencia de la compresión Parquet lograda).

---

## 22. Riesgos, limitaciones y sesgos

### 22.1 Sesgos de los datos

- **Sesgo de subregistro de competencia real**: el campo utilizado como proxy de competencia (conteo de ofertas/respuestas) puede no capturar completamente el número real de interesados en procesos con dinámicas particulares (ej. procesos con proveedor único de facto por especialización técnica), lo que puede sesgar el Índice de Oportunidad hacia categorías que en realidad son monopólicas de facto, no simplemente "poco competidas por accesibilidad".
- **Sesgo de las entidades grandes/recurrentes**: entidades con mayor volumen histórico de procesos dominan estadísticamente los promedios agregados, pudiendo enmascarar patrones relevantes de entidades pequeñas con menor volumen de datos.
- **Sesgo geográfico de cobertura**: departamentos con menor actividad contractual histórica tendrán muestras estadísticamente menos robustas, y cualquier score o modelo entrenado sobre ellos debe comunicar explícitamente ese menor nivel de confianza (ej. mostrando el tamaño de muestra junto al score).
- **Sesgo temporal / cambios normativos**: cambios en la normativa de contratación pública colombiana a lo largo del periodo cubierto por el dataset pueden alterar estructuralmente los patrones de competencia (ej. cambios en umbrales de mínima cuantía), por lo que comparar periodos muy distantes en el tiempo sin ese contexto puede llevar a conclusiones erróneas.

### 22.2 Limitaciones de calidad de datos

- Presencia observada de valores "No Definido" / vacíos en campos relevantes, que deben tratarse explícitamente como nulos y no como una categoría informativa por defecto (ver sección 11.4).
- Posibles inconsistencias de escritura en campos de texto libre (nombres de entidades, descripciones), especialmente relevantes para la fase de embeddings.
- El dataset reporta procesos, no necesariamente contratos finalmente ejecutados; la relación entre "proceso publicado" y "contrato ejecutado" no debe asumirse como 1:1 sin verificación contra los campos de estado/adjudicación.
- Posible doble conteo o inconsistencias si un mismo proceso se modifica y republica (adendas), requiriendo la lógica de deduplicación explícita de la sección 11.4.

### 22.3 Limitaciones del modelo

- El modelo supervisado (Fase 4) predice **niveles agregados de competencia esperada**, no resultados individuales; su error debe comunicarse siempre junto con la predicción (ej. mediante intervalos o bandas, no un número puntual sin contexto de incertidumbre).
- Los embeddings (Fase 5) dependen de la calidad y especificidad del texto ingresado por cada entidad al momento de publicar el proceso, que varía enormemente en calidad entre entidades.
- El sistema de recomendación (Fase 6) es content-based y no tiene retroalimentación real de usuarios en el MVP; su calidad debe evaluarse cualitativamente, no con métricas de recomendación que requieren datos de interacción real (ej. no se puede calcular NDCG sin clics reales).

### 22.4 Costos computacionales

- La generación de embeddings sobre el texto de 8.4M de procesos es la etapa de mayor costo computacional del roadmap; se documenta explícitamente la opción de aplicar esta fase sobre un subconjunto (ej. procesos activos + una muestra representativa del histórico) si el tiempo/recursos del hackathon no permiten procesar el dataset completo, dejando el procesamiento completo como una tarea de escalamiento documentada para producción.
- El entrenamiento del modelo supervisado (Fase 4) sobre el volumen completo debe evaluarse en términos de tiempo de entrenamiento vs. tiempo disponible; se recomienda comenzar con un subconjunto para iteración rápida y escalar al dataset completo solo en la etapa final de validación.

### 22.5 Riesgo de mal uso o mala interpretación del producto

- Riesgo de que un usuario interprete el Índice de Oportunidad como garantía de éxito, a pesar de las reglas de comunicación de la sección 14.5 — mitigado mediante disclaimers visibles y lenguaje cuidadosamente revisado en todo el producto.
- Riesgo de que el sistema, al recomendar sistemáticamente procesos con baja competencia histórica, termine concentrando artificialmente la atención de nuevas PYMES en las mismas categorías/departamentos "fáciles", generando el mismo problema de saturación que busca evitar — riesgo documentado para monitoreo futuro en una eventual Fase 2 de producto (fuera de alcance del MVP, se deja como nota para futuras versiones, sección 26.2).

---

## 23. Seguridad, privacidad y ética de datos

- Todos los datos utilizados son de naturaleza pública y abierta (SECOP II es información pública por mandato legal de transparencia en contratación estatal); no se procesan datos personales sensibles.
- No se realiza ningún tipo de perfilamiento de personas naturales identificadas individualmente más allá de lo ya publicado oficialmente en el propio dataset (ej. nombre del representante legal cuando el dataset lo expone públicamente); LicitApta no agrega, cruza ni enriquece esos campos con ninguna otra fuente.
- El uso del histórico de adjudicación (`Adjudicado` / `Estado del Procedimiento`) se limita estrictamente a estadística agregada de nivel de competencia por categoría/modalidad/departamento — nunca a la construcción de un "historial de rendimiento" o "reputación" de un proveedor específico, lo cual está explícitamente fuera de alcance y sería éticamente problemático (ver restricción 8.3).
- Cualquier extensión futura del producto que involucre datos de empleo individual (Fase 2, sección 16) deberá evaluarse contra la normativa de protección de datos personales vigente en Colombia (Ley 1581 de 2012 y su reglamentación) antes de su implementación — nota de diseño, no aplicable al alcance actual dado que esa fase no se implementa.

---

## 24. Entregables del proyecto

Todos los siguientes documentos deben existir en `docs/` al finalizar el proyecto, como especificación (no como código):

1. **PRD** — este documento (`docs/PRD.md`).
2. **Arquitectura** (`docs/arquitectura.md`) — expansión de la sección 9, con diagramas actualizados si la implementación real diverge del diseño inicial.
3. **Data Pipeline** (`docs/flujo_etl.md`) — expansión de la sección 11.
4. **Modelo de Datos** (`docs/modelo_datos.md`) — expansión de la sección 12, incluyendo el diccionario de datos validado.
5. **Flujo ML** (`docs/flujo_ml.md`) — expansión de la sección 13, documentando resultados reales de cada fase (no solo el diseño).
6. **Backlog** (`docs/backlog.md`) — expansión de la sección 19, actualizado con estado real de avance.
7. **Historias de Usuario** (`docs/historias_usuario.md`) — expansión de la sección 17.
8. **Criterios de Aceptación** (`docs/criterios_aceptacion.md`) — expansión de la sección 18.
9. **Roadmap** (`docs/roadmap.md`) — expansión de la sección 20, con fechas/estado real si aplica.
10. **Riesgos** (`docs/riesgos.md`) — expansión de la sección 22.
11. **MVP** (`docs/mvp.md`) — expansión de la sección 6.1.
12. **Futuras versiones** (`docs/futuras_versiones.md`) — expansión de la sección 16 y del backlog P3.

---

## 25. Glosario

- **SECOP II**: Sistema Electrónico de Contratación Pública, versión II, plataforma transaccional de Colombia Compra Eficiente.
- **SODA2**: Socrata Open Data API, versión 2 — protocolo estándar de acceso a datasets publicados en portales basados en Socrata (como datos.gov.co).
- **SoQL**: Socrata Query Language, lenguaje de consulta similar a SQL usado para filtrar, ordenar y agregar datos vía la API SODA2.
- **UNSPSC**: United Nations Standard Products and Services Code, sistema de clasificación de bienes y servicios usado para categorizar los procesos de contratación.
- **DIVIPOLA**: División Político-Administrativa de Colombia, codificación oficial del DANE para departamentos y municipios.
- **Esquema en estrella (star schema)**: patrón de modelado dimensional con una tabla de hechos central rodeada de tablas de dimensión.
- **Feature Store**: repositorio organizado de variables (features) derivadas, listas para ser consumidas por modelos de Machine Learning.
- **Índice de Oportunidad**: score central de LicitApta que mide la accesibilidad relativa histórica de un proceso de contratación, no la probabilidad de victoria de una empresa.
- **Backfill**: proceso de carga histórica completa de un dataset, en contraste con cargas incrementales.
- **Content-based filtering**: técnica de recomendación basada en las características del contenido (en este caso, del proceso de contratación) y del perfil declarado del usuario, sin depender de datos de interacción colectiva de otros usuarios.

---

## 26. Anexos

### 26.1 Preguntas de negocio → módulo del dashboard (trazabilidad)

| Pregunta de negocio (sección 4.4) | Módulo del dashboard que la responde |
|---|---|
| ¿Dónde hay menos competencia? | Mapa de Calor Colombia, Comparación de Departamentos |
| ¿Qué sectores tienen mayor crecimiento? | Sectores Emergentes |
| ¿Qué departamentos presentan oportunidades? | Mapa de Calor Colombia, Top Oportunidades |
| ¿Qué presupuesto es el más frecuente? | Tendencias Históricas, vista detalle del Índice de Oportunidad |
| ¿Cuántos competidores suele haber? | Radar de Competencia, Distribución por Modalidad |
| ¿Qué modalidades generan menos competencia? | Distribución por Modalidad |
| ¿Qué categorías UNSPSC presentan mejores oportunidades? | Top Oportunidades, Radar de Competencia |

### 26.2 Notas para futuras versiones (más allá de la Fase 2 de empleabilidad)

- Autenticación de usuarios y perfiles persistentes de empresa (para que el sistema de recomendación de la Fase 6 no dependa de una sesión única).
- Alertas automáticas (ej. notificación cuando se publica un nuevo proceso de alto Índice de Oportunidad en las categorías de interés declaradas por el usuario).
- Monitoreo del riesgo de concentración descrito en la sección 22.5, con posible introducción de un componente de "diversidad de recomendación" en el sistema de recomendación.
- Evaluación de migración del dashboard hacia una arquitectura de backend API + frontend separado, si el producto evoluciona hacia un despliegue comercial multiusuario con requisitos de escalabilidad concurrente.
- Evaluación de migración del Feature Store ligero hacia una solución gestionada (ej. Feast) si el volumen de features y la necesidad de servir en tiempo real crece más allá del contexto de este proyecto.

### 26.3 Nota final sobre el uso de este PRD con Cursor AI

Este documento está diseñado para ser la única fuente de verdad durante la implementación incremental en Cursor IDE. Se recomienda a quien lo use como prompt maestro:

1. Implementar en el orden exacto de los Milestones (sección 20), sin saltar etapas del roadmap de ML (sección 13), dado que cada fase depende explícitamente de la validación de la anterior.
2. Ante cualquier ambigüedad sobre un nombre de columna real, **detenerse y validar contra el diccionario de datos generado en el Milestone 1**, nunca asumir o inventar un nombre de columna razonable "por analogía".
3. Mantener siempre la separación de capas descrita en la sección 9.3 y la estructura de repositorio de la sección 10, incluso durante prototipado rápido en notebooks — todo lo validado en notebook debe migrarse a `src/` antes de considerarse parte del sistema.

---

*Fin del documento — LicitApta PRD v1.0*
