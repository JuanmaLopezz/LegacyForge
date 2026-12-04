# Entrada de ejecución — leer una vez al inicio de cada sesión nueva

1. Lee `GOAL.md`, `STATE.md` y `ROUTER.md` dentro de `.legacyforge-plan/` (no recorras el directorio entero). El fichero `GOAL.md` es el objetivo persistente, no una especificación exhaustiva.
2. Si el repositorio ya tiene AGENTS.md, CLAUDE.md u otras instrucciones aplicables, respétalas. La guía `BOOTSTRAP.md` ofrece una referencia mínima opcional para integrarlas sin sobrescribirlas. Las instrucciones del usuario y del cliente prevalecen.
3. Si no hay auditoría, empieza por A0 y el módulo M00. Si la hay, elige la primera tarea desbloqueada del camino crítico, según STATE. Carga sus módulos exactos y los contratos indicados en el router; lee solo la sección pertinente cuando exista una referencia de ancla.
4. Inspecciona únicamente los archivos de código relevantes para la tarea, sus consumidores y sus pruebas. Amplía el alcance si las dependencias, seguridad o resultados lo exigen. Ejecuta trabajo real; no concluyas solo con un plan.
5. Antes de cerrar una tarea, aplica el gate local del módulo, registra evidencia real y actualiza STATE. Para continuar en la misma sesión, reutiliza lo ya leído; no vuelvas a cargarlo salvo que haya cambiado o se haya perdido contexto.

Los módulos son especificaciones para el agente ejecutor, no código de producto. No copies todas sus instrucciones en AGENTS.md, CLAUDE.md, memoria automática ni prompts de subagentes.
