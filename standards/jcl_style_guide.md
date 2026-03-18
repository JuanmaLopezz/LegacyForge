# Guía de Estilo JCL — Agencia COBOL/DB2 Bancario

Versión: 1.0 | Fecha: 2024-01-01 | Autor: [ESTÁNDARES]

---

## 1. Cabecera obligatoria del JOB

```jcl
//*----------------------------------------------------------------*
//* JOB     : <JOBNAME>                                            *
//* PROGRAMA: <nombre del programa principal>                      *
//* FUNCION : <descripción breve>                                  *
//* AUTOR   : <agente o desarrollador>                             *
//* FECHA   : YYYY-MM-DD                                          *
//* VERSION : X.Y                                                  *
//*----------------------------------------------------------------*
//* ENTRADAS:                                                      *
//*   DD <nombre> : <dsn>                                          *
//* SALIDAS:                                                       *
//*   DD <nombre> : <dsn>                                          *
//*----------------------------------------------------------------*
```

---

## 2. Naming conventions

### 2.1 Nombre del JOB (JOBNAME)
Formato: `<SIGLA><TIPO><NNNNN>` — 8 caracteres máximo.

| Posición | Contenido | Ejemplo |
|----------|-----------|---------|
| 1–3 | Sigla de entidad | `BEJ` |
| 4 | Tipo: B=Batch, C=CICS, U=Utilitario | `B` |
| 5–8 | Número secuencial | `0010` |

Ejemplo: `BEJB0010`

### 2.2 Nombre de STEP
Formato: `STEP<NNN>` donde NNN = número de 3 dígitos.

- `STEP010`, `STEP020`, `STEP030`... (incrementos de 10).
- Steps utilitarios: `SORT010`, `IEBG010`, etc.

### 2.3 Nombres de DD
- Nombres en mayúsculas, hasta 8 caracteres.
- DDs estándar: `SYSOUT`, `SYSPRINT`, `SYSIN`, `STEPLIB`.
- DDs de datos: nombre descriptivo del fichero.

---

## 3. Parámetros del JOB statement

```jcl
//JOBNAME  JOB  (CUENTA,PROYECTO),
//             'DESCRIPCION MAX 20 CHARS',
//             CLASS=A,
//             MSGCLASS=X,
//             MSGLEVEL=(1,1),
//             NOTIFY=&SYSUID,
//             REGION=0M
```

- `REGION=0M` siempre (evitar límites de memoria arbitrarios).
- `MSGLEVEL=(1,1)` para incluir mensajes de JCL en el output.
- `NOTIFY=&SYSUID` para notificación al submitter.

---

## 4. Cabecera obligatoria por STEP

```jcl
//*----------------------------------------------------------------*
//* STEP <NNN> — <descripción breve de la función del step>       *
//*----------------------------------------------------------------*
```

---

## 5. Gestión de datasets

### 5.1 Datasets permanentes

```jcl
//DD1      DD  DSN=HLQ.ENTORNO.SISTEMA.NOMBRE,
//             DISP=SHR
```

### 5.2 Datasets nuevos

```jcl
//DD2      DD  DSN=HLQ.ENTORNO.SISTEMA.SALIDA,
//             DISP=(NEW,CATLG,DELETE),
//             UNIT=SYSDA,
//             SPACE=(CYL,(10,5),RLSE),
//             DCB=(RECFM=FB,LRECL=100,BLKSIZE=0)
```

- `BLKSIZE=0`: dejar que z/OS calcule el blocksize óptimo.
- `RLSE`: liberar espacio no usado.
- `DELETE` en la disposición de error: evitar datasets huérfanos.

### 5.3 Datasets temporales (solo para paso de datos entre steps)

```jcl
//TEMP     DD  DSN=&&TEMPORAL,
//             DISP=(NEW,PASS,DELETE),
//             UNIT=SYSDA,
//             SPACE=(CYL,(1,1))
```

---

## 6. Condiciones de paso (COND)

Semántica: `COND=(n,op,STEP)` = "si el RC de STEP es `op` a `n`, saltarse este step".

```jcl
//STEP020  EXEC PGM=PROG002,
//             COND=(8,LT,STEP010)    <- si STEP010 RC < 8, saltarse
```

Alternativa recomendada (IF/THEN/ELSE en JES2 modernos):

```jcl
// IF (STEP010.RC = 0) THEN
//STEP020  EXEC PGM=PROG002
// ELSE
//STEP020X EXEC PGM=IEFBR14
// ENDIF
```

---

## 7. STEPLIB y JOBLIB

- Usar `STEPLIB` por step cuando los módulos difieren entre steps.
- Usar `JOBLIB` solo si **todos** los steps usan la misma librería.
- Siempre especificar la loadlib del entorno, nunca hardcodear paths de producción en JCL de desarrollo.

---

## 8. Reglas de seguridad JCL

- **Prohibido**: passwords en JCL (`PASSWORD=` en DD o PARM).
- Credenciales: usar RACF keyring o `AUTHID` de DB2.
- Sin `RACF=BYPASS` salvo autorización expresa del [SEGURIDAD].
- Datasets de salida: `DISP=(NEW,CATLG,DELETE)` — nunca `KEEP` en error si contienen datos parciales.

---

## 9. SORT (DFSORT/SYNCSORT)

```jcl
//SORT010  EXEC PGM=SORT
//SYSOUT   DD  SYSOUT=*
//SORTIN   DD  DSN=...,DISP=SHR
//SORTOUT  DD  DSN=...,DISP=(NEW,CATLG,DELETE),...
//SYSIN    DD  *
  SORT FIELDS=(1,10,CH,A,11,5,ZD,D)
  INCLUDE COND=(20,1,CH,EQ,C'A')
/*
```

---

## 10. Checklist de revisión [ESTÁNDARES]

```
[ ] Cabecera de JOB presente y completa
[ ] Nombre de JOB sigue convención <SIGLA><TIPO><NNNNN>
[ ] Steps numerados STEP010, STEP020...
[ ] Cabecera de comentario en cada STEP
[ ] REGION=0M especificado
[ ] BLKSIZE=0 en datasets nuevos
[ ] Sin passwords en JCL
[ ] Datasets temporales con DISP=(NEW,PASS,DELETE)
[ ] COND o IF/THEN/ELSE correctamente especificados
[ ] STEPLIB/JOBLIB apuntan al entorno correcto
[ ] SYSOUT especificado en todos los steps
```
