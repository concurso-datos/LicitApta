# Diccionario de Datos — SECOP II (p6dx-8zbt)

> Generado automáticamente por el módulo de ingesta de LicitApta (Milestone 1). **No editar a mano**: regenerar con `licitapta-ingest generar-diccionario`.

- **Dataset:** SECOP II - Procesos de Contratación
- **Identificador Socrata:** `p6dx-8zbt`
- **Columnas reportadas por la API:** 59
- **Total de registros (count(*)):** 8,815,647
- **Última actualización de filas en origen:** 2026-07-12 18:46 UTC
- **Diccionario generado:** 2026-07-13 04:59 UTC

## Estado de validación de esquema

- **Estado:** OK ✅
- **Requeridas ausentes:** ninguna
- **Opcionales ausentes:** ninguna
- **Columnas nuevas (no esperadas):** ['categorias_adicionales', 'ciudad_de_la_unidad_de', 'ciudad_proveedor', 'codigo_entidad', 'codigoproveedor', 'departamento_proveedor', 'estado_resumen', 'fecha_adjudicacion', 'fecha_de_publicacion', 'fecha_de_publicacion_fase', 'fecha_de_publicacion_fase_1', 'fecha_de_publicacion_fase_2', 'fecha_de_publicacion_fase_3', 'id_adjudicacion', 'id_del_portafolio', 'id_estado_del_procedimiento', 'nit_del_proveedor_adjudicado', 'nombre_de_la_unidad_de', 'nombre_del_adjudicador', 'nombre_del_proveedor', 'numero_de_lotes', 'ppi', 'proveedores_con_invitacion', 'respuestas_externas', 'valor_total_adjudicacion', 'visualizaciones_del']

## Columnas del dataset

| # | field_name (API) | Nombre visible | Tipo | ¿Requerida por pipeline? | Notas |
|---|---|---|---|---|---|
| 1 | `adjudicado` | Adjudicado | text | Opcional | Determina si el proceso fue adjudicado |
| 2 | `categorias_adicionales` | Categorias Adicionales | text | No usada | Identificador de las categorías UNSPSC adicionales, incluidas en el producto o servicio adquirido en proceso de compra |
| 3 | `ciudad_de_la_unidad_de` | Ciudad de la Unidad de Contratación | text | No usada | Cuidad en la que aparece registrada la unidad de contratación de la Entidad |
| 4 | `ciudad_entidad` | Ciudad Entidad | text | Sí | Ciudad en la cual está registrada la entidad |
| 5 | `ciudad_proveedor` | Ciudad Proveedor | text | No usada | Ciudad en la que está registrado el proveedor adjudicado |
| 6 | `codigo_entidad` | Codigo Entidad | number | No usada | Código de la entidad en la plataforma SECOPII |
| 7 | `codigo_pci` | Entidad Centralizada | text | Opcional | DISCREPANCIA PRD: el nombre visible es 'Entidad Centralizada' pero el field_name real es 'codigo_pci'. Validar semántica antes de usar en M2. |
| 8 | `codigo_principal_de_categoria` | Codigo Principal de Categoria | text | Sí | Codigo UNSPSC de la categoría principal del producto o servicio adquirido en proceso de compra |
| 9 | `codigoproveedor` | CodigoProveedor | text | No usada | Código, en la plataforma, del proveedor adjudicado |
| 10 | `conteo_de_respuestas_a_ofertas` | Conteo de Respuestas a Ofertas | number | Sí | Proxy primario de competencia (Variable objetivo, PRD 12.2). |
| 11 | `departamento_entidad` | Departamento Entidad | text | Sí | Departamento en el cual está registrada la entidad |
| 12 | `departamento_proveedor` | Departamento Proveedor | text | No usada | Departamento en el que está registrado el proveedor adjudicado |
| 13 | `descripci_n_del_procedimiento` | Descripción del Procedimiento | text | Sí | Primera definición de las características principales del proceso |
| 14 | `duracion` | Duracion | number | Opcional | Valor de la Duración estimada del proceso de compra pública |
| 15 | `entidad` | Entidad | text | Sí | Nombre de la Entidad que publica el proceso de compra pública |
| 16 | `estado_de_apertura_del_proceso` | Estado de Apertura del Proceso | text | Sí | Estado actual de Apertura de información del proceso |
| 17 | `estado_del_procedimiento` | Estado del Procedimiento | text | Sí | Estado actual de desarrollo del procedimiento de compra pública |
| 18 | `estado_resumen` | Estado Resumen | text | No usada | Resumen del estado del proceso de compra pública |
| 19 | `fase` | Fase | text | Sí | Fase en la que actualmente se encuentra el proceso |
| 20 | `fecha_adjudicacion` | Fecha Adjudicacion | calendar_date | No usada | Fecha en la que se hizo la adjudicación del proceso para el proveedor seleccionado |
| 21 | `fecha_de_apertura_de_respuesta` | Fecha de Apertura de Respuesta | calendar_date | Opcional | Fecha Estimada para la Apertura de las respuestas |
| 22 | `fecha_de_apertura_efectiva` | Fecha de Apertura Efectiva | calendar_date | Opcional | Fecha Real para la Apertura de las respuestas |
| 23 | `fecha_de_publicacion` | Fecha de Publicacion (Manifestacion de Interes) | calendar_date | No usada | Fecha de publicación, dentro del proceso, de la fase de Manifestación de Interés |
| 24 | `fecha_de_publicacion_del` | Fecha de Publicacion del Proceso | calendar_date | Sí | Fecha de la publicación inicial del proceso de compra |
| 25 | `fecha_de_publicacion_fase` | Fecha de Publicacion (Fase Planeacion Precalificacion) | calendar_date | No usada | Fecha de publicación, dentro del proceso, de la fase de Planeación en Precalificación |
| 26 | `fecha_de_publicacion_fase_1` | Fecha de Publicacion (Fase Seleccion Precalificacion) | calendar_date | No usada | Fecha de publicación, dentro del proceso, de la fase de Selección en Precalificación |
| 27 | `fecha_de_publicacion_fase_2` | Fecha de Publicacion (Fase Borrador) | calendar_date | No usada | Fecha de publicación, dentro del proceso, de la fase Borrador |
| 28 | `fecha_de_publicacion_fase_3` | Fecha de Publicacion (Fase Seleccion) | calendar_date | No usada | Fecha de publicación, dentro del proceso, de la fase Selección |
| 29 | `fecha_de_recepcion_de` | Fecha de Recepcion de Respuestas | calendar_date | Opcional | Fecha asignada para la recepción de respuestas por parte de los proveedores, dentro del proceso de compra |
| 30 | `fecha_de_ultima_publicaci` | Fecha de Ultima Publicación | calendar_date | Sí | Usado para deduplicación (IC-04) y cargas incrementales (R-06). |
| 31 | `id_adjudicacion` | ID Adjudicacion | text | No usada | Identificador de la adjudicación |
| 32 | `id_del_portafolio` | ID del Portafolio | text | No usada | Identificador del Portafolio al cual corresponde el proceso de compra |
| 33 | `id_del_proceso` | ID del Proceso | text | Sí | Identificador Único del Proceso, valor generado por la plataforma |
| 34 | `id_estado_del_procedimiento` | ID Estado del Procedimiento | number | No usada | Identificador del Estado del procedimiento |
| 35 | `justificaci_n_modalidad_de` | Justificación Modalidad de Contratación | text | Opcional | En caso de requerirse, Justificación para la modalidad de selección elegida para el proceso de compra |
| 36 | `modalidad_de_contratacion` | Modalidad de Contratacion | text | Sí | Modalidad de selección bajo la cual se desarrolla el proceso de Compra |
| 37 | `nit_del_proveedor_adjudicado` | NIT del Proveedor Adjudicado | text | No usada | NIT del Proveedor Adjudicado |
| 38 | `nit_entidad` | Nit Entidad | text | Sí | NIT de la Entidad que publicó el proceso |
| 39 | `nombre_de_la_unidad_de` | Nombre de la Unidad de Contratación | text | No usada | Nombre de la unidad de contratación de la Entidad |
| 40 | `nombre_del_adjudicador` | Nombre del Adjudicador | text | No usada | Nombre del Usuario que ejecutó la accion de adjudicación |
| 41 | `nombre_del_procedimiento` | Nombre del Procedimiento | text | Sí | Nombre dado al proceso de compra por la Entidad |
| 42 | `nombre_del_proveedor` | Nombre del Proveedor Adjudicado | text | No usada | Nombre del Proveedor Adjudicado |
| 43 | `numero_de_lotes` | Numero de Lotes | number | No usada | Número de lotes de articulos solicitados dentro del proceso |
| 44 | `ordenentidad` | OrdenEntidad | text | Opcional | Orden de la Entidad (Nacional, Regional) |
| 45 | `ppi` | PCI | text | No usada | Codigo de Unidad - Sub Unidad Contratación |
| 46 | `precio_base` | Precio Base | number | Sí | Precio Base, proyectado, del proceso de Compra |
| 47 | `proveedores_con_invitacion` | Proveedores con Invitacion Directa | number | No usada | Proveedores con Invitación a participar hecha de forma directa |
| 48 | `proveedores_invitados` | Proveedores Invitados | number | Opcional | Número de Proveedores invitados a participar del proceso, en total |
| 49 | `proveedores_que_manifestaron` | Proveedores que Manifestaron Interes | number | Sí | Proveedores que Manifestaron Interés en el proceso a través de la plataforma |
| 50 | `proveedores_unicos_con` | Proveedores Unicos con Respuestas | number | Opcional | DISCREPANCIA PRD: el PRD lo llamó 'Proveedores Únicos que Manifestaron Interés'; el campo real es 'Proveedores Unicos con Respuestas' (semántica distinta: respuestas, no manifestaciones de interés). |
| 51 | `referencia_del_proceso` | Referencia del Proceso | text | Opcional | Identificador del Proceso, valor generado por la Entidad |
| 52 | `respuestas_al_procedimiento` | Respuestas al Procedimiento | number | Sí | Respuestas hechas al procedimiento, tanto de proveedores como de la misma entidad |
| 53 | `respuestas_externas` | Respuestas Externas | number | No usada | Número de Respuestas hechas por entes externos |
| 54 | `subtipo_de_contrato` | Subtipo de Contrato | text | Opcional | Subtipo de Contrato definido para el proceso de compra |
| 55 | `tipo_de_contrato` | Tipo de Contrato | text | Opcional | Tipo de Contrato definido para el proceso de compra |
| 56 | `unidad_de_duracion` | Unidad de Duracion | text | Opcional | Unidad que aplica a la Duración estimada del proceso de compra pública |
| 57 | `urlproceso` | URLProceso | url | Sí | URL, en la plataforma, en la que se puede consultar el proceso de compra |
| 58 | `valor_total_adjudicacion` | Valor Total Adjudicacion | number | No usada | Valor total Adjudicado |
| 59 | `visualizaciones_del` | Visualizaciones del Procedimiento | number | No usada | Número de Visualizaciones hechas a través de la herramienta, del Proceso de Compra |

## Proxies de competencia (orden de preferencia)

1. `conteo_de_respuestas_a_ofertas` — presente
1. `respuestas_al_procedimiento` — presente
1. `proveedores_que_manifestaron` — presente
1. `proveedores_invitados` — presente

## Campos críticos para el scoring (completitud reportada en cada ingesta)

- `id_del_proceso` — presente
- `conteo_de_respuestas_a_ofertas` — presente
- `respuestas_al_procedimiento` — presente
- `proveedores_que_manifestaron` — presente
- `precio_base` — presente
- `modalidad_de_contratacion` — presente
- `codigo_principal_de_categoria` — presente
- `departamento_entidad` — presente
- `fecha_de_publicacion_del` — presente
- `fecha_de_ultima_publicaci` — presente

## Discrepancias detectadas contra los supuestos del PRD

Estas diferencias entre los nombres asumidos en el PRD (sección 7.2) y los campos reales de la API deben tenerse en cuenta al construir el modelo de datos (Milestone 2). Se documentan aquí por la regla de oro (no inventar columnas):

| Supuesto del PRD | Realidad en la API | Impacto |
|---|---|---|
| "Departamento y Municipio de Ejecución del Contrato" | **No existe** ese campo. Los más cercanos son `departamento_proveedor` / `ciudad_proveedor` (geografía del proveedor adjudicado, no de ejecución) | La dimensión `id_geografia_ejecucion` del star schema (PRD 12.2) **no puede construirse como se diseñó**; revisar en M2 |
| "Proveedores Únicos que Manifestaron Interés" | Campo real: `proveedores_unicos_con` = "Proveedores Unicos con Respuestas" | Semántica distinta (respuestas, no manifestaciones de interés) |
| "Entidad Centralizada" | Nombre visible correcto, pero `field_name` = `codigo_pci` | Validar semántica del campo antes de usarlo como segmentación |
