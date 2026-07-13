# Data Profile — SECOP II (p6dx-8zbt)

> Generado automáticamente por `licitapta-profile`. Raw Layer: `data/raw/`.
> Análisis de solo lectura. Tiempo de ejecución: **0.4s**.

## 1. Resumen ejecutivo del dataset

| Métrica | Valor |
|---|---|
| Filas totales (muestra) | 5,000 |
| Columnas | 58 |
| Columnas completamente completas (0% nulos) | 35 |
| Columnas con algún nulo | 23 |
| Columnas completamente vacías | 1 |
| Columnas constantes (un solo valor) | 2 |
| Columnas de baja cardinalidad (≤20 valores únicos) | 13 |
| IDs de proceso únicos | 4914 |
| Filas duplicadas por id_del_proceso | 86 |
| % filas redundantes (snapshots extra) | 1.7% |

## 2. Calidad por columna

Columnas ordenadas por % de nulos semánticos (descendente). Los nulos semánticos incluyen `NA`, `'No Definido'`, `'No Aplica'`, cadena vacía.

| Columna | Req. | % Nulo semántico | % Vacío | Cardinalidad | % Únicos | Flags |
|---|---|---|---|---|---|---|
| `subtipo_de_contrato` |  | 100.0% | 0.0% | 1 | 100.0% | ⚠️ CONST |
| `fecha_de_publicacion` |  | 99.1% | 0.0% | 41 | 93.2% |  |
| `fecha_de_publicacion_fase_2` |  | 98.0% | 0.0% | 94 | 92.2% |  |
| `nit_del_proveedor_adjudicado` |  | 95.4% | 0.0% | 196 | 86.0% |  |
| `ciudad_proveedor` |  | 94.2% | 0.0% | 98 | 34.0% |  |
| `categorias_adicionales` |  | 92.9% | 0.0% | 321 | 90.4% |  |
| `departamento_proveedor` |  | 92.9% | 0.0% | 29 | 8.2% |  |
| `fecha_adjudicacion` |  | 90.5% | 0.0% | 373 | 78.5% |  |
| `nombre_del_proveedor` |  | 88.7% | 0.0% | 512 | 90.6% |  |
| `codigoproveedor` |  | 88.7% | 0.0% | 512 | 90.6% |  |
| `fecha_de_apertura_de_respuesta` |  | 86.9% | 0.0% | 506 | 77.5% |  |
| `fecha_de_apertura_efectiva` |  | 84.7% | 0.0% | 590 | 77.2% |  |
| `fecha_de_recepcion_de` |  | 83.8% | 0.0% | 599 | 74.0% |  |
| `ciudad_entidad` | ✅ | 24.9% | 0.0% | 500 | 13.3% |  |
| `ciudad_de_la_unidad_de` |  | 18.5% | 0.0% | 538 | 13.2% |  |
| `departamento_entidad` | ✅ | 6.7% | 0.0% | 34 | 0.7% |  |
| `fecha_de_publicacion_fase_3` |  | 4.3% | 0.0% | 1665 | 34.8% |  |
| `descripci_n_del_procedimiento` | ✅ | 2.3% | 0.0% | 4728 | 96.8% |  |
| `fecha_de_publicacion_del` | ✅ | 1.4% | 0.0% | 1703 | 34.5% |  |
| `fecha_de_ultima_publicaci` | ✅ | 1.4% | 0.0% | 1703 | 34.5% |  |
| `estado_resumen` |  | 0.9% | 0.0% | 12 | 0.2% |  |
| `fase` | ✅ | 0.9% | 0.0% | 10 | 0.2% |  |
| `nombre_de_la_unidad_de` |  | 0.0% | 0.0% | 1887 | 37.8% |  |
| `ppi` |  | 0.0% | 0.0% | 1848 | 37.0% |  |
| `id_del_portafolio` |  | 0.0% | 0.0% | 4914 | 98.3% |  |
| `nit_entidad` | ✅ | 0.0% | 0.0% | 1667 | 33.3% |  |
| `visualizaciones_del` |  | 0.0% | 0.0% | 139 | 2.8% |  |
| `proveedores_con_invitacion` |  | 0.0% | 0.0% | 30 | 0.6% |  |
| `proveedores_invitados` |  | 0.0% | 0.0% | 120 | 2.4% |  |
| `unidad_de_duracion` |  | 0.0% | 0.0% | 6 | 0.1% |  |
| `justificaci_n_modalidad_de` |  | 0.0% | 0.0% | 30 | 0.6% |  |
| `duracion` |  | 0.0% | 0.0% | 349 | 7.0% |  |
| `precio_base` | ✅ | 0.0% | 0.0% | 3274 | 65.5% |  |
| `modalidad_de_contratacion` | ✅ | 0.0% | 0.0% | 15 | 0.3% |  |
| `nombre_del_procedimiento` | ✅ | 0.0% | 0.0% | 4226 | 84.5% |  |
| `entidad` | ✅ | 0.0% | 0.0% | 1847 | 36.9% |  |
| `ordenentidad` |  | 0.0% | 0.0% | 3 | 0.1% |  |
| `codigo_pci` |  | 0.0% | 0.0% | 2 | 0.0% |  |
| `id_del_proceso` | ✅ | 0.0% | 0.0% | 4914 | 98.3% |  |
| `referencia_del_proceso` |  | 0.0% | 0.0% | 4892 | 97.8% |  |
| `proveedores_que_manifestaron` | ✅ | 0.0% | 0.0% | 1 | 0.0% | ⚠️ CONST |
| `respuestas_al_procedimiento` | ✅ | 0.0% | 0.0% | 49 | 1.0% |  |
| `nombre_del_adjudicador` |  | 0.0% | 0.0% | 427 | 8.5% |  |
| `valor_total_adjudicacion` |  | 0.0% | 0.0% | 441 | 8.8% |  |
| `id_adjudicacion` |  | 0.0% | 0.0% | 456 | 9.1% |  |
| `adjudicado` |  | 0.0% | 0.0% | 2 | 0.0% |  |
| `proveedores_unicos_con` |  | 0.0% | 0.0% | 45 | 0.9% |  |
| `numero_de_lotes` |  | 0.0% | 0.0% | 52 | 1.0% |  |
| `estado_del_procedimiento` | ✅ | 0.0% | 0.0% | 8 | 0.2% |  |
| `id_estado_del_procedimiento` |  | 0.0% | 0.0% | 5 | 0.1% |  |
| `conteo_de_respuestas_a_ofertas` | ✅ | 0.0% | 0.0% | 13 | 0.3% |  |
| `respuestas_externas` |  | 0.0% | 0.0% | 9 | 0.2% |  |
| `codigo_entidad` |  | 0.0% | 0.0% | 1848 | 37.0% |  |
| `tipo_de_contrato` |  | 0.0% | 0.0% | 19 | 0.4% |  |
| `codigo_principal_de_categoria` | ✅ | 0.0% | 0.0% | 1071 | 21.4% |  |
| `urlproceso` | ✅ | 0.0% | 0.0% | 4872 | 97.4% |  |
| `estado_de_apertura_del_proceso` | ✅ | 0.0% | 0.0% | 2 | 0.0% |  |
| `:id` |  | 0.0% | 0.0% | 5000 | 100.0% |  |

## 3. Duplicados

| Métrica | Valor |
|---|---|
| Duplicados exactos (todas las columnas) | 0 |
| Duplicados por :id de Socrata | 0 |
| Procesos únicos (id_del_proceso) | 4,914 |
| Procesos con más de 1 snapshot | 46 |
| Filas extra (snapshots adicionales) | 86 |
| % filas redundantes | 1.72% |

**Distribución de versiones** (cuántos registros por proceso):

| Versiones por proceso | Cantidad de procesos |
|---|---|
| 1 | 4868 |
| 2 | 28 |
| 3 | 8 |
| 4 | 6 |
| 5 | 2 |
| 8 | 1 |
| 10 | 1 |

> Los duplicados por id_del_proceso son snapshots normales (adendas/fases). La deduplicación (conservar la versión más reciente) se implementa en M2 (PRD §11.4).

## 4. Variables numéricas

### `precio_base`

| Estadístico | Valor |
|---|---|
| N válidos | 5,000 |
| % Nulos | 0.0% |
| % Ceros | 3.7% |
| % Negativos | 0.0% |
| Mínimo | 0.0 |
| Q1 | 6195075.0 |
| Mediana | 15600000.0 |
| Media | 562274842.317 |
| Q3 | 40075222.5 |
| P95 | 600500000.0 |
| P99 | 6069594956.58 |
| Máximo | 657754107441.0 |
| Desviación estándar | 10548568221.3249 |
| IQR | 33880147.5 |
| Outliers (IQR) | 697 (13.9%) |

### `duracion`

| Estadístico | Valor |
|---|---|
| N válidos | 5,000 |
| % Nulos | 0.0% |
| % Ceros | 6.9% |
| % Negativos | 0.0% |
| Mínimo | 0.0 |
| Q1 | 4.0 |
| Mediana | 10.0 |
| Media | 64.2964 |
| Q3 | 91.0 |
| P95 | 310.0 |
| P99 | 352.0 |
| Máximo | 1119.0 |
| Desviación estándar | 98.7388 |
| IQR | 87.0 |
| Outliers (IQR) | 463 (9.3%) |

### `proveedores_invitados`

| Estadístico | Valor |
|---|---|
| N válidos | 5,000 |
| % Nulos | 0.0% |
| % Ceros | 95.7% |
| % Negativos | 0.0% |
| Mínimo | 0.0 |
| Q1 | 0.0 |
| Mediana | 0.0 |
| Media | 18.7778 |
| Q3 | 0.0 |
| P95 | 0.0 |
| P99 | 411.06 |
| Máximo | 7206.0 |
| Desviación estándar | 227.0272 |
| IQR | 0.0 |
| Outliers (IQR) | 217 (4.3%) |

### `proveedores_que_manifestaron`

| Estadístico | Valor |
|---|---|
| N válidos | 5,000 |
| % Nulos | 0.0% |
| % Ceros | 100.0% |
| % Negativos | 0.0% |
| Mínimo | 0.0 |
| Q1 | 0.0 |
| Mediana | 0.0 |
| Media | 0.0 |
| Q3 | 0.0 |
| P95 | 0.0 |
| P99 | 0.0 |
| Máximo | 0.0 |
| Desviación estándar | 0.0 |
| IQR | 0.0 |
| Outliers (IQR) | 0 (0.0%) |

### `respuestas_al_procedimiento`

| Estadístico | Valor |
|---|---|
| N válidos | 5,000 |
| % Nulos | 0.0% |
| % Ceros | 88.5% |
| % Negativos | 0.0% |
| Mínimo | 0.0 |
| Q1 | 0.0 |
| Mediana | 0.0 |
| Media | 1.078 |
| Q3 | 0.0 |
| P95 | 4.0 |
| P99 | 30.0 |
| Máximo | 185.0 |
| Desviación estándar | 6.5113 |
| IQR | 0.0 |
| Outliers (IQR) | 574 (11.5%) |

### `conteo_de_respuestas_a_ofertas`

| Estadístico | Valor |
|---|---|
| N válidos | 5,000 |
| % Nulos | 0.0% |
| % Ceros | 99.6% |
| % Negativos | 0.0% |
| Mínimo | 0.0 |
| Q1 | 0.0 |
| Mediana | 0.0 |
| Media | 0.0706 |
| Q3 | 0.0 |
| P95 | 0.0 |
| P99 | 0.0 |
| Máximo | 64.0 |
| Desviación estándar | 1.6392 |
| IQR | 0.0 |
| Outliers (IQR) | 22 (0.4%) |

### `proveedores_unicos_con`

| Estadístico | Valor |
|---|---|
| N válidos | 5,000 |
| % Nulos | 0.0% |
| % Ceros | 88.8% |
| % Negativos | 0.0% |
| Mínimo | 0.0 |
| Q1 | 0.0 |
| Mediana | 0.0 |
| Media | 0.8796 |
| Q3 | 0.0 |
| P95 | 4.0 |
| P99 | 22.0 |
| Máximo | 185.0 |
| Desviación estándar | 5.5397 |
| IQR | 0.0 |
| Outliers (IQR) | 561 (11.2%) |

### `visualizaciones_del`

| Estadístico | Valor |
|---|---|
| N válidos | 5,000 |
| % Nulos | 0.0% |
| % Ceros | 84.0% |
| % Negativos | 0.0% |
| Mínimo | 0.0 |
| Q1 | 0.0 |
| Mediana | 0.0 |
| Media | 5.5214 |
| Q3 | 0.0 |
| P95 | 31.05 |
| P99 | 107.0 |
| Máximo | 416.0 |
| Desviación estándar | 22.976 |
| IQR | 0.0 |
| Outliers (IQR) | 802 (16.0%) |

### `numero_de_lotes`

| Estadístico | Valor |
|---|---|
| N válidos | 5,000 |
| % Nulos | 0.0% |
| % Ceros | 96.0% |
| % Negativos | 0.0% |
| Mínimo | 0.0 |
| Q1 | 0.0 |
| Mediana | 0.0 |
| Media | 0.8822 |
| Q3 | 0.0 |
| P95 | 0.0 |
| P99 | 23.02 |
| Máximo | 188.0 |
| Desviación estándar | 7.9978 |
| IQR | 0.0 |
| Outliers (IQR) | 202 (4.0%) |

### `valor_total_adjudicacion`

| Estadístico | Valor |
|---|---|
| N válidos | 5,000 |
| % Nulos | 0.0% |
| % Ceros | 90.1% |
| % Negativos | 0.0% |
| Mínimo | 0.0 |
| Q1 | 0.0 |
| Mediana | 0.0 |
| Media | 60396762.2934 |
| Q3 | 0.0 |
| P95 | 36457613.05 |
| P99 | 682136670.0 |
| Máximo | 167023565788.0 |
| Desviación estándar | 2373444227.4993 |
| IQR | 0.0 |
| Outliers (IQR) | 497 (9.9%) |

### `proveedores_con_invitacion`

| Estadístico | Valor |
|---|---|
| N válidos | 5,000 |
| % Nulos | 0.0% |
| % Ceros | 97.3% |
| % Negativos | 0.0% |
| Mínimo | 0.0 |
| Q1 | 0.0 |
| Mediana | 0.0 |
| Media | 0.3926 |
| Q3 | 0.0 |
| P95 | 0.0 |
| P99 | 7.0 |
| Máximo | 248.0 |
| Desviación estándar | 5.6063 |
| IQR | 0.0 |
| Outliers (IQR) | 136 (2.7%) |

### `respuestas_externas`

| Estadístico | Valor |
|---|---|
| N válidos | 5,000 |
| % Nulos | 0.0% |
| % Ceros | 99.2% |
| % Negativos | 0.0% |
| Mínimo | 0.0 |
| Q1 | 0.0 |
| Mediana | 0.0 |
| Media | 0.1246 |
| Q3 | 0.0 |
| P95 | 0.0 |
| P99 | 0.0 |
| Máximo | 42.0 |
| Desviación estándar | 2.0271 |
| IQR | 0.0 |
| Outliers (IQR) | 39 (0.8%) |

## 5. Variables categóricas — top 5 valores

### `entidad` (cardinalidad: 1847)
> ⚠️ Variantes ortográficas detectadas: 'INSTITUCION EDUCATIVA SUCRE**' ↔ 'INSTITUCION EDUCATIVA SUCRE'
| Valor | Conteo | % |
|---|---|---|
| UNIVERSIDAD NACIONAL DE COLOMBIA | 67 | 1.3% |
| (Secretaría Distrital de Integración Social) | 53 | 1.1% |
| AGENCIA NACIONAL DE TIERRAS - ANT | 41 | 0.8% |
| INSTITUCIÓN UNIVERSITARIA ITM | 33 | 0.7% |
| IGAC Sede Central * | 25 | 0.5% |
Valores raros (< 0.5%): **1841**

### `departamento_entidad` (cardinalidad: 34)
| Valor | Conteo | % |
|---|---|---|
| Distrito Capital de Bogotá | 1434 | 28.7% |
| Antioquia | 543 | 10.9% |
| Valle del Cauca | 350 | 7.0% |
| No Definido | 333 | 6.7% |
| Santander | 229 | 4.6% |
Valores raros (< 0.5%): **6**

### `ciudad_entidad` (cardinalidad: 500)
| Valor | Conteo | % |
|---|---|---|
| No Definido | 1247 | 24.9% |
| Bogotá | 862 | 17.2% |
| Medellín | 232 | 4.6% |
| Cali | 222 | 4.4% |
| Bucaramanga | 113 | 2.3% |
Valores raros (< 0.5%): **477**

### `ordenentidad` (cardinalidad: 3)
| Valor | Conteo | % |
|---|---|---|
| Territorial | 3221 | 64.4% |
| Nacional | 1705 | 34.1% |
| Corporación Autónoma | 74 | 1.5% |
Valores raros (< 0.5%): **0**

### `codigo_pci` (cardinalidad: 2)
| Valor | Conteo | % |
|---|---|---|
| Centralizada | 4161 | 83.2% |
| Descentralizada | 839 | 16.8% |
Valores raros (< 0.5%): **0**

### `ppi` (cardinalidad: 1848)
| Valor | Conteo | % |
|---|---|---|
| 700698038 | 67 | 1.3% |
| 702271321 | 53 | 1.1% |
| 702066010 | 41 | 0.8% |
| 703000075 | 33 | 0.7% |
| 700663107 | 25 | 0.5% |
Valores raros (< 0.5%): **1842**

### `fase` (cardinalidad: 11)
| Valor | Conteo | % |
|---|---|---|
| Presentación de oferta | 4351 | 87.0% |
| Fase de ofertas | 441 | 8.8% |
| Presentación de observaciones | 88 | 1.8% |
| Manifestación de interés (Menor Cuantía) | 43 | 0.9% |
| <NULL> | 43 | 0.9% |
Valores raros (< 0.5%): **6**

### `modalidad_de_contratacion` (cardinalidad: 15)
| Valor | Conteo | % |
|---|---|---|
| Contratación directa | 2246 | 44.9% |
| Contratación régimen especial | 1939 | 38.8% |
| Mínima cuantía | 240 | 4.8% |
| Selección Abreviada de Menor Cuantía | 146 | 2.9% |
| Selección abreviada subasta inversa | 115 | 2.3% |
Valores raros (< 0.5%): **4**

### `justificaci_n_modalidad_de` (cardinalidad: 30)
| Valor | Conteo | % |
|---|---|---|
| Servicios profesionales y apoyo a la gestión | 2123 | 42.5% |
| Regla aplicable | 1296 | 25.9% |
| Decreto 092 de 2017 | 710 | 14.2% |
| Presupuesto inferior al 10% de la menor cuantía | 240 | 4.8% |
| Presupuesto menor al 10% de la Menor Cuantía | 127 | 2.5% |
Valores raros (< 0.5%): **18**

### `duracion` (cardinalidad: 349)
| Valor | Conteo | % |
|---|---|---|
| 0 | 345 | 6.9% |
| 3 | 322 | 6.4% |
| 4 | 316 | 6.3% |
| 6 | 291 | 5.8% |
| 2 | 281 | 5.6% |
Valores raros (< 0.5%): **323**

### `unidad_de_duracion` (cardinalidad: 6)
| Valor | Conteo | % |
|---|---|---|
| día(s) | 2905 | 58.1% |
| Mes(es) | 2050 | 41.0% |
| Año(s) | 33 | 0.7% |
| Hora(s) | 7 | 0.1% |
| Semana(s) | 4 | 0.1% |
Valores raros (< 0.5%): **3**

### `ciudad_de_la_unidad_de` (cardinalidad: 538)
| Valor | Conteo | % |
|---|---|---|
| Bogotá | 1044 | 20.9% |
| No Aplica | 925 | 18.5% |
| Medellín | 242 | 4.8% |
| Cali | 213 | 4.3% |
| Bucaramanga | 103 | 2.1% |
Valores raros (< 0.5%): **512**

### `nombre_de_la_unidad_de` (cardinalidad: 1887)
> ⚠️ Variantes ortográficas detectadas: 'Contratación Directa' ↔ 'CONTRATACION DIRECTA', 'Gestión Contractual' ↔ 'GESTION CONTRACTUAL', 'SECRETARIA DE CONTRATACIÒN' ↔ 'SECRETARÍA DE CONTRATACIÓN'
| Valor | Conteo | % |
|---|---|---|
| CONTRATACION | 149 | 3.0% |
| SECRETARIA GENERAL | 61 | 1.2% |
| OFICINA DE CONTRATACION | 57 | 1.1% |
| SUBDIRECCION DE CONTRATACION | 55 | 1.1% |
| GESTIÓN CONTRACTUAL | 54 | 1.1% |
Valores raros (< 0.5%): **1871**

### `proveedores_invitados` (cardinalidad: 120)
| Valor | Conteo | % |
|---|---|---|
| 0 | 4783 | 95.7% |
| 1 | 38 | 0.8% |
| 5 | 13 | 0.3% |
| 31 | 10 | 0.2% |
| 7 | 6 | 0.1% |
Valores raros (< 0.5%): **118**

### `proveedores_con_invitacion` (cardinalidad: 30)
| Valor | Conteo | % |
|---|---|---|
| 0 | 4864 | 97.3% |
| 1 | 45 | 0.9% |
| 5 | 14 | 0.3% |
| 31 | 10 | 0.2% |
| 7 | 7 | 0.1% |
Valores raros (< 0.5%): **28**

### `visualizaciones_del` (cardinalidad: 139)
| Valor | Conteo | % |
|---|---|---|
| 0 | 4198 | 84.0% |
| 1 | 56 | 1.1% |
| 3 | 32 | 0.6% |
| 2 | 31 | 0.6% |
| 10 | 29 | 0.6% |
Valores raros (< 0.5%): **129**

### `proveedores_que_manifestaron` (cardinalidad: 1)
| Valor | Conteo | % |
|---|---|---|
| 0 | 5000 | 100.0% |
Valores raros (< 0.5%): **0**

### `respuestas_al_procedimiento` (cardinalidad: 49)
| Valor | Conteo | % |
|---|---|---|
| 0 | 4426 | 88.5% |
| 1 | 184 | 3.7% |
| 2 | 74 | 1.5% |
| 3 | 45 | 0.9% |
| 4 | 36 | 0.7% |
Valores raros (< 0.5%): **43**

### `respuestas_externas` (cardinalidad: 9)
| Valor | Conteo | % |
|---|---|---|
| 0 | 4961 | 99.2% |
| 1 | 11 | 0.2% |
| 32 | 10 | 0.2% |
| 4 | 7 | 0.1% |
| 42 | 5 | 0.1% |
Valores raros (< 0.5%): **8**

### `conteo_de_respuestas_a_ofertas` (cardinalidad: 13)
| Valor | Conteo | % |
|---|---|---|
| 0 | 4978 | 99.6% |
| 11 | 4 | 0.1% |
| 3 | 3 | 0.1% |
| 1 | 3 | 0.1% |
| 18 | 2 | 0.0% |
Valores raros (< 0.5%): **12**

### `proveedores_unicos_con` (cardinalidad: 45)
| Valor | Conteo | % |
|---|---|---|
| 0 | 4439 | 88.8% |
| 1 | 179 | 3.6% |
| 2 | 84 | 1.7% |
| 3 | 45 | 0.9% |
| 4 | 37 | 0.7% |
Valores raros (< 0.5%): **39**

### `numero_de_lotes` (cardinalidad: 52)
| Valor | Conteo | % |
|---|---|---|
| 0 | 4798 | 96.0% |
| 2 | 27 | 0.5% |
| 3 | 20 | 0.4% |
| 4 | 18 | 0.4% |
| 5 | 12 | 0.2% |
Valores raros (< 0.5%): **50**

### `estado_del_procedimiento` (cardinalidad: 8)
| Valor | Conteo | % |
|---|---|---|
| Seleccionado | 3064 | 61.3% |
| Publicado | 1491 | 29.8% |
| Evaluación | 317 | 6.3% |
| Cancelado | 86 | 1.7% |
| Borrador | 21 | 0.4% |
Valores raros (< 0.5%): **4**

### `id_estado_del_procedimiento` (cardinalidad: 5)
| Valor | Conteo | % |
|---|---|---|
| 70 | 2989 | 59.8% |
| 50 | 1494 | 29.9% |
| 60 | 407 | 8.1% |
| 100 | 67 | 1.3% |
| 0 | 43 | 0.9% |
Valores raros (< 0.5%): **0**

### `adjudicado` (cardinalidad: 2)
| Valor | Conteo | % |
|---|---|---|
| No | 4501 | 90.0% |
| Si | 499 | 10.0% |
Valores raros (< 0.5%): **0**

### `id_adjudicacion` (cardinalidad: 456)
| Valor | Conteo | % |
|---|---|---|
| No Adjudicado | 4501 | 90.0% |
| CO1.AWD.2053039 | 10 | 0.2% |
| CO1.AWD.1724754 | 8 | 0.2% |
| CO1.AWD.2259398 | 5 | 0.1% |
| CO1.AWD.1257717 | 4 | 0.1% |
Valores raros (< 0.5%): **455**

### `codigoproveedor` (cardinalidad: 512)
| Valor | Conteo | % |
|---|---|---|
| No Definido | 4435 | 88.7% |
| 708259437 | 8 | 0.2% |
| 702826777 | 6 | 0.1% |
| 702784810 | 5 | 0.1% |
| 703072801 | 5 | 0.1% |
Valores raros (< 0.5%): **511**

### `departamento_proveedor` (cardinalidad: 29)
| Valor | Conteo | % |
|---|---|---|
| No Definido | 4644 | 92.9% |
| Distrito Capital de Bogotá | 125 | 2.5% |
| Antioquia | 32 | 0.6% |
| Valle del Cauca | 23 | 0.5% |
| Cundinamarca | 21 | 0.4% |
Valores raros (< 0.5%): **26**

### `ciudad_proveedor` (cardinalidad: 98)
| Valor | Conteo | % |
|---|---|---|
| No Definido | 4712 | 94.2% |
| Bogotá | 68 | 1.4% |
| Medellín | 18 | 0.4% |
| Cali | 16 | 0.3% |
| Pasto | 12 | 0.2% |
Valores raros (< 0.5%): **96**

### `valor_total_adjudicacion` (cardinalidad: 441)
| Valor | Conteo | % |
|---|---|---|
| 0 | 4503 | 90.1% |
| 206010800 | 8 | 0.2% |
| 30000000 | 7 | 0.1% |
| 15000000 | 5 | 0.1% |
| 402601759 | 5 | 0.1% |
Valores raros (< 0.5%): **440**

### `nombre_del_adjudicador` (cardinalidad: 427)
> ⚠️ Variantes ortográficas detectadas: 'Katherine Marrugo Saldarriaga' ↔ 'KATHERINE MARRUGO SALDARRIAGA'
| Valor | Conteo | % |
|---|---|---|
| No Adjudicado | 4501 | 90.0% |
| JOHANNA ELVIRA SANTOS RINCON | 10 | 0.2% |
| CAMILO ARTURO SALAMANCA OLAVE | 8 | 0.2% |
| Adriana Marisol Muñoz Rebolledo | 6 | 0.1% |
| BLANCA ROCIO AGUDELO CRUZ | 5 | 0.1% |
Valores raros (< 0.5%): **426**

### `nombre_del_proveedor` (cardinalidad: 512)
| Valor | Conteo | % |
|---|---|---|
| No Definido | 4435 | 88.7% |
| JJA PRODUCCIONES SAS | 8 | 0.2% |
| NVP LAB | 6 | 0.1% |
| VITAL TECNOLOGIA MEDICA - VITAL LIMITADA | 5 | 0.1% |
| EQUIMED LTDA | 5 | 0.1% |
Valores raros (< 0.5%): **511**

### `nit_del_proveedor_adjudicado` (cardinalidad: 196)
| Valor | Conteo | % |
|---|---|---|
| No Definido | 4772 | 95.4% |
| 901235624 | 8 | 0.2% |
| 900730558 | 6 | 0.1% |
| 860524654 | 4 | 0.1% |
| 860502528 | 3 | 0.1% |
Valores raros (< 0.5%): **195**

### `codigo_principal_de_categoria` (cardinalidad: 1071)
| Valor | Conteo | % |
|---|---|---|
| V1.80111600 | 1301 | 26.0% |
| V1.80111701 | 277 | 5.5% |
| V1.80111620 | 184 | 3.7% |
| V1.80111500 | 164 | 3.3% |
| V1.85101600 | 141 | 2.8% |
Valores raros (< 0.5%): **1052**

### `estado_de_apertura_del_proceso` (cardinalidad: 2)
| Valor | Conteo | % |
|---|---|---|
| Abierto | 4349 | 87.0% |
| Cerrado | 651 | 13.0% |
Valores raros (< 0.5%): **0**

### `tipo_de_contrato` (cardinalidad: 19)
| Valor | Conteo | % |
|---|---|---|
| Prestación de servicios | 3224 | 64.5% |
| Decreto 092 de 2017 | 710 | 14.2% |
| Suministros | 415 | 8.3% |
| Otro | 191 | 3.8% |
| Compraventa | 166 | 3.3% |
Valores raros (< 0.5%): **10**

### `subtipo_de_contrato` (cardinalidad: 1)
| Valor | Conteo | % |
|---|---|---|
| No Definido | 5000 | 100.0% |
Valores raros (< 0.5%): **0**

### `categorias_adicionales` (cardinalidad: 321)
| Valor | Conteo | % |
|---|---|---|
| No definido | 4645 | 92.9% |
| V180111701 | 5 | 0.1% |
| V170141701, V170141702, V170141703, V170141704, V170141705, V170141706, V170141707, V170141708, V170141709, V170141710, V193141907, V193141909 | 4 | 0.1% |
| V141116100, V181141500 | 4 | 0.1% |
| V180111600, V180111700 | 3 | 0.1% |
Valores raros (< 0.5%): **320**

### `codigo_entidad` (cardinalidad: 1848)
| Valor | Conteo | % |
|---|---|---|
| 700698038 | 67 | 1.3% |
| 702271321 | 53 | 1.1% |
| 702066010 | 41 | 0.8% |
| 703000075 | 33 | 0.7% |
| 700663107 | 25 | 0.5% |
Valores raros (< 0.5%): **1842**

### `estado_resumen` (cardinalidad: 12)
| Valor | Conteo | % |
|---|---|---|
| Presentación de oferta | 3934 | 78.7% |
| Adjudicado | 446 | 8.9% |
| Fase de ofertas | 425 | 8.5% |
| Presentación de observaciones | 88 | 1.8% |
| Manifestación de interés (Menor Cuantía) | 43 | 0.9% |
Valores raros (< 0.5%): **6**

## 6. Variables temporales

| Columna | % Nulo | Fecha mín | Fecha máx | Futuras | Huecos de año |
|---|---|---|---|---|---|
| `fecha_de_publicacion_del` | 1.4% | 2015-09-14 | 2026-07-10 | 0 | ninguno |
| `fecha_de_ultima_publicaci` | 1.4% | 2015-09-14 | 2026-07-10 | 0 | ninguno |
| `fecha_de_publicacion_fase_3` | 4.3% | 2015-09-14 | 2026-07-10 | 0 | ninguno |
| `fecha_de_recepcion_de` | 83.8% | 2015-10-14 | 2026-08-10 | 2 | ninguno |
| `fecha_de_apertura_de_respuesta` | 86.9% | 2015-10-14 | 2026-08-11 | 2 | ninguno |
| `fecha_de_apertura_efectiva` | 84.7% | 2015-10-14 | 2026-08-05 | 2 | ninguno |
| `fecha_adjudicacion` | 90.5% | 2015-12-22 | 2026-07-06 | 0 | ninguno |
| `fecha_de_publicacion_fase_2` | 98.0% | 2018-03-14 | 2026-07-03 | 0 | ninguno |
| `fecha_de_publicacion` | 99.1% | 2017-05-12 | 2026-03-16 | 0 | ninguno |

## 7. Proxies de competencia

### Completitud

| Columna | % Completa | % Nulos | % Ceros |
|---|---|---|---|
| `conteo_de_respuestas_a_ofertas` | 100.0% | 0.0% | 99.6% |
| `respuestas_al_procedimiento` | 100.0% | 0.0% | 88.5% |
| `proveedores_que_manifestaron` | 100.0% | 0.0% | 100.0% |
| `proveedores_unicos_con` | 100.0% | 0.0% | 88.8% |

### Estadísticas descriptivas

**`conteo_de_respuestas_a_ofertas`** — media: 0.071 | mediana: 0.0 | máx: 64.0 | p99: 0.0
  Bandas: 0 ofertas=4978 | 1=3 | 2-5=7 | 6-10=1 | 11+=11
**`respuestas_al_procedimiento`** — media: 1.078 | mediana: 0.0 | máx: 185.0 | p99: 30.0
  Bandas: 0 ofertas=4426 | 1=184 | 2-5=184 | 6-10=74 | 11+=132
**`proveedores_que_manifestaron`** — media: 0.0 | mediana: 0.0 | máx: 0.0 | p99: 0.0
  Bandas: 0 ofertas=5000 | 1=0 | 2-5=0 | 6-10=0 | 11+=0
**`proveedores_unicos_con`** — media: 0.88 | mediana: 0.0 | máx: 185.0 | p99: 22.0
  Bandas: 0 ofertas=4439 | 1=179 | 2-5=197 | 6-10=73 | 11+=112

### Inconsistencias entre proxies

- **conteo_de_respuestas_a_ofertas > respuestas_al_procedimiento**: 0 registros (0.0%) — El conteo de respuestas a ofertas NO debería superar el total de respuestas al procedimiento (regla de subconjunto).
- **conteo_ofertas > 2 × proveedores_manifestaron_interes**: 22 registros (0.4%) — Casos donde el número de ofertas más que duplica los proveedores que manifestaron interés; puede indicar que el campo de interés está incompleto o que ambos miden cosas distintas.

## 8. Geografía

### `departamento_entidad`
- Cardinalidad: **34** | % nulos: 0.0%
- Grupos con variantes ortográficas: **0**
- Valores con espacios extra: **0**
- Valores con caracteres especiales: **0**
- Valores en MAYÚSCULAS: 0 | minúsculas: 0 | mixtos: 34
- ⚠️ Valores no presentes en lista canónica DIVIPOLA: **3** → ['Distrito Capital de Bogotá', 'No Definido', 'San Andrés, Providencia y Santa Catalina']

### `ciudad_entidad`
- Cardinalidad: **500** | % nulos: 0.0%
- Grupos con variantes ortográficas: **0**
- Valores con espacios extra: **0**
- Valores con caracteres especiales: **0**
- Valores en MAYÚSCULAS: 0 | minúsculas: 0 | mixtos: 500

### `departamento_proveedor`
- Cardinalidad: **29** | % nulos: 0.0%
- Grupos con variantes ortográficas: **0**
- Valores con espacios extra: **0**
- Valores con caracteres especiales: **0**
- Valores en MAYÚSCULAS: 0 | minúsculas: 0 | mixtos: 29
- ⚠️ Valores no presentes en lista canónica DIVIPOLA: **2** → ['No Definido', 'Distrito Capital de Bogotá']

### `ciudad_proveedor`
- Cardinalidad: **98** | % nulos: 0.0%
- Grupos con variantes ortográficas: **0**
- Valores con espacios extra: **0**
- Valores con caracteres especiales: **0**
- Valores en MAYÚSCULAS: 0 | minúsculas: 0 | mixtos: 98

## 9. Presupuesto

### `precio_base`
| Estadístico | Valor |
|---|---|
| N válidos | 5,000 |
| % Nulos | 0.0% |
| N ceros | 184 |
| N negativos | 0 |
| Mínimo | $0 |
| Mediana | $15,600,000 |
| Media | $562,274,842 |
| P95 | $600,500,000 |
| P99 | $6,069,594,957 |
| Máximo | $657,754,107,441 |
| Outliers extremos (3×IQR) | 540 (10.8%) |

### `valor_total_adjudicacion`
| Estadístico | Valor |
|---|---|
| N válidos | 5,000 |
| % Nulos | 0.0% |
| N ceros | 4503 |
| N negativos | 0 |
| Mínimo | $0 |
| Mediana | $0 |
| Media | $60,396,762 |
| P95 | $36,457,613 |
| P99 | $682,136,670 |
| Máximo | $167,023,565,788 |
| Outliers extremos (3×IQR) | 497 (9.9%) |

### Relación precio_base ↔ valor_total_adjudicacion

| Métrica | Valor |
|---|---|
| Registros con ambos campos | 484 |
| Ratio adjudicado/base (mediana) | 0.8597 |
| Adjudicado > 110% base | 3 (0.6%) |
| Adjudicado < 10% base (sospechoso) | 125 (25.8%) |

## 10. Integridad — reglas de negocio

| ID | Regla | Severidad | Violaciones | % |
|---|---|---|---|---|
| R01 | Proceso marcado como adjudicado pero sin proveedor adjudicado registrado | Alto | 0 | 0.00% |
| R02 | Precio base igual a cero o negativo (valor imposible para un presupuesto) | Alto | 184 | 3.68% |
| R03 | Fecha de última publicación ANTERIOR a la fecha de publicación inicial | Alto | 0 | 0.00% |
| R04 | Proceso con apertura 'Cerrado' pero sin estado del procedimiento definido | Medio | 0 | 0.00% |
| R05 | Hay ofertas recibidas pero cero proveedores manifestaron interés (inverso de lo esperado) | Medio | 22 | 0.44% |
| R06 | Duración del contrato igual a cero o negativa | Medio | 345 | 6.90% |
| R07 | Proceso activo (estado Abierto) sin URLProceso — no se puede enlazar desde el dashboard | Alto | 0 | 0.00% |
| R08 | Registros sin ID del Proceso (clave primaria del hecho vacía) | Crítico | 0 | 0.00% |
| R09 | Código UNSPSC con formato distinto a 'V<n>.XXXXXXXX' (SECOP usa prefijo 'V1.' + 8 dígitos, ej. 'V1.80111500') | Medio | 52 | 1.04% |
