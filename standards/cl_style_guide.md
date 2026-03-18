# Guía de Estilo CL (Control Language) — Agencia COBOL/CL/DB2 IBM i

Versión: 1.0 | Fecha: 2024-01-01 | Autor: [ESTÁNDARES]

---

## 1. Estructura del programa CL

### 1.1 Orden obligatorio
```
PGM  [PARM(...)]
  DCL (declaraciones de variables)
  MONMSG global (si aplica)
  Lógica de negocio
  GOTO FIN (antes del bloque ERROR)
ERROR:
  Tratamiento de error
FIN:
  DLTOVR y limpieza
ENDPGM
```

### 1.2 Cabecera obligatoria
```cl
/************************************************************/
/* PROGRAMA CL  : <10 chars, mayúsculas>                    */
/* SISTEMA      : <nombre del sistema>                      */
/* FUNCION      : <descripción de una línea>                */
/* AUTOR        : <agente o nombre del desarrollador>       */
/* FECHA        : YYYY-MM-DD                                */
/* VERSION      : X.Y                                       */
/* COMPILAR CON : CRTCLPGM PGM(<LIB>/<NOMBRE>) ...         */
/************************************************************/
/* MODIFICACIONES:                                          */
/* FECHA       AUTOR         DESCRIPCION                    */
/* ----------- ------------- ------------------------------ */
/************************************************************/
```

---

## 2. Naming conventions

### 2.1 Nombres de variables CL

| Tipo | Prefijo | Ejemplo |
|------|---------|---------|
| Parámetro | `&` + nombre | `&ENTORNO` |
| Variable char | `&` + nombre | `&LIBRARY` |
| Variable numérica | `&N` + nombre | `&NRECORDS` |
| Variable lógica (*LGL) | `&SW` + nombre | `&SWOK` |
| Variable mensaje | `&MSG` + nombre | `&MSGDTA` |
| ID de mensaje | `&MSGID` | `&MSGID` |

Regla general: variables en mayúsculas, máximo 10 caracteres.

### 2.2 Nombres de programas CL

| Uso | Sufijo | Ejemplo |
|-----|--------|---------|
| Compilación | `CMP` | `BCOBP001CMP` |
| Ejecución/lanzamiento | `EJC` | `BCOBP001EJC` |
| Programación (schedule) | `SCH` | `BCOBP001SCH` |
| Utilidad | sin sufijo o `UTL` | `BJMUTL001` |

---

## 3. Declaración de variables (DCL)

```cl
/* Agrupar por tipo y propósito */
/* Variables de entorno */
DCL        VAR(&ENTORNO)   TYPE(*CHAR)  LEN(4)
DCL        VAR(&OBJLIB)    TYPE(*CHAR)  LEN(10)

/* Variables de control */
DCL        VAR(&SWOK)      TYPE(*LGL)   VALUE('1')
DCL        VAR(&NRECORDS)  TYPE(*DEC)   LEN(9 0) VALUE(0)

/* Variables de mensajería */
DCL        VAR(&MSGDTA)    TYPE(*CHAR)  LEN(200)
DCL        VAR(&MSGID)     TYPE(*CHAR)  LEN(7)
```

- Declarar **todas** las variables al inicio, antes de cualquier comando.
- Agrupar por funcionalidad con comentario separador.
- Inicializar siempre que sea posible con `VALUE(...)`.

---

## 4. Manejo de errores

### 4.1 MONMSG global (obligatorio)
```cl
MONMSG     MSGID(CPF0000 MCH0000) EXEC(GOTO CMDLBL(ERROR))
```
- Siempre al principio, después de los DCL.
- Captura todos los errores CPF y MCH.

### 4.2 MONMSG local (para errores esperados)
```cl
DLTPGM     PGM(&OBJLIB/&PGMNAME)
MONMSG     MSGID(CPF2105)    /* Objeto no existe — ignorar */
```

### 4.3 Bloque ERROR estándar
```cl
ERROR:
    RCVMSG     MSGTYPE(*EXCP) MSGDTA(&MSGDTA) MSGID(&MSGID)
    SNDPGMMSG  MSGID(CPF9898) MSGF(QCPFMSG) +
               MSGDTA('ERROR EN ' *CAT &PGMNAME *CAT +
                      ': ' *CAT &MSGID *CAT ' ' *CAT &MSGDTA) +
               MSGTYPE(*ESCAPE)
```
- `MSGTYPE(*ESCAPE)` re-lanza el error al programa llamante.
- Registrar siempre el MSGID y datos del error.

---

## 5. Lanzamiento de trabajos (SBMJOB)

```cl
SBMJOB     CMD(CALL PGM(<OBJLIB>/<PGMNAME>)) +
           JOB(<JOBNAME>) +
           JOBQ(QBATCH) +
           OUTQ(*USRPRF) +
           MSGQ(*USRPRF) +
           JOBPTY(5) +
           LOG(4 00 *SECLVL) +
           ACGCDE(<CODIGO_CONTABLE>)
```

- Especificar siempre `JOB(...)` para facilitar el seguimiento en WRKACTJOB.
- `LOG(4 00 *SECLVL)` para capturar todos los mensajes en el registro de trabajo.
- `ACGCDE(...)` para imputación de coste por entorno.

---

## 6. Sobreescrituras de fichero (OVRDBF)

```cl
/* Sobreescritura antes de llamar al programa */
OVRDBF     FILE(PFENTRAD) TOFILE(&DATLIB/PFENTRAD)
OVRDBF     FILE(PFENTSAL) TOFILE(&DATLIB/PFENTSAL)

CALL       PGM(&OBJLIB/&PGMNAME)

/* Eliminar sobreescrituras siempre */
DLTOVR     FILE(*ALL)
```

- **Obligatorio** eliminar sobreescrituras con `DLTOVR FILE(*ALL)` al finalizar.
- Aplicar en el bloque FIN, no solo en el camino feliz.

---

## 7. Gestión de la lista de bibliotecas

```cl
/* Añadir al inicio (mayor prioridad) */
ADDLIBLE   LIB(&OBJLIB)  POSITION(*FIRST)

/* Añadir al final */
ADDLIBLE   LIB(&DATLIB)  POSITION(*LAST)

/* Verificar existencia antes de añadir */
CHKOBJ     OBJ(&OBJLIB) OBJTYPE(*LIB)
MONMSG     MSGID(CPF9801) EXEC(DO)
    SNDPGMMSG MSG('Biblioteca ' *CAT &OBJLIB *CAT ' no existe') +
              MSGTYPE(*ESCAPE)
ENDDO
ADDLIBLE   LIB(&OBJLIB)
```

---

## 8. Compilación de programas COBOL

### Con SQL embebido (CRTSQLCBLI)
```cl
CRTSQLCBLI OBJ(&OBJLIB/&PGMNAME) +
           SRCFILE(&SRCLIB/QCBLLESRC) +
           SRCMBR(&PGMNAME) +
           COMMIT(*NONE) +
           OBJTYPE(*PGM) +
           TGTRLS(*CURRENT) +
           DBGVIEW(*SOURCE) +
           OUTPUT(*PRINT) +
           TOSRCFILE(*NONE)
```

### Sin SQL (CRTBNDCBL)
```cl
CRTBNDCBL  PGM(&OBJLIB/&PGMNAME) +
           SRCFILE(&SRCLIB/QCBLLESRC) +
           SRCMBR(&PGMNAME) +
           DBGVIEW(*SOURCE) +
           TGTRLS(*CURRENT) +
           ACTGRP(*CALLER) +
           OPTIMIZE(*FULL) +
           OUTPUT(*PRINT)
```

---

## 9. Construcciones prohibidas

| Construcción | Motivo | Alternativa |
|---|---|---|
| `GOTO` libre (no a ERROR/FIN) | Flujo impredecible | Reestructurar con IF/DO/ENDDO |
| Variables sin declarar (DCL) | Error en tiempo de compilación | Declarar todo |
| `MONMSG` sin acción específica | Errores silenciosos | Especificar EXEC() |
| Passwords en variables CL | Seguridad — visible en spool | Usar `QSYS/QUSRJOBI` o *SECOFR |
| `*ALL` en DLTOVR cuando no corresponde | Eliminar sobreescrituras ajenas | `DLTOVR FILE(<nombre>)` |

---

## 10. Checklist de revisión [ESTÁNDARES]

```
[ ] Cabecera presente y completa (programa, función, autor, fecha)
[ ] Instrucción de compilación en la cabecera
[ ] Todas las variables declaradas con DCL
[ ] MONMSG global al inicio (CPF0000 MCH0000)
[ ] Bloque ERROR con RCVMSG + SNDPGMMSG *ESCAPE
[ ] DLTOVR FILE(*ALL) en el bloque FIN
[ ] SBMJOB con JOB() y LOG() especificados
[ ] Sin passwords ni datos sensibles en variables CL
[ ] Lógica de entorno parametrizada (no hardcoded)
[ ] Nombre de programa según convención (sufijo CMP/EJC/SCH)
[ ] Comentarios en español y descriptivos
[ ] Longitud de línea <= 72 caracteres útiles
```
