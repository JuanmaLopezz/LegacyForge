# Guía de Estilo ILE COBOL — Agencia COBOL/CL/DB2 IBM i (AS/400)

Versión: 1.1 | Fecha: 2024-01-01 | Autor: [ESTÁNDARES]

---

## 1. Estructura del programa

### 1.1 Orden de las divisiones presentes
```
IDENTIFICATION DIVISION
ENVIRONMENT DIVISION
DATA DIVISION
PROCEDURE DIVISION
```

### 1.2 Cabecera obligatoria
```cobol
      *----------------------------------------------------------------*
      * PROGRAMA : <10 chars máx, mayúsculas>                         *
      * SISTEMA  : <nombre del sistema>                                *
      * FUNCION  : <descripción de una línea>                          *
      * AUTOR    : <agente o nombre del desarrollador>                 *
      * FECHA    : YYYY-MM-DD                                          *
      * VERSION  : X.Y                                                 *
      * COMPILA  : CRTSQLCBLI / CRTBNDCBL  <LIB>/<NOMBRE>            *
      *----------------------------------------------------------------*
      * MODIFICACIONES:                                                *
      * FECHA       AUTOR         DESCRIPCION                          *
      * ----------- ------------- ------------------------------------ *
      *----------------------------------------------------------------*
```

---

## 2. Uso de columnas

| Columnas | Uso |
|----------|-----|
| 1–6 | Área de secuencia (dejar en blanco) |
| 7 | Indicador: `*` comentario, `-` continuación |
| 8–11 | Área A: DIVISION, SECTION, párrafos nivel 01/77/88 |
| 12–72 | Formato fijo, área B: sentencias y datos nivel > 01 |
| 73–80 | Identificación (opcional) |

---

## 3. Naming conventions

### 3.1 Nombres de datos

| Área | Prefijo | Ejemplo |
|------|---------|---------|
| WORKING-STORAGE general | `WS-` | `WS-FECHA-PROCESO` |
| WORKING-STORAGE numérica | `WN-` | `WN-TOTAL-IMPORTE` |
| LINKAGE SECTION | `LS-` | `LS-PARAMETRO` |
| FILE SECTION entrada | `IN-` | `IN-REGISTRO-CLIENTE` |
| FILE SECTION salida | `OUT-` | `OUT-REGISTRO-SALIDA` |
| Switches / flags | `SW-` | `SW-FIN-FICHERO` |
| Variables DB2 host | `WS-` + nombre campo | `WS-NUM-CUENTA` |
| Indicadores nulo DB2 | `WS-IND-` + campo | `WS-IND-SALDO` |

### 3.2 Nombres de párrafos

Formato: `NNNN-NOMBRE-DESCRIPTIVO` donde `NNNN` es un número de 4 dígitos.

| Rango | Uso |
|-------|-----|
| 0000 | Párrafo principal (MAIN) |
| 1000–1999 | Inicialización |
| 2000–2999 | Lectura de entradas |
| 3000–6999 | Lógica de negocio |
| 7000–7999 | Escritura de salidas |
| 8000–8999 | Manejo de errores |
| 9000–9799 | Finalización |
| 9800–9899 | Cierre y fin normal |
| 9900–9999 | ABEND y errores fatales |

Cada párrafo debe terminar con un párrafo de salida:
```cobol
       NNNN-NOMBRE-DESCRIPTIVO-EXIT.
           EXIT.
```

### 3.3 Nombres de ficheros y FD

- Nombres en mayúsculas, guiones como separadores.
- FD: `FICHERO-<TIPO>-<NOMBRE>` (ej: `FICHERO-ENTRADA-CLIENTES`).
- Registro: usar prefijo `IN-` o `OUT-`.

---

## 4. Indentación

- Nivel 01: columna 8 (área A).
- Niveles 02–49: incremento de 4 espacios desde el nivel padre.
- PROCEDURE DIVISION: sentencias desde columna 12 (área B).
- Continuación de sentencias largas: alinear con el operando.

```cobol
       01  WS-AREA-CLIENTE.
           05  WS-COD-CLIENTE          PIC 9(10).
           05  WS-NOMBRE-CLIENTE       PIC X(40).
           05  WS-DATOS-FINANCIEROS.
               10  WS-SALDO            PIC S9(13)V99 COMP-3.
               10  WS-LIMITE-CREDITO   PIC S9(13)V99 COMP-3.
```

---

## 5. Tipos de datos

| Uso | Tipo recomendado |
|-----|-----------------|
| Importes monetarios | `PIC S9(13)V99 COMP-3` |
| Contadores | `PIC 9(9) COMP` |
| Índices | `PIC S9(9) COMP` |
| Texto variable | `PIC X(n)` |
| Fechas (ISO) | `PIC X(10)` (YYYY-MM-DD) |
| Indicadores S/N | `PIC X VALUE 'N'` con cláusulas 88 |

---

## 6. Construcciones prohibidas

| Construcción | Motivo | Alternativa |
|---|---|---|
| `ALTER` | Obsoleto, mantenimiento imposible | Reestructurar lógica |
| `GO TO` libre | Código espagueti | `GO TO <párrafo>-EXIT` solo |
| `NEXT SENTENCE` | Ambiguo | `CONTINUE` |
| `COMPUTE` sin `ON SIZE ERROR` | Posible truncado silencioso | Añadir `ON SIZE ERROR` |
| Variables no inicializadas | Datos basura | `INITIALIZE` o `VALUE` |
| `MOVE SPACES TO ALL` | No estándar | `INITIALIZE WS-AREA` |
| Literales mágicos | Mantenimiento difícil | Constantes con cláusula 88 o nivel 77 |
| `BLOCK CONTAINS` en IBM i | IBM i lo gestiona automáticamente | Omitir el parámetro |
| OPM COBOL (`CRTOBJPGM`) | Modelo obsoleto | ILE COBOL con `CRTBNDCBL`/`CRTSQLCBLI` |
| `CALL 'ILBOABN0'` | Específico z/OS, no existe en IBM i | `MOVE 12 TO RETURN-CODE` + `STOP RUN` |

---

## 7. Manejo de errores

### File Status
```cobol
           EVALUATE WS-FS-ENTRADA
               WHEN '00'   CONTINUE
               WHEN '10'   SET FIN-ENTRADA TO TRUE
               WHEN OTHER  PERFORM 9900-ABEND
           END-EVALUATE
```

### SQL (en PROCEDURE DIVISION)
```cobol
           EVALUATE TRUE
               WHEN SQLCODE = 0      CONTINUE
               WHEN SQLCODE = +100   SET WS-FIN-CURSOR TO TRUE
               WHEN OTHER            PERFORM 9000-DB2-ERROR
           END-EVALUATE
```

---

## 8. Comentarios

- Cabecera de programa: **obligatoria** (ver sección 1.2).
- Cabecera de sección: recomendada con línea separadora de asteriscos.
- Comentario de párrafo: breve descripción de la responsabilidad.
- Comentario de línea: solo para lógica no evidente.
- **Prohibido**: comentarios desactualizados o que repiten el código.

---

## 9. COPY statements

- Usar `COPY` con nombre explícito, sin `REPLACING` salvo necesidad justificada.
- Ubicación: WORKING-STORAGE para datos, LINKAGE para parámetros de llamada.
- Nombre del copybook: 8 chars máximo, sin extensión en el `COPY`.

---

## 10. Checklist de revisión [ESTÁNDARES]

```
[ ] Cabecera de programa presente y completa
[ ] Divisiones necesarias en orden correcto
[ ] Naming conventions correctas (WS-, WN-, IN-, OUT-, SW-)
[ ] Párrafos numerados con sufijo -EXIT
[ ] Sin ALTER, GO TO libre, NEXT SENTENCE
[ ] COMPUTE con ON SIZE ERROR
[ ] File Status evaluado después de cada I/O
[ ] SQLCODE evaluado después de cada SQL
[ ] Sin literals mágicos
[ ] Indentación correcta (área A/B)
[ ] Comentarios de cabecera presentes
[ ] Sin passwords ni datos sensibles hardcoded
```
