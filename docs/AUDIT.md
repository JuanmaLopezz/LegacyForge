# Línea base del 4 de diciembre de 2026

| Fuente | Revisión | Comportamiento observado |
|---|---|---|
| Agencia, privada | `ef9e3f6929a9a0aac47ee5836cb5040e715f3c76` | 29 ficheros versionados. Once perfiles Markdown, tres guías, nueve plantillas, configuración YAML y área de tickets. El cliente recibe instrucciones por CLAUDE.md. Sin distribución Python, CI ni pruebas en el árbol base. |
| DocuSense | `0a8cd94e84f139bf80f654102f70c6ffd3b6d136` | FastAPI, SQLite, Chroma, sentence-transformers, lectores PDF, hojas, CSV y Word. Interfaz HTML y flujo n8n. La ingesta busca por nombre antes de registrar. Sin suite versionada. |
| askmydocs | `8540b65af3b592cbff6bcd57e733a8c81b89dc4d` | API Pydantic, CRUD, registro JSON, LangChain, Chroma, Streamlit, Docker y Langfuse. El cargador TXT omite bytes inválidos. Las fuentes provienen del recuperador. Tres módulos pytest. |

La migración previa a IBM i dejó instrucciones operativas z/OS en QA, estándares, documentación y plantillas de tickets. La plantilla de compilación borra el objeto antes de compilar. El checklist de tarjetas agrupa PAN, CVV y PIN bajo una misma regla de almacenamiento. A2 debe corregir estos puntos antes de recomendar las guías. El entorno local permite inspección estática. La ejecución en IBM i exige un entorno de prueba externo.

[Procedencia y riesgos](SECURITY_REVIEW.md) · [Mapa de componentes](MIGRATION.md) · [Evidencia](progress/A0.md)
