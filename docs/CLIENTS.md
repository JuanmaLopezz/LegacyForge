# Conectar clientes

Instalar LegacyForge y activar su entorno. Elegir un directorio dedicado con documentos sintéticos. Inicializar e indexar con la CLI. El servidor stdio abre el catálogo de lectura del proyecto indicado. Para rutas con espacios, conservar cada argumento como elemento independiente. Con una aplicación gráfica, usar la ruta absoluta del ejecutable instalado.

```sh
claude mcp add --transport stdio --scope local legacyforge -- legacyforge --root "/ruta/al/proyecto" --project demo mcp
codex mcp add legacyforge -- legacyforge --root "/ruta/al/proyecto" --project demo mcp
```

Estas órdenes son opciones de configuración para el operador. La prueba automatizada crea una sesión temporal con el cliente oficial, negocia el protocolo, lista herramientas y recupera una cita. Los clientes pueden enviar el contexto recuperado al proveedor elegido por el usuario. Confirmar autorización para ese contenido antes de conectarlos.

Los dieciocho perfiles tienen acceso MCP a búsqueda, resolución de citas y manifiesto de ticket. En modo secuencial se pueden leer los mismos artefactos desde disco. La herramienta `inspect_source_graph` consulta las declaraciones y aristas de un miembro vigente. Si el operador instala el extra semántico, ejecuta `vectors --model DIRECTORIO` y arranca `mcp --model DIRECTORIO`, `search_knowledge` también acepta las estrategias semantic e hybrid. El servidor fija el modelo al arrancar.

En Claude Code, `/agents` permite comprobar los adaptadores de `.claude/agents/`. Se regeneran con `python scripts/sync_agents.py`. En Codex, AGENTS.md dirige el flujo secuencial. [Claude Code MCP](https://code.claude.com/docs/en/mcp) · [Claude Code subagents](https://code.claude.com/docs/en/sub-agents) · [Codex MCP](https://developers.openai.com/codex/mcp/) · [SDK Python](https://github.com/modelcontextprotocol/python-sdk).
