# Runbook de Operaciones: [NOMBRE DEL PROGRAMA/JOB]

| Campo | Valor |
|-------|-------|
| Documento | RB-[SISTEMA]-[NÚMERO] |
| Versión | 1.0 |
| Fecha | YYYY-MM-DD |
| Autor | [DOCUMENTALISTA] |
| Audiencia | Operadores, Soporte L1/L2 |
| Ticket | [ID] |

---

## 1. Descripción

Descripción funcional breve del job o programa: qué hace, cuándo se ejecuta
y qué impacto tiene en el negocio.

---

## 2. Programación

| Parámetro | Valor |
|-----------|-------|
| Periodicidad | DIARIA / MENSUAL / ON-DEMAND |
| Horario de inicio | HH:MM (hora local / UTC) |
| Ventana máxima | HH:MM |
| Dependencias previas | Job X debe completar antes |
| Jobs dependientes | Job Y no puede iniciar hasta que este termine |

---

## 3. Información técnica

| Parámetro | Valor |
|-----------|-------|
| Nombre del JOB | XXXXXXXX |
| Dataset JCL | HLQ.PRO.JCL(XXXXXXXX) |
| Loadlib | HLQ.PRO.LOADLIB |
| Fichero entrada | HLQ.PRO.SISTEMA.ENTRADA |
| Fichero salida | HLQ.PRO.SISTEMA.SALIDA |
| DB2 SSID | PROD |
| RACF ID ejecución | RACFIDXX |

---

## 4. Procedimiento de ejecución normal

1. Verificar que los ficheros de entrada están disponibles:
   ```
   TSO LISTCAT LEVEL(HLQ.PRO.SISTEMA.ENTRADA)
   ```

2. Verificar que los jobs dependientes han completado con RC ≤ 4.

3. Someter el JCL:
   ```
   SUB 'HLQ.PRO.JCL(XXXXXXXX)'
   ```

4. Monitorizar en SDSF hasta completar.

5. Verificar RC del job:
   - RC = 0: proceso completado sin errores.
   - RC = 4: warnings — revisar SYSOUT, consultar sección 6.
   - RC ≥ 8: error — seguir procedimiento de la sección 6.

6. Verificar ficheros de salida:
   ```
   TSO LISTCAT LEVEL(HLQ.PRO.SISTEMA.SALIDA)
   ```

---

## 5. Puntos de control y verificación

| Checkpoint | Cómo verificar | Valor esperado |
|------------|----------------|----------------|
| Fichero entrada | LISTCAT | Existe, fecha de hoy |
| RC del job | SDSF ST | 0 o 4 |
| Registros procesados | SYSOUT del job | ≥ 1 registro |
| Fichero salida | LISTCAT | Existe, fecha de hoy |

---

## 6. Procedimiento de resolución de errores

### RC = 4 — Warning

Revisar SYSOUT en busca de mensajes de warning. Normalmente indica registros
rechazados. Documentar el número de rechazos y notificar al responsable de negocio.

### RC = 8 — Error controlado

1. Consultar SYSOUT para identificar el mensaje de error.
2. Identificar el step fallido en SDSF.
3. Consultar la tabla de errores de la sección 7.
4. Aplicar la acción correctora indicada.
5. Re-someter si aplica restart (ver sección 8).

### RC = 12 o ABEND — Error grave

1. **NO re-someter** sin autorización del soporte L2.
2. Guardar el SYSOUT completo.
3. Capturar el dump si existe (SYSUDUMP).
4. Notificar a soporte L2 con la información recogida.
5. Registrar incidencia en el sistema de tickets.

### ABEND S0C7 / S0C1 / S322

| ABEND | Causa habitual | Acción |
|-------|---------------|--------|
| S0C7 | Dato no numérico en campo numérico | Revisar fichero entrada |
| S0C1 | Operación inválida / puntero nulo | Escalar a L2 |
| S322 | Timeout CPU | Verificar volumen, escalar a L2 |
| S806 | Módulo no encontrado en loadlib | Verificar pase, escalar a L2 |

---

## 7. Tabla de mensajes de error

| Mensaje | Causa | Acción | Escalado |
|---------|-------|--------|---------|
| ERROR FS=35 | Fichero entrada no existe | Verificar HLQ.PRO.SISTEMA.ENTRADA | L1 |
| SQL ERROR: -904 | Recurso DB2 no disponible | Esperar y re-someter | L2 si persiste |
| ERROR APERTURA SALIDA | Sin espacio en disco | Liberar espacio, re-someter | L2 |

---

## 8. Procedimiento de restart

### Restart desde el inicio
Aplicable cuando no hay checkpoint implementado.

1. Eliminar ficheros de salida creados parcialmente:
   ```
   TSO DELETE 'HLQ.PRO.SISTEMA.SALIDA'
   ```
2. Re-someter el JCL completo.

### Restart desde checkpoint
Aplicable cuando el programa implementa checkpoint/restart.

1. Modificar el JCL añadiendo el parámetro de restart:
   ```jcl
   //STEP010  EXEC PGM=XXXXXXXX,PARM='RESTART=XXXXXXXX'
   ```
2. Re-someter.

---

## 9. Contactos de escalado

| Nivel | Rol | Cuándo contactar |
|-------|-----|-----------------|
| L1 | Operaciones | RC=4, warnings, dudas procedimentales |
| L2 | Soporte técnico | RC≥8, ABEND, problemas de rendimiento |
| L3 | Desarrollo ([LÍDER TÉCNICO]) | Bugs confirmados, cambios urgentes |
| DBA | Administración DB2 | Errores SQL -904, -911, tablespaces |

---

## Historial de cambios

| Versión | Fecha | Autor | Descripción |
|---------|-------|-------|-------------|
| 1.0 | YYYY-MM-DD | [DOCUMENTALISTA] | Versión inicial |
