# Guía de Estilo SQL/DB2 for i — Agencia COBOL/CL/DB2 IBM i (AS/400)

Versión: 1.1 | Fecha: 2024-01-01 | Autor: [ESTÁNDARES]

---

## 1. Reglas generales

### 1.1 SQL estático obligatorio

Todo SQL en programas de producción debe ser **embebido estático**. El uso de
`PREPARE` / `EXECUTE` (SQL dinámico) requiere justificación explícita aprobada
por [ARQUITECTO].

### 1.2 Nombres de objetos

- Siempre calificar con esquema: `ESQUEMA.TABLA`, nunca `TABLA` sola.
- Nombres en mayúsculas.
- Sin `SELECT *` — listar siempre las columnas explícitamente.

### 1.3 Formato de sentencias embebidas

```cobol
           EXEC SQL
               SELECT COL1,
                      COL2,
                      COL3
               INTO   :WS-COL1,
                      :WS-COL2,
                      :WS-COL3
               FROM   ESQUEMA.TABLA
               WHERE  CLAVE = :WS-CLAVE
               WITH UR
           END-EXEC
```

- Una columna por línea en `SELECT` y `INTO`.
- Alinear palabras clave SQL (SELECT, INTO, FROM, WHERE...).
- Indentación base: columna 12.

---

## 2. Declaración de host variables

### 2.1 Ubicación
Siempre en `WORKING-STORAGE SECTION`, agrupadas bajo un nivel 01.

### 2.2 Correspondencia de tipos

| Tipo DB2 | Tipo COBOL |
|----------|-----------|
| `CHAR(n)` | `PIC X(n)` |
| `VARCHAR(n)` | `PIC X(n)` (o 49-level con length) |
| `SMALLINT` | `PIC S9(4) COMP` |
| `INTEGER` | `PIC S9(9) COMP` |
| `BIGINT` | `PIC S9(18) COMP` |
| `DECIMAL(p,s)` | `PIC S9(p-s)V9(s) COMP-3` |
| `DATE` | `PIC X(10)` (formato ISO) |
| `TIMESTAMP` | `PIC X(26)` |

### 2.3 Indicadores de nulo

Para columnas NULLABLE, declarar siempre el indicador:

```cobol
       01  WS-HOST-VARS.
           05  WS-SALDO             PIC S9(13)V99 COMP-3.
           05  WS-IND-SALDO         PIC S9(4) COMP.
```

Uso en SQL:
```cobol
           EXEC SQL
               SELECT SALDO
               INTO   :WS-SALDO :WS-IND-SALDO
               FROM   ESQUEMA.CUENTAS
               WHERE  CUENTA = :WS-CUENTA
           END-EXEC
```

---

## 3. Manejo de cursores

### 3.1 Declaración

```cobol
       WORKING-STORAGE SECTION.
           EXEC SQL
               DECLARE CUR-NOMBRE CURSOR FOR
               SELECT COL1, COL2
               FROM   ESQUEMA.TABLA
               WHERE  CONDICION = :WS-VALOR
               ORDER BY COL1
               FOR FETCH ONLY
           END-EXEC.
```

### 3.2 Ciclo de vida obligatorio

```cobol
       XXXX-ABRIR-CURSOR.
           EXEC SQL OPEN CUR-NOMBRE END-EXEC
           EVALUATE TRUE
               WHEN SQLCODE = 0   CONTINUE
               WHEN OTHER         PERFORM 9000-DB2-ERROR
           END-EVALUATE.

       XXXX-LEER-CURSOR.
           EXEC SQL
               FETCH CUR-NOMBRE
               INTO :WS-COL1, :WS-COL2
           END-EXEC
           EVALUATE TRUE
               WHEN SQLCODE = 0    CONTINUE
               WHEN SQLCODE = +100 SET WS-FIN-CURSOR TO TRUE
               WHEN OTHER          PERFORM 9000-DB2-ERROR
           END-EVALUATE.

       XXXX-CERRAR-CURSOR.
           EXEC SQL CLOSE CUR-NOMBRE END-EXEC.
```

- `CLOSE` es **obligatorio** — siempre cerrar el cursor al terminar.
- En batch con commits parciales: `WITH HOLD` en la declaración.

### 3.3 WITH HOLD en batch

```cobol
           EXEC SQL
               DECLARE CUR-BATCH CURSOR WITH HOLD FOR
               SELECT ...
           END-EXEC.
```

---

## 4. Manejo de SQLCODE

### 4.1 Patrón estándar

```cobol
           EVALUATE TRUE
               WHEN SQLCODE = 0
                   CONTINUE
               WHEN SQLCODE = +100
                   SET WS-FIN-CURSOR TO TRUE
               WHEN SQLCODE = -803
                   MOVE 'DUPLICADO' TO WS-MSG-ERROR
                   PERFORM 8000-ERROR-DUPLICADO
               WHEN OTHER
                   MOVE SQLCODE TO WS-SQLCODE-SAVE
                   PERFORM 9000-DB2-ERROR
           END-EVALUATE
```

### 4.2 Códigos frecuentes

| SQLCODE | Significado | Tratamiento habitual |
|---------|-------------|---------------------|
| 0 | OK | Continuar |
| +100 | NOT FOUND | Fin de cursor o registro no existe |
| -180 | Fecha inválida | Error de datos entrada |
| -803 | Clave duplicada | Error de negocio |
| -904 | Recurso no disponible | Retry o ABEND controlado |
| -911 | Deadlock/timeout | Rollback y retry (máx 3 intentos) |
| -922 | Error de autorización | Escalar a [SEGURIDAD] / DBA IBM i |

---

## 5. COMMIT y control de transacciones

### Batch
- `COMMIT` explícito después de cada unidad lógica de trabajo.
- En batch de alto volumen: commit cada N registros (configurable).
- Nunca hacer `ROLLBACK` sin capturar el SQLCODE/estado en el log.

```cobol
           ADD 1 TO WN-CONTADOR-COMMIT
           IF WN-CONTADOR-COMMIT >= WN-INTERVALO-COMMIT
               EXEC SQL COMMIT END-EXEC
               MOVE 0 TO WN-CONTADOR-COMMIT
           END-IF
```

### Programas interactivos IBM i
- Hacer `EXEC SQL COMMIT` antes de cada lectura de pantalla (EXFMT/READ).
- Esto libera bloqueos y mejora la concurrencia en sistemas de alta carga.
- `EXEC SQL ROLLBACK` ante cualquier error antes de finalizar el programa.

---

## 6. Reglas de rendimiento

- Evitar `LIKE '%texto%'` en columnas indexadas (table scan forzado).
- Preferir `IN (val1, val2)` sobre múltiples `OR`.
- Usar `FETCH FIRST n ROWS ONLY` cuando solo se necesitan N registros.
- Especificar `WITH UR` (Uncommitted Read) en lecturas de solo consulta.
- Revisar EXPLAIN antes de entregar: sin table scans en tablas grandes.

---

## 7. Checklist de revisión [ESTÁNDARES]

```
[ ] Sin SELECT * — columnas explícitas
[ ] Nombres de tabla calificados con esquema
[ ] Host variables en WORKING-STORAGE, nomenclatura WS-
[ ] Indicadores de nulo para columnas NULLABLE
[ ] SQLCODE evaluado después de cada sentencia SQL
[ ] Cursores declarados con FOR FETCH ONLY cuando aplica
[ ] CLOSE cursor siempre presente
[ ] WITH HOLD en cursores de batch con commits parciales
[ ] COMMIT cada N registros en batch de alto volumen
[ ] Sin SQL dinámico sin justificación
[ ] EXPLAIN revisado — sin table scans en tablas > 10K filas
[ ] Sin credenciales hardcoded en SQL o BIND
```
