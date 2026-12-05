# LegacyForge — paquete de ejecución modular para Astra/Codex

Este ZIP contiene instrucciones, objetivos, módulos y plantillas de ejecución; **no** el código funcional de LegacyForge. No modifica GitHub. Preserva el alcance del prompt maestro por funcionalidades, priorizando un MVP y manteniendo las ampliaciones como backlog.

## Instalación
1. Abre o clona `JuanmaLopezz/LegacyForge` en Astra/Codex.
2. Extrae el directorio oculto `.legacyforge-plan/` dentro de la raíz del repo. Este README puede quedar fuera del repositorio. No reemplaces AGENTS.md ni CLAUDE.md existentes.
3. Asegúrate de que Astra tiene acceso de lectura a `JuanmaLopezz/DocuSense` y `JuanmaLopezz/askmydocs` (en un entorno local también puedes clonar ambos en directorios hermanos). No compartas credenciales por chat.
4. Copia la orden siguiente como tarea inicial o como objetivo del modo Goal si está disponible en tu versión. No pegues todos los módulos.

## Orden de lanzamiento (copiar)

> Ejecuta el objetivo persistente definido en `.legacyforge-plan/GOAL.md`. Sigue `.legacyforge-plan/START.md`, carga el contexto mínimo de arranque y usa `.legacyforge-plan/ROUTER.md` para seleccionar solo los módulos pertinentes a cada tarea. Comienza en A0 si no existe progreso; si existe, reanuda desde STATE. Trabaja sobre una rama separada, implementa y prueba de forma incremental, registra evidencias y actualiza STATE. No leas todo el paquete de golpe ni reabras módulos sin necesidad. Continúa por el camino crítico hasta el gate del MVP o un bloqueo real; conserva el backlog. No publiques, relicencies ni modifiques los repositorios fuente sin autorización.

## Estructura

```
.legacyforge-plan/
  GOAL.md        objetivo persistente
  START.md       protocolo de arranque
  POLICY.md      reglas comunes y seguridad
  ROUTER.md      selección por tarea y dependencias
  STATE.md       checkpoint compacto vivo
  BOOTSTRAP.md   integración opcional mínima con instrucciones existentes
  COVERAGE.md    trazabilidad del prompt original (no autocargar)
  modules/       13 especificaciones de carga selectiva (M00–M12)
  templates/     registros, delegación, ADR, workflow
```

## Modo eficiente
En una sesión nueva se lee el arranque y el estado; durante la sesión se reutiliza el contexto ya leído. Se abre un módulo cuando su tarea lo necesita, y solo las secciones pertinentes de contratos de otros módulos. Cada tarea deja evidencias en el repo y un checkpoint corto para retomar tras compactación o cambio de agente. El router separa el MVP de mejoras posteriores: no repetir auditoría, no indexar toda la documentación como prompt, no compartir toda la memoria a todos los subagentes. Se conserva la calidad mediante gates de pruebas y seguridad, y se amplía el contexto cuando existe una dependencia real.

El ahorro de tokens dependerá del cliente, tamaño de repos y tareas; no es una medición ni garantía. El plan evita lecturas redundantes por diseño, no controla internamente la facturación ni el contexto del modelo. Las pruebas, licencias y disponibilidad de los clientes deberán verificarse durante la ejecución; la adopción comunitaria se evaluará con evidencias independientes. El objetivo no autoriza publicaciones ni cambios de visibilidad.
