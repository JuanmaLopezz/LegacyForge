# M03 — Agentes, delegación y workflows (A2/A6/E3)

## A. Catálogo
Conservar y mejorar los 11 roles: Technical Lead, Analyst Programmer, COBOL Batch Developer, CL Developer, Db2 Developer, Software Architect, Security Engineer, QA Engineer, Standards Reviewer, SCM Engineer, Technical Writer.

Añadir progresivamente 7 roles: Knowledge Engineer (recuperación y citas); Impact Analyst (dependencias y alcance); Legacy Modernization Engineer (refactor/migración incremental); Incident Investigator (job logs, SQLSTATE y diagnóstico); Performance Engineer (batch, SQL, recursos); Functional Analyst (negocio y aceptación); Interactive COBOL Developer (DSPF e interfaces IBM i). 18 es catálogo objetivo, no obligación de invocarlos ni prerequisito del primer slice. Evitar roles duplicados.

## B. Diseño de cada agente
Fuente de verdad única, responsabilidad y alcance, inputs/outputs estructurados, herramientas reales autorizadas, permisos mínimos, criterios de calidad y cierre, escalado, seguridad, referencias verificables y presupuesto de contexto. Agentes de revisión preferentemente lectura; no permitir ejecución remota ni despliegue. Mantener compatibilidad con nombres originales si útil; idioma configurable. Generar adaptadores nativos para Claude Code (subagentes, skills y reglas según documentación oficial) y Codex (AGENTS.md, skills y agentes personalizados si soportados); no inventar campos. Validar formato y descubrimiento de cada cliente. Si no hay delegación nativa, documentar flujo secuencial alternativo; no presentar etiquetas como subagentes reales.

## W. Workflows
Líder técnico clasifica tarea, elige solo roles necesarios, divide trabajo por dependencias y verifica resultados. Casos: análisis funcional, diseño técnico, nuevos programas, impacto, incidencias, code review, SQL, modernización, pruebas, documentación. MVP: un workflow vertical impacto→diseño con recuperación de fuentes y análisis estático; permitir elegir análisis solo y no modificar código sin autorización. Pasos adicionales de implementación y revisión cuando proceda.

- Estado por paso: propuesta / ejecutado / validado / pendiente / bloqueado / aprobación humana. Entregables por ticket en workspaces, manifiesto de pasos con inputs, dependencias, agente, evidencia y gate.
- Paralelizar solo trabajos independientes, con propiedad de archivos o worktrees aislados; revisar integración antes de fusionar. Presupuestos configurables de iteraciones, tokens y tiempo si el cliente los soporta; no fingir control de costes inexistente.
- Quality gates obligatorios de estándares/QA y seguridad cuando aplique; revisión real y evidencias, no aprobación automática por texto generado. Separar GO técnico de autorización humana de pase. Registrar decisiones, dudas críticas y escalado. Reusar contexto recuperado en vez de pedir a cada rol leer todo el proyecto.
- Usar M01 C2 y C3. Para cada delegación, entregar un paquete breve: tarea, entradas y rutas, restricciones, formato de salida, referencias y pruebas. Devuelve resumen de hallazgos con punteros; conservar artefactos en disco. Si no hay evidencia suficiente, declarar incertidumbre y ampliar solo búsquedas pertinentes.

## Gate A2 (agentes) / A6 (workflow)
A2: perfiles coherentes, formatos nativos comprobados o fallback honesto, tests de configuración donde posibles. A6: ejecución reproducible de un caso sintético de impacto y diseño, pasos trazables, fuentes y dependencias verificables, sin afirmaciones falsas de compilación o autorización. Los restantes workflows se amplían según E3.
