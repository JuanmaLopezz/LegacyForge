# M09 — API, UI, automatización y proveedores (E1/E2)

## E1. Interfaces y despliegue
API FastAPI/Pydantic del núcleo único; endpoints documentados para health, subida/indexación, listado, borrado y búsqueda/consulta. Mantener paridad útil con DocuSense/AskMyDocs o documentar migración de endpoints. Aplicar M07 S2 (IDs, tamaños, rutas, XSS, scope, autorización, loopback). Reutilizar Streamlit de AskMyDocs si aporta utilidad; no duplicar lógica, UI opcional. Conservar funciones útiles de DocuSense (citas navegables, estado, historial local, gestión documental) cuando sean seguras y estén probadas. Docker/Compose opcional, ejecución nativa; proteger volúmenes/configuración. n8n opcional con webhook documentado y autenticación adecuada; no deshabilitar controles SSRF para facilitarlo. Prueba funcional con datos sintéticos, límites de despliegue y migración.

## P. Proveedores LLM y observabilidad (E2)
Interfaz de proveedor desacoplada: Anthropic API, OpenAI API, Ollama/modelos locales compatibles de forma incremental. Modelos configurables, timeouts, errores y presupuestos de contexto; no hardcodear IDs en lógica. No API key para indexación ni retrieval ni modo MCP de fragmentos. Diferenciar Claude Code/suscripción de API facturable; nunca reciclar credenciales sin autorización. Generación explícita, por consentimiento y configuración, con referencias verificables y evidencia insuficiente (M04 K4). LangFuse opcional y off por defecto, sin volcar datos sensibles ni prompts a servicios externos; métricas mínimas de latencia, tokens/coste si reales. Modo offline con modelo local disponible o solo retrieval; documentar requisitos. Tests con mocks y smoke opcional autorizado.

## Gate E1/E2
API/UI/proveedor que se anuncie cuenta con instalación y tests reales; núcleo funciona sin extras. Validar seguridad y evitar regresión del MVP. No afirmar despliegue productivo, ejecución remota ni soporte de proveedores no probados.
