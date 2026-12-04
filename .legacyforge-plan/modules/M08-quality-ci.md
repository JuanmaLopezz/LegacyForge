# M08 — Pruebas, evaluación y CI (A7)

## Q1. Pruebas
Unitarias, integración, MCP, seguridad, aislamiento, dedup, cambios/reindexación, borrado, recuperación documental, citas verificables, análisis estático y regresión. Fixtures sintéticos PDF/Word/Excel/CSV/texto, COBOL/COPYBOOK/CL/DDS/SQL. CI ordinaria sin credenciales comerciales ni acceso IBM i; dobles de prueba para modelos y servicios externos, test real de retrieval local por separado si necesita modelo. No confundir test simulado con integración real. Probar migración sin sobrescribir originales y errores de persistencia cruzada. Seguridad según M07.

## Q2. Evaluaciones reproducibles
Corpus etiquetado pequeño: preguntas con fuentes exactas, preguntas sin respuesta, instrucciones maliciosas, aristas estáticas esperadas y dinámicas no resueltas. Medir calidad de recuperación (p. ej. recall@k), exactitud de dependencias, validez de citas, latencia, memoria/recursos y reducción de contexto/tokens cuando se pueda medir. Comparar baseline DocuSense/AskMyDocs si viable; mismo corpus y configuración documentada. Reportar modelo, versión, hardware, comando, tamaño, límites y resultados reales. Nunca fabricar porcentajes, cobertura, reducción de coste ni métricas de adopción.

## Q3. CI
GitHub Actions: formato/lint/tipos/tests/auditoría dependencias según estrategia; valorar Ruff, pytest, mypy o equivalentes. Dependencias reproducibles, permisos mínimos de workflow, sin secretos en tests PR, fijar versiones con estrategia de actualización. Evitar CI excesiva; separar checks rápidos y tests costosos opcionales. Registrar fallos y bloqueos honestamente.

## Q4. Empaquetado y gate
Instalación limpia desde paquete/fuente; smoke test CLI → ingesta → búsqueda → MCP → impacto → workflow. Verificar README con pasos reales. Pruebas de instalación sin API key. Guardar comandos, salidas resumidas y enlaces de evidencias; no marcar PASS si no ejecutado. Para A8 verificar build local, metadatos, exclusión de secretos/documentos y contenido de distribución; no publicar. Quality gate A7: suite afectada y end-to-end reproducibles, regresiones relevantes, riesgos críticos mitigados o explícitamente bloqueantes; CI configurada, distinguir CI local y ejecución real remota.
