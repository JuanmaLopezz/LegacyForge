# M04 — Knowledge Engine unificado (A3)

## K1. Migración
Un solo pipeline reutilizable, no dos RAG. Partir del mapa A0: AskMyDocs (modularidad, tests, FastAPI/Pydantic, Docker, observabilidad, UI); DocuSense (SQLite, embeddings multilingües, CSV/XLS y procesamiento, n8n). Preservar capacidades necesarias, probar paridad, documentar sustituciones y migración sin sobrescribir datos originales. Evaluar LangChain vs SDK/implementación ligera; conservar funcionalidades útiles sin dependencia obligatoria innecesaria. No copiar código con titularidad dudosa.

## K2. Ingesta y persistencia
Formatos PDF, DOCX, XLSX, CSV, TXT, Markdown, JSON, YAML; XLS si soporte comprobado. Código/documentos técnicos COBOL, COPYBOOK, CL/CLLE, SQL, DDS, RPG/RPGLE complementarios, job logs exportados, documentación funcional/técnica, diseños y actas. Priorizar texto/código + PDF/Word/Excel/CSV para MVP; registrar soporte restante con pruebas. Conservar ubicación exacta (página, hoja/fila, líneas), proyecto, ID estable, ruta relativa, hash, versión, fecha, tipo, estado, procedencia. No ignorar errores de codificación silenciosamente; preservar CCSID/metadatos si conocidos.

SQLite como registro transaccional (sustituir JSON); ChromaDB persistente para vectores. Deduplicación por contenido e identidad de proyecto, no nombre; distinguir mismo nombre distinto contenido y alias válidos. Indexación incremental, detección de cambios, reindexación selectiva y borrado consistente de registros/vectores. Estrategia recuperable ante fallo parcial entre SQLite y Chroma; migración y reconciliación verificables. No usar rutas no autorizadas ni indexar secretos. Límites y filtros de proyecto antes de recuperar.

## K3. Retrieval
Embeddings locales multilingües configurables (comparar modelos de ambos repos, no fijar uno sin evaluar). Registrar modelo/dimensión/configuración de chunking; cambio incompatible exige reindexación segura. Búsqueda semántica y léxica (FTS5 si disponible), fusión híbrida simple y evaluable, filtros y top-k; límite de bytes/tokens por resultados. Chunking sensible a estructura y líneas. No requerir LLM ni API key para ingestión y retrieval; precarga/descarga inicial del modelo documentada, offline real tras disponibilidad local.

## K4. Fuentes y respuestas
Separar búsqueda de generación. Devuelve fragmentos con IDs y metadatos estructurados; citas apuntan a fuentes realmente utilizadas, nunca a todo lo recuperado indiscriminadamente. Valida IDs y ubicación citados, no garantiza verdad por usar RAG. Respuesta de evidencia insuficiente si procede. Reglas y test de prompt injection (M07 S2). Mantener API de consulta directa sin segunda llamada a LLM para MCP; si se genera respuesta, hacerlo por proveedor configurable y autorizado (M09 P).

## K5. Eficiencia y trazabilidad
Reutilizar instancias de embedder, caché local con claves por modelo/hash/proyecto, ingesta por lotes, límites configurables y paginación. Evitar duplicar contenido en prompts. Medir latencia y recuperación con fixtures. LangFuse opcional deshabilitado por defecto, no enviar textos ni secretos sin permiso; trazar metadata mínima. Documentar coste, límites y comportamiento real.

## Gate A3
Un solo motor importable, indexación y búsqueda local reproducibles con ejemplos sin API key; citas/ubicaciones verificadas; tests para versiones, duplicados, borrado, errores, aislamiento y recuperación; estado consistente y migración documentada. Validar formatos anunciados. No forzar UI/LLM como prerrequisito.
