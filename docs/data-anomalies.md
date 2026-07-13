# Anomalías y Propuesta de Reglas de Limpieza — M2

> Generado automáticamente — Milestone 1.5.
> **Solo se proponen reglas; no se implementa ninguna en este milestone.**
> Cada regla está justificada con evidencia cuantitativa de este perfil.

## Clasificación de problemas detectados

| Severidad | Criterio |
|---|---|
| 🔴 Crítico | Afecta directamente la clave primaria o el cálculo del Índice de Oportunidad |
| 🟠 Alto | Introduce sesgo significativo o impide modelar variables clave |
| 🟡 Medio | Reduce calidad de análisis pero no invalida el sistema |
| 🟢 Bajo | Estético o menor; puede quedar para versiones posteriores |

## Tabla de anomalías detectadas

| ID | Severidad | Descripción |
|---|---|---|
| A01 | 🟠 Alto | Duplicados por id_del_proceso: 86 filas redundantes (1.7%) |
| A02_subtipo_de_cont | 🟡 Medio | `subtipo_de_contrato`: 100.0% nulos semánticos |
| A02_fecha_de_public | 🟡 Medio | `fecha_de_publicacion`: 99.1% nulos semánticos |
| A02_fecha_de_public | 🟡 Medio | `fecha_de_publicacion_fase_2`: 98.0% nulos semánticos |
| A02_nit_del_proveed | 🟡 Medio | `nit_del_proveedor_adjudicado`: 95.4% nulos semánticos |
| A02_ciudad_proveedo | 🟡 Medio | `ciudad_proveedor`: 94.2% nulos semánticos |
| A02_categorias_adic | 🟡 Medio | `categorias_adicionales`: 92.9% nulos semánticos |
| A02_departamento_pr | 🟡 Medio | `departamento_proveedor`: 92.9% nulos semánticos |
| A02_fecha_adjudicac | 🟡 Medio | `fecha_adjudicacion`: 90.5% nulos semánticos |
| A02_codigoproveedor | 🟡 Medio | `codigoproveedor`: 88.7% nulos semánticos |
| A02_nombre_del_prov | 🟡 Medio | `nombre_del_proveedor`: 88.7% nulos semánticos |
| A02_fecha_de_apertu | 🟡 Medio | `fecha_de_apertura_de_respuesta`: 86.9% nulos semánticos |
| A02_fecha_de_apertu | 🟡 Medio | `fecha_de_apertura_efectiva`: 84.7% nulos semánticos |
| A02_fecha_de_recepc | 🟡 Medio | `fecha_de_recepcion_de`: 83.8% nulos semánticos |
| A04 | 🟠 Alto | `precio_base`: 184 ceros y 0 negativos |
| A05 | 🟡 Medio | `precio_base`: 540 outliers extremos (3×IQR) |
| A06_R02 | 🟠 Alto | Regla R02: Precio base igual a cero o negativo (valor imposible para un presupuesto) |
| A06_R05 | 🟡 Medio | Regla R05: Hay ofertas recibidas pero cero proveedores manifestaron interés (inverso de lo esperado) |
| A06_R06 | 🟡 Medio | Regla R06: Duración del contrato igual a cero o negativa |
| A06_R09 | 🟡 Medio | Regla R09: Código UNSPSC con formato distinto a 'V<n>.XXXXXXXX' (SECOP usa prefijo 'V1.' + 8 dígitos, ej. 'V1.80111500') |
| A08 | 🟡 Medio | Inconsistencia entre proxies: conteo_ofertas > 2 × proveedores_manifestaron_interes |
| A09 | 🟡 Medio | Columnas requeridas constantes en la muestra: ['proveedores_que_manifestaron'] |

## Detalle de anomalías y propuestas de limpieza para M2

### 🟠 Alto — A01: Duplicados por id_del_proceso: 86 filas redundantes (1.7%)
**Evidencia:** 46 procesos con múltiples snapshots. Distribución de versiones: {1: 4868, 2: 28, 3: 8, 4: 6, 5: 2, 8: 1, 10: 1}
**Regla propuesta para M2:** Deduplicar por `id_del_proceso`, conservando el registro con `fecha_de_ultima_publicaci` más reciente (PRD §11.4). Implementar como paso obligatorio al construir la Curated Layer en M2.

### 🟡 Medio — A02_subtipo_de_cont: `subtipo_de_contrato`: 100.0% nulos semánticos
**Evidencia:** Columna opcional. Cardinalidad: 1.
**Regla propuesta para M2:** Documentar en diccionario la tasa real de completitud. Usar como feature secundaria o excluir si nulos superan 70%.

### 🟡 Medio — A02_fecha_de_public: `fecha_de_publicacion`: 99.1% nulos semánticos
**Evidencia:** Columna opcional. Cardinalidad: 41.
**Regla propuesta para M2:** Documentar en diccionario la tasa real de completitud. Usar como feature secundaria o excluir si nulos superan 70%.

### 🟡 Medio — A02_fecha_de_public: `fecha_de_publicacion_fase_2`: 98.0% nulos semánticos
**Evidencia:** Columna opcional. Cardinalidad: 94.
**Regla propuesta para M2:** Documentar en diccionario la tasa real de completitud. Usar como feature secundaria o excluir si nulos superan 70%.

### 🟡 Medio — A02_nit_del_proveed: `nit_del_proveedor_adjudicado`: 95.4% nulos semánticos
**Evidencia:** Columna opcional. Cardinalidad: 196.
**Regla propuesta para M2:** Documentar en diccionario la tasa real de completitud. Usar como feature secundaria o excluir si nulos superan 70%.

### 🟡 Medio — A02_ciudad_proveedo: `ciudad_proveedor`: 94.2% nulos semánticos
**Evidencia:** Columna opcional. Cardinalidad: 98.
**Regla propuesta para M2:** Documentar en diccionario la tasa real de completitud. Usar como feature secundaria o excluir si nulos superan 70%.

### 🟡 Medio — A02_categorias_adic: `categorias_adicionales`: 92.9% nulos semánticos
**Evidencia:** Columna opcional. Cardinalidad: 321.
**Regla propuesta para M2:** Documentar en diccionario la tasa real de completitud. Usar como feature secundaria o excluir si nulos superan 70%.

### 🟡 Medio — A02_departamento_pr: `departamento_proveedor`: 92.9% nulos semánticos
**Evidencia:** Columna opcional. Cardinalidad: 29.
**Regla propuesta para M2:** Documentar en diccionario la tasa real de completitud. Usar como feature secundaria o excluir si nulos superan 70%.

### 🟡 Medio — A02_fecha_adjudicac: `fecha_adjudicacion`: 90.5% nulos semánticos
**Evidencia:** Columna opcional. Cardinalidad: 373.
**Regla propuesta para M2:** Documentar en diccionario la tasa real de completitud. Usar como feature secundaria o excluir si nulos superan 70%.

### 🟡 Medio — A02_codigoproveedor: `codigoproveedor`: 88.7% nulos semánticos
**Evidencia:** Columna opcional. Cardinalidad: 512.
**Regla propuesta para M2:** Documentar en diccionario la tasa real de completitud. Usar como feature secundaria o excluir si nulos superan 70%.

### 🟡 Medio — A02_nombre_del_prov: `nombre_del_proveedor`: 88.7% nulos semánticos
**Evidencia:** Columna opcional. Cardinalidad: 512.
**Regla propuesta para M2:** Documentar en diccionario la tasa real de completitud. Usar como feature secundaria o excluir si nulos superan 70%.

### 🟡 Medio — A02_fecha_de_apertu: `fecha_de_apertura_de_respuesta`: 86.9% nulos semánticos
**Evidencia:** Columna opcional. Cardinalidad: 506.
**Regla propuesta para M2:** Documentar en diccionario la tasa real de completitud. Usar como feature secundaria o excluir si nulos superan 70%.

### 🟡 Medio — A02_fecha_de_apertu: `fecha_de_apertura_efectiva`: 84.7% nulos semánticos
**Evidencia:** Columna opcional. Cardinalidad: 590.
**Regla propuesta para M2:** Documentar en diccionario la tasa real de completitud. Usar como feature secundaria o excluir si nulos superan 70%.

### 🟡 Medio — A02_fecha_de_recepc: `fecha_de_recepcion_de`: 83.8% nulos semánticos
**Evidencia:** Columna opcional. Cardinalidad: 599.
**Regla propuesta para M2:** Documentar en diccionario la tasa real de completitud. Usar como feature secundaria o excluir si nulos superan 70%.

### 🟠 Alto — A04: `precio_base`: 184 ceros y 0 negativos
**Evidencia:** precio_base=0 imposible para un proceso con presupuesto. Mín: 0.0, Máx: 657754107441.0, Mediana: 15600000
**Regla propuesta para M2:** Aplicar regla: si precio_base ≤ 0 → marcar como NULL (no usar en normalización de presupuesto para el score). Documentar tasa y excluir de estadísticas de presupuesto del Índice de Oportunidad.

### 🟡 Medio — A05: `precio_base`: 540 outliers extremos (3×IQR)
**Evidencia:** P99: $6,069,594,957. Máximo: $657,754,107,441. La distribución es altamente sesgada a la derecha.
**Regla propuesta para M2:** Aplicar escalamiento por percentiles (no z-score) al construir el `score_accesibilidad_presupuesto` del Índice de Oportunidad (PRD §14.2). Documentar los contratos de gran cuantía como categoría separada.

### 🟠 Alto — A06_R02: Regla R02: Precio base igual a cero o negativo (valor imposible para un presupuesto)
**Evidencia:** 184 violaciones (3.68%)
**Regla propuesta para M2:** Implementar validación en la transformación de M2 y registrar registros afectados en una tabla de excepciones (`curated/excepciones/`) sin eliminarlos del dataset principal.

### 🟡 Medio — A06_R05: Regla R05: Hay ofertas recibidas pero cero proveedores manifestaron interés (inverso de lo esperado)
**Evidencia:** 22 violaciones (0.44%)
**Regla propuesta para M2:** Implementar validación en la transformación de M2 y registrar registros afectados en una tabla de excepciones (`curated/excepciones/`) sin eliminarlos del dataset principal.

### 🟡 Medio — A06_R06: Regla R06: Duración del contrato igual a cero o negativa
**Evidencia:** 345 violaciones (6.90%)
**Regla propuesta para M2:** Implementar validación en la transformación de M2 y registrar registros afectados en una tabla de excepciones (`curated/excepciones/`) sin eliminarlos del dataset principal.

### 🟡 Medio — A06_R09: Regla R09: Código UNSPSC con formato distinto a 'V<n>.XXXXXXXX' (SECOP usa prefijo 'V1.' + 8 dígitos, ej. 'V1.80111500')
**Evidencia:** 52 violaciones (1.04%)
**Regla propuesta para M2:** Implementar validación en la transformación de M2 y registrar registros afectados en una tabla de excepciones (`curated/excepciones/`) sin eliminarlos del dataset principal.

### 🟡 Medio — A08: Inconsistencia entre proxies: conteo_ofertas > 2 × proveedores_manifestaron_interes
**Evidencia:** 22 casos (0.4%). Casos donde el número de ofertas más que duplica los proveedores que manifestaron interés; puede indicar que el campo de interés está incompleto o que ambos miden cosas distintas.
**Regla propuesta para M2:** Documentar en `docs/modelo_datos.md` que los proxies de competencia no son completamente coherentes entre sí. En M2, elegir `conteo_de_respuestas_a_ofertas` como proxy primario y usar los demás como validación cruzada.

### 🟡 Medio — A09: Columnas requeridas constantes en la muestra: ['proveedores_que_manifestaron']
**Evidencia:** En una muestra de 5,000 filas, estas columnas tienen un único valor. Puede ser representativo del dataset completo o un artefacto del subset.
**Regla propuesta para M2:** Verificar con el dataset completo. Si siguen siendo constantes tras el backfill completo, excluirlas del Feature Store (aportan cero varianza).

## Síntesis ejecutiva para el Milestone 2

El Milestone 2 (transformación y star schema) **debe implementar al menos** las siguientes reglas, en orden de prioridad, para que la Curated Layer sea analíticamente válida:

### Obligatorio (sin esto el Índice de Oportunidad no es confiable)

1. **Deduplicación** por `id_del_proceso` → mantener el snapshot más reciente (`fecha_de_ultima_publicaci` máxima). Registrar conteo de snapshots descartados.
2. **Tipado explícito**: convertir fechas (columnas `fecha_*`) a `datetime64`, numéricos (`precio_base`, conteos de competencia) a `float64`, categorías de baja cardinalidad a `category`.
3. **Normalización geográfica**: aplicar `str.strip().str.title()` mínimo; join opcional contra tabla DIVIPOLA oficial para obtener código canónico.
4. **Nulos semánticos**: reemplazar `'No Definido'`, `'No Aplica'`, strings vacías por `pd.NA` en todas las columnas, registrando tasa de nulos pre/post conversión.
5. **Proxy de competencia**: verificar que `conteo_de_respuestas_a_ofertas` sea el proxy primario; si supera 30% de nulos en el dataset completo, usar `respuestas_al_procedimiento` como alternativa según la D-05 del technical-review.

### Importante (mejora significativa la calidad analítica)

6. **precio_base ≤ 0**: marcar como NULL; no usar en distribución de presupuesto.
7. **Tabla de excepciones**: registrar los registros que violan R01–R09 en `data/curated/excepciones.parquet` (no eliminar del dataset principal).
8. **Escalamiento de precio_base**: normalizar por percentiles de la categoría para construir `score_accesibilidad_presupuesto` (PRD §14.2).

### Deseable (Milestones posteriores)

9. Enriquecimiento DIVIPOLA para `departamento_entidad` y `ciudad_entidad` (agrega el código DANE a la `dim_geografia`).
10. Texto libre: strip + collapse de espacios en `nombre_del_procedimiento` y `descripci_n_del_procedimiento` antes de la Fase 5 (embeddings).
