# Arquitectura de LegacyForge

La CLI crea un Workspace con una raíz autorizada y un identificador de proyecto. El servidor MCP recibe ese mismo ámbito en el arranque. Sus herramientas exponen consultas, resolución de citas y análisis de una instantánea. Las escrituras se solicitan explícitamente en la CLI.

| Módulo | Responsabilidad |
|---|---|
| workspace, contracts | Confinamiento, IDs, límites, referencias, evidencia estructurada |
| readers, knowledge | Extracción con localizadores, transacción SQLite, almacenamiento compartido por contenido y FTS5 |
| vectors | Extra local. ONNX y almacenamiento vectorial SQLite transaccional con modelo identificado por hash, generación y reconciliación |
| analysis | Lexer conservador, instantánea de símbolos y aristas, impacto directo y transitivo |
| workflows | Verifica hash y cita, produce diseño y manifiesto por ticket, conserva verificaciones y aprobación pendientes |
| cli, mcp_server | Adaptadores del mismo núcleo; MCP usa el transporte stdio del SDK oficial |

`agents/` contiene los perfiles canónicos. Los adaptadores nativos de Claude los referencian por ruta. El kit del paquete aporta perfiles, estándares, plantillas y el ejemplo. [Decisión de arquitectura](decisions/0001-local-core.md) · [Procedencia](MIGRATION.md) · [Consistencia de índices](KNOWLEDGE.md).
