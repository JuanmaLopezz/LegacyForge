# M01 — Arquitectura y contratos (A1)

## A. Diseño
Monolito modular Python 3.11+ (validar compatibilidad de dependencias), local-first. Un motor de conocimiento importable, sin depender de API web, UI o LLM; SQLite para metadatos/FTS5 si disponible, ChromaDB para vectores. Analizador estático separado; adaptadores CLI/MCP/API finos, workflows sin acoplarse a proveedor. Mantener una fuente de verdad de perfiles de agentes y generar/adaptar configuraciones de clientes sin duplicación manual. Nombre técnico LegacyForge provisional; no renombrar repo. Arquitectura y ADRs explican decisiones y alternativas; no fijar prematuramente APIs no comprobadas.

Estructura orientativa (crear solo lo necesario al implementar):
```
.claude/{agents,skills,rules}/
.codex/                     # solo formatos oficialmente soportados
.github/{workflows,ISSUE_TEMPLATE}/
agents/                     # fuente canónica
config/ docs/ examples/ standards/ templates/ workspaces/
src/legacyforge/{knowledge,analysis,storage,providers,workflows,mcp,api,cli}/
tests/ benchmarks/
CLAUDE.md AGENTS.md README.md README.es.md CONTRIBUTING.md SECURITY.md
CHANGELOG.md pyproject.toml
```
No confundir estructura objetivo del producto con `.legacyforge-plan/`, que es el plan de ejecución. Definir extras opcionales para UI, proveedores, observabilidad, etc. Documentar dependencias y lock reproducible según estrategia elegida.

## C1. Contrato de conocimiento
Identidad de proyecto y documento; ruta relativa normalizada, hash, versión, tipo, localización estructurada (página, hoja/fila, rango de líneas), procedencia y estado. Resultado de búsqueda: fragmento, ID de fuente, puntuaciones/estrategia, metadatos y referencia verificable. Separar retrieval de generación. IDs estables, filtros antes de recuperar, límites y errores tipados. Validar entradas/salidas con esquemas; no acceder por ruta arbitraria ni cruzar proyectos. Reindexar si cambia modelo/dimensión/configuración de índice.

## C2. Contrato de herramientas y workflows
Entrada: proyecto, ticket opcional, consulta/alcance, límites, capacidades y permisos. Salida: estado, evidencias, referencias, advertencias, incertidumbre, siguiente acción y errores estructurados. Cada paso registra agente, dependencia, estado y artefacto. Operaciones de escritura separadas de lectura; autorización explícita para las primeras. Nunca equiparar una propuesta o revisión LLM con compilación, ejecución o aprobación humana.

## C3. Contrato del analizador
Entidad símbolo/artefacto: ID, proyecto, tipo, nombre, archivo y líneas. Arista: origen, destino (opcional), tipo, evidencia, confianza categórica confirmada/inferida/no resuelta/no soportada. Resultado de impacto: alcance, dependientes directos/transitivos, incertidumbre y limitaciones del dialecto. Guardar versión del análisis y hash de fuentes; no inventar destinos para llamadas dinámicas.

## Gate A1
Interfaces mínimas documentadas y probables mediante tests/fixtures; estructura instalable básica; decisiones justificadas. Cada módulo usa contratos compartidos sin ciclos de dependencias innecesarios. No crear stubs presentados como funcionalidades terminadas.
