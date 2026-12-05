# Enrutador de tareas y dependencias

**Arranque:** START → GOAL + STATE + ROUTER + POLICY. Después, solo las filas aplicables. `modules/` contiene especificaciones bajo demanda. Los IDs son estables; las letras A indican tareas del camino crítico, E ampliaciones. Leer secciones adicionales por dependencia real, no por rutina. M01 § C1–C3 es contrato de interfaces; consultar al modificar interfaces, no al editar documentación sin cambios de contrato.

| ID | Trabajo | Módulos a cargar | Depende de |
|---|---|---|---|
| A0 | Inventario, baseline, auditoría, propiedad | M00; M07 § S1; M10 § O1 | — |
| A1 | Arquitectura, empaquetado base, contratos | M01 | A0 |
| A2 | Corregir IBM i y agentes base | M02; M03; M07 § S3 | A1 |
| A3 | Motor único: ingesta, almacenamiento y recuperación | M04; M01 § C1; M07 § S2 | A1 |
| A4 | CLI, MCP local, integración cliente | M05; M01 § C1–C2; M07 § S2 | A2, A3 |
| A5 | Índice estático COBOL y grafo básico | M06; M01 § C3 | A1 |
| A6 | Workflow vertical de impacto/diseño, validaciones y evidencias | M03 § W; M05 § T; M06; M01 § C2–C3 | A4, A5 |
| A7 | QA integrada, CI, evaluación y seguridad | M08; M07 | A6 |
| A8 | Documentación, paquete instalable, revisión open source | M10; M08 § Q4 | A7 |
| A9 | Gate final y evidencia de impacto | M11; M12 | A8 |
| E1 | API REST completa, UI, Docker y n8n | M09; M04; M07 § S2 | A3, A4 |
| E2 | Proveedores LLM y observabilidad avanzada | M09 § P; M04 § K5; M07 § S2 | A3 |
| E3 | Análisis de dialectos, grafo y workflows ampliados | M06; M03 | A6 |
| E4 | Distribución pública, PyPI, plugin y adopción | M10; M11 | A9 + aprobación humana |

## Enrutamiento por incidencia
- Error en citas, ingesta, deduplicación, búsqueda: M04, M07 § S2, pruebas afectadas M08.
- Error de comandos o herramientas de plataforma: M02; para la ejecución cliente, M05.
- Error de delegación, permisos de agentes o workflows: M03 + M07 § S2.
- Error de dependencias o resolución de símbolos: M06 + M08 § Q2.
- Cambio de contrato: M01 y módulos consumidores directamente afectados.
- Cambio de UI/API/proveedor: M09 + M07 § S2; M04/M05 solo si se afecta el contrato.
- Licencia, filtración, titularidad: M07 § S1 + M10 § O1; parar publicación.
- Publicación, participación comunitaria y métricas: M10 + M11; nunca alterar métricas.

## Regla de continuación
A2, A3 y A5 son paralelizables después de A1 si sus escrituras son disjuntas; por defecto trabajar secuencialmente. Toda tarea marcada DONE requiere evidencia y gate superado. No conviertas una ampliación E en requisito de MVP salvo dependencia demostrada; conserva todas las E pendientes en el backlog. Si una tarea está bloqueada, documenta y toma otra desbloqueada. No declares A9 cerrado con gates sin evidencia.
