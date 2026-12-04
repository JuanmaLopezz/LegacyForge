# Arquitectura de LegacyForge

El toolkit se ejecuta en el equipo del usuario. La CLI y el servidor MCP invocan la misma biblioteca Python. La recuperación devuelve texto, referencias verificables y limitaciones. El análisis de código produce un grafo estático. El workflow combina ambos resultados en un directorio de ticket.

SQLite proporciona transacciones para catálogo y fragmentos. La selección de índice local y la consistencia entre índices se concretan en A1/A3. La integración con proveedores externos queda en E2. [Procedencia de los componentes](MIGRATION.md).
