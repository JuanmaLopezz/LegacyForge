# Operación en biblioteca de prueba

Completar con ticket, propietario, versión IBM i, perfil mínimo, biblioteca, programa, cola de trabajos y dependencia de journaling. Registrar la autorización del operador y la ventana elegida.

1. Contrastar biblioteca, lista de bibliotecas, CCSID y copia de recuperación contra el manifiesto.
2. Verificar entradas sintéticas y clave de idempotencia. Confirmar si el trabajo ya se completó.
3. Identificar el trabajo mediante número, usuario y nombre. Registrar mensajes de escape, job log y spool.
4. Conciliar registros, importes decimales y estado de la unidad de trabajo.
5. Ante fallo, identificar último commit válido, evaluar rollback y autorizar recuperación antes de repetir.

| Evidencia | Esperado | Observado | Responsable |
|---|---|---|---|
| Job log y estado final | Sin mensajes de escape pendientes | | |
| Reconciliación | Totales de control coincidentes | | |
| Reejecución | Sin duplicados | | |
