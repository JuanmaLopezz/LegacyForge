# Plan de pruebas IBM i

Identificar ticket, versión, bibliotecas aisladas, PF/LF o tablas, programas y DSPF aplicables. Preparar datos sintéticos y documentar el estado inicial. Registrar herramientas, resultados reales, mensajes, SQLSTATE y FILE STATUS.

| Caso | Entrada | Resultado esperado | Evidencia |
|---|---|---|---|
| Primer y último registro | Un PF con dos filas distintas | Ambas se procesan una vez | |
| Entrada vacía | Cero filas | Fin normal | |
| Apertura fallida | Objeto de prueba ausente | Error propagado | |
| Error SQL | Fallo simulado en unidad de trabajo | Diagnóstico preservado y rollback según contrato | |
| Reinicio | Repetición del ticket | Sin efectos duplicados | |

QA registra resultados y límites de la prueba. El operador autoriza cualquier ejecución de laboratorio.
