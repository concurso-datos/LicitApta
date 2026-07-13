# Reporte de Calidad de Datos — SECOP II

> Generado automáticamente — Milestone 1.5. Solo lectura sobre `data/raw/`.

## Resumen de problemas de calidad

| Categoría | Problemas detectados |
|---|---|
| Reglas de integridad CRÍTICAS con violaciones | 0 |
| Reglas de integridad ALTAS con violaciones | 1 |
| Columnas con > 50% nulos semánticos | 13 |
| Columnas completamente vacías | 1 |
| Columnas constantes | 2 |
| Grupos de variantes ortográficas (geografía) | 0 |
| % filas redundantes por snapshots | 1.7% |

## Completitud de campos críticos del scoring

| Campo | % Completo | % Nulo sem. | Estado |
|---|---|---|---|
| `id_del_proceso` | 100.0% | 0.0% | ✅ |
| `conteo_de_respuestas_a_ofertas` | 100.0% | 0.0% | ✅ |
| `respuestas_al_procedimiento` | 100.0% | 0.0% | ✅ |
| `proveedores_que_manifestaron` | 100.0% | 0.0% | ✅ |
| `precio_base` | 100.0% | 0.0% | ✅ |
| `modalidad_de_contratacion` | 100.0% | 0.0% | ✅ |
| `codigo_principal_de_categoria` | 100.0% | 0.0% | ✅ |
| `departamento_entidad` | 93.3% | 6.7% | ✅ |
| `fecha_de_publicacion_del` | 98.6% | 1.4% | ✅ |
| `fecha_de_ultima_publicaci` | 98.6% | 1.4% | ✅ |

## Proxies de competencia — estado de calidad

- `conteo_de_respuestas_a_ofertas`: ✅ **100.0%** completo | 4978 ceros (99.6%)
- `respuestas_al_procedimiento`: ✅ **100.0%** completo | 4426 ceros (88.5%)
- `proveedores_que_manifestaron`: ✅ **100.0%** completo | 5000 ceros (100.0%)
- `proveedores_unicos_con`: ✅ **100.0%** completo | 4439 ceros (88.8%)

## Problemas de calidad geográfica

## Reglas de integridad — detalle

### 🟠 [R01] Proceso marcado como adjudicado pero sin proveedor adjudicado registrado
- Severidad: **Alto**
- Violaciones: **0** (0.00%)

### 🟠 [R02] Precio base igual a cero o negativo (valor imposible para un presupuesto)
- Severidad: **Alto**
- Violaciones: **184** (3.68%)
- Muestra de IDs afectados: `CO1.REQ.6622657, CO1.REQ.296807, CO1.REQ.4340766, CO1.REQ.9001725, CO1.REQ.8360160`

### 🟠 [R03] Fecha de última publicación ANTERIOR a la fecha de publicación inicial
- Severidad: **Alto**
- Violaciones: **0** (0.00%)

### 🟡 [R04] Proceso con apertura 'Cerrado' pero sin estado del procedimiento definido
- Severidad: **Medio**
- Violaciones: **0** (0.00%)

### 🟡 [R05] Hay ofertas recibidas pero cero proveedores manifestaron interés (inverso de lo esperado)
- Severidad: **Medio**
- Violaciones: **22** (0.44%)
- Muestra de IDs afectados: `CO1.REQ.6504622, CO1.REQ.6504622, CO1.REQ.6504622, CO1.REQ.1340038, CO1.REQ.598669`

### 🟡 [R06] Duración del contrato igual a cero o negativa
- Severidad: **Medio**
- Violaciones: **345** (6.90%)
- Muestra de IDs afectados: `CO1.REQ.2085169, CO1.REQ.2211408, CO1.REQ.4389286, CO1.REQ.8830432, CO1.REQ.10112049`

### 🟠 [R07] Proceso activo (estado Abierto) sin URLProceso — no se puede enlazar desde el dashboard
- Severidad: **Alto**
- Violaciones: **0** (0.00%)

### 🔴 [R08] Registros sin ID del Proceso (clave primaria del hecho vacía)
- Severidad: **Crítico**
- Violaciones: **0** (0.00%)

### 🟡 [R09] Código UNSPSC con formato distinto a 'V<n>.XXXXXXXX' (SECOP usa prefijo 'V1.' + 8 dígitos, ej. 'V1.80111500')
- Severidad: **Medio**
- Violaciones: **52** (1.04%)
- Muestra de IDs afectados: `16, 211, 212, 213, 214`
