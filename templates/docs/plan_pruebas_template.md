# Plan de Pruebas: [NOMBRE DEL COMPONENTE]

| Campo | Valor |
|-------|-------|
| Documento | PP-[SISTEMA]-[NÚMERO] |
| Versión | 1.0 |
| Fecha | YYYY-MM-DD |
| Autor | [QA] |
| Estado | BORRADOR / EN EJECUCIÓN / CERRADO |
| Ticket | [ID del requerimiento] |
| Especificación base | ET-[SISTEMA]-[NÚMERO] |

---

## 1. Alcance de las pruebas

### Incluido
- [Funcionalidad 1]
- [Funcionalidad 2]

### Excluido
- [Funcionalidad excluida]

---

## 2. Entorno de pruebas

| Parámetro | Valor |
|-----------|-------|
| Entorno | INT |
| LPAR | [LPAR_INT] |
| DB2 SSID | [SSID_INT] |
| CICS APPLID | [APPLID_INT] (si aplica) |
| Loadlib | HLQ.INT.LOADLIB |
| JCL | HLQ.INT.JCL(XXXXXXXX) |

---

## 3. Datos de prueba

> **IMPORTANTE**: Todos los datos de prueba deben estar pseudonimizados.
> Nunca usar datos reales de clientes en entornos no productivos.

| Dataset | Descripción | Nº registros | Cómo cargar |
|---------|-------------|--------------|-------------|
| HLQ.INT.TEST.ENTRADA | Fichero de entrada de prueba | 100 | Script IEBGENER |

### Script de carga (si aplica)

```jcl
//CARGDAT  EXEC PGM=IEBGENER
//SYSUT1   DD  DSN=HLQ.INT.TEST.ENTRADA,DISP=SHR
//SYSUT2   DD  DSN=HLQ.INT.PRUEBAXXXX,DISP=(NEW,CATLG,DELETE),...
//SYSPRINT DD  SYSOUT=*
//SYSIN    DD  DUMMY
```

---

## 4. Casos de prueba

### 4.1 Pruebas positivas (flujo normal)

| ID | Descripción | Datos entrada | Resultado esperado | RC esperado |
|----|-------------|---------------|-------------------|-------------|
| PROG-TC-001-POS | Proceso OK con N registros | fichero con 50 rgs válidos | 50 rgs en salida | 0 |
| PROG-TC-002-POS | Fichero vacío | fichero vacío | 0 rgs, warning | 4 |

### 4.2 Pruebas negativas (manejo de errores)

| ID | Descripción | Datos entrada | Resultado esperado | RC esperado |
|----|-------------|---------------|-------------------|-------------|
| PROG-TC-010-NEG | Registro con importe inválido | 1 rg con importe negativo | rg rechazado, log error | 8 |
| PROG-TC-011-NEG | DB2 sin respuesta | Mock error SQL | ABEND controlado | 12 |

### 4.3 Pruebas de frontera

| ID | Descripción | Datos entrada | Resultado esperado | RC esperado |
|----|-------------|---------------|-------------------|-------------|
| PROG-TC-020-BND | Importe máximo (999999999999.99) | 1 rg importe máximo | proceso OK | 0 |
| PROG-TC-021-BND | Importe = 0 | 1 rg importe cero | rg rechazado | 4 |

### 4.4 Pruebas de rendimiento

| ID | Descripción | Volumen | SLA esperado | Resultado |
|----|-------------|---------|--------------|-----------|
| PROG-TC-030-PER | Volumen productivo | 1.000.000 rgs | Elapsed < 30 min | — |

---

## 5. Ejecución y resultados

| ID | Fecha ejecución | Resultado | Observaciones | Estado |
|----|----------------|-----------|---------------|--------|
| PROG-TC-001-POS | — | — | — | PENDIENTE |
| PROG-TC-002-POS | — | — | — | PENDIENTE |

---

## 6. Defectos encontrados

| # | ID caso | Severidad | Descripción | Reproducción | Asignado a | Estado |
|---|---------|-----------|-------------|--------------|------------|--------|
| 1 | | ALTA/MEDIA/BAJA | | | | ABIERTO |

### Clasificación de severidades
- **BLOQUEANTE**: impide continuar la ejecución de pruebas.
- **ALTA**: funcionalidad principal incorrecta.
- **MEDIA**: funcionalidad secundaria incorrecta.
- **BAJA**: cosmético o mejora menor.

---

## 7. Criterios de aceptación

- [ ] 100% de casos positivos ejecutados con PASS.
- [ ] 0 defectos BLOQUEANTES o ALTOS abiertos.
- [ ] Rendimiento dentro de SLA para volumen productivo.
- [ ] Informe de [ESTÁNDARES] en estado CONFORME.
- [ ] Informe de [SEGURIDAD] en estado APROBADO.

---

## 8. Decisión final

| Decisión | GO / NO-GO |
|----------|-----------|
| Justificación | |
| Firmado por | [QA] |
| Fecha | YYYY-MM-DD |

---

## Historial de cambios

| Versión | Fecha | Autor | Descripción |
|---------|-------|-------|-------------|
| 1.0 | YYYY-MM-DD | [QA] | Versión inicial |
