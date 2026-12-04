# Migración por componente

Las revisiones completas de las tres fuentes figuran en [AUDIT](AUDIT.md). Las restricciones de titularidad figuran en [SECURITY_REVIEW](SECURITY_REVIEW.md). Cada fila identifica la comprobación prevista. La paridad se acreditará al ejecutar la prueba correspondiente.

| Fuente y ruta | Destino | Sustitución o preservación | Prueba de comportamiento |
|---|---|---|---|
| Agencia · agents/, standards/, templates/, CLAUDE.md | A2, A6 | Mantener once roles, referencias y revisión de ticket. Corregir régimen IBM i | Validar perfiles y recorrido de ticket |
| Agencia · config/, workspaces/ | Configuración local y tickets | Conservar configuración sintética aislada | Dos workspaces independientes |
| DocuSense · src/ingestion/, src/ingest.py | A3, lectores y segmentación | Preservar formatos y ubicación, identificar contenido por hash | Página/hoja/fila y reingesta |
| DocuSense · src/utils/db.py, src/retrieval/ | A3, catálogo y recuperación | Unificar índice y catálogo, búsqueda local | Búsqueda sin clave, borrar y reindexar |
| askmydocs · app/ingestion/, app/storage/, app/api/schemas.py | A1, A3 | Sustituir registro JSON por transacción, conservar identificación y texto | CRUD, fallo parcial, citas recuperables |
| askmydocs · app/retrieval/, tests/ | A3, A7 | Separar evidencia recuperada de respuesta generada | Ranking, abstención y trazabilidad |
| DocuSense · src/server.py, n8n/ y askmydocs · app/ui/, Dockerfile, app/api/ | E1 | [Correspondencia de endpoints](WEB.md#migración-de-clientes) | [Navegador, contenedor y webhook reales](progress/E1.md) |
| DocuSense · src/api/ y askmydocs · app/observability/, app/retrieval/chain.py | E2 | Proveedores y trazas con activación expresa | Modo local sin llamadas externas |
