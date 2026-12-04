# M05 — MCP, CLI e integración con clientes (A4/A6)

## A. Integración
SDK MCP oficial vigente. Transporte local (p. ej. stdio cuando proceda); esquema, validación, errores estructurados, límites, aislamiento y lectura por defecto. Configurar y probar Claude Code y Codex según docs oficiales de versiones instaladas; no inventar herramientas ni formatos. Documentar instalación y ejemplos funcionales. El cliente recupera fragmentos y referencias sin invocar un LLM adicional; el uso del cliente cloud puede enviar el contexto al proveedor, requiere consentimiento y política del entorno. No reutilizar credenciales de suscripción de forma no autorizada.

## T. Herramientas
- Lectura base: `search_knowledge`, `get_document`, `get_document_excerpt`, `list_documents`, `get_project_context`, `get_ticket_context`.
- Análisis (habilitar conforme M06 esté implementado): `search_code`, `find_symbol`, `find_references`, `get_dependencies`, `analyze_impact`, `validate_cobol`, `validate_sql`.
- Escritura/indexación: `index_workspace` explícita, separada de lectura y con rutas permitidas. No habilitar por defecto acceso remoto ni comandos arbitrarios.

Los nombres son orientativos, con entradas/salidas del contrato M01 C1–C3. Validar IDs, scope, longitud y rangos; no exponer rutas absolutas sensibles, no permitir path traversal. Validadores deben describir exactamente reglas soportadas; no fingir compilación. Si una herramienta aún no existe, no anunciarla operativa.

## CLI
Comandos orientativos: `legacyforge init`, `index`, `search`, `status`, `analyze`, `impact`, `validate`, `doctor`, `serve`, `mcp`. Priorizar init/index/search/status/doctor/mcp y añadir análisis conforme exista. Errores accionables, salida legible y JSON cuando útil; mismas funciones del núcleo, sin duplicar implementación. Perfiles locales y variables de entorno. `serve` enlaza API opcional M09. Demo sin credenciales IBM i ni datos reales. Nombre provisional configurable hasta aprobación.

## Gate A4
Instalación limpia y prueba end-to-end CLI → índice → búsqueda → MCP con citas y límites, sin API key. Verificar handshake/listado/invocación real con cliente o harness oficial; documentar cliente que no pudo probarse. Probar permisos y aislamiento. Para A6 probar herramientas de impacto realmente implementadas.
