# Integración opcional con instrucciones del repositorio

No reemplazar AGENTS.md ni CLAUDE.md existentes. Si se necesita una referencia persistente y el cliente realmente carga el archivo, añadir únicamente este fragmento, tras comprobar que no contradice instrucciones de mayor prioridad:

```md
## Plan de evolución LegacyForge
Para tareas de evolución de este proyecto, consulta `.legacyforge-plan/START.md`.
Carga GOAL, STATE, ROUTER y POLICY al inicio; abre solo los módulos que el router asigne a la tarea activa. No copies ni cargues el plan completo. Respeta las instrucciones locales aplicables y registra resultados verificables en STATE.
```

No introducir la totalidad del plan en archivos autocargados. Si se usa un modo Goal nativo del cliente, utilizar el texto corto de GOAL.md (o la orden de lanzamiento de README) y conservar el resto como archivos bajo demanda. No asumir que una sintaxis `/goal` existe en todas las versiones.
