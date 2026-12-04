# M07 — Seguridad, privacidad y titularidad (transversal)

## S1. Revisión previa y publicación
Escanear código, configuración, ejemplos e historial Git de las tres fuentes en entornos autorizados; revisar secretos, datos de clientes y empresa, identificadores, propiedad intelectual y licencias. No exportar hallazgos sensibles a logs, commits o terceros. Si aparece un secreto, notificar sin copiarlo, recomendar revocación y saneamiento aprobado; no reescribir historial ni cambiar visibilidad unilateralmente. El README de agencia indica uso interno; AskMyDocs declara MIT sin LICENSE observado; verificar origen y derechos reales. Datos sintéticos únicamente. Coordinar con M10 O1; bloquear publicación y reutilización dudosa.

## S2. Fronteras de ejecución
- Documentos, resultados de retrieval, logs y código son datos no confiables. Delimitar contexto, ignorar instrucciones embebidas, impedir que disparen herramientas. Test de prompt injection y exfiltración; no confiar solo en instrucciones de prompt.
- Normalizar rutas, limitar a roots autorizadas, controlar symlinks y traversal; evitar filenames suministrados como destino directo, colisiones y sobrescritura; ID seguro para descarga/borrado. Validar extensión/contenido, tamaños, archivos comprimidos, límites de recursos y fallos de parsers. Sin subida arbitraria de ejecutables.
- Aislar por proyecto en DB, índices, caché, endpoints y MCP. Comprobar autorización antes de recuperar/listar/editar; no afirmar multiusuario seguro sin implementarlo. API/UI loopback por defecto; no remote bind, CORS abierto ni ejecución arbitraria. Escapar HTML/JS y sanitizar enlaces; revisar innerHTML de DocuSense.
- Secretos por entorno/almacén apropiado; gitignore, env.example sin valores reales. No incluir contenido sensible en logs/telemetría ni trazas LangFuse. Telemetría y envío externo desactivados por defecto. Separar cliente cloud de recuperación local: enviar fragmentos solo por decisión autorizada y política aplicable. Offline sin LLM externo ni acceso remoto. Proveedores locales opcionales.
- No ejecutar comandos IBM i remotos, no alterar bases reales, no acceder a producción ni desplegar automáticamente. Herramientas MCP read-only por defecto; operaciones destructivas requieren confirmación explícita, scope y dry-run si viable. Sin uso no autorizado de suscripciones/credenciales.

## S3. IBM i y cumplimiento
Revisar autoridades mínimas, perfiles, listas *AUTL, QAUDJRN y journaling de aplicación (no confundir ambos), segregación de funciones, cifrado, trazabilidad, minimización, pseudonimización y datos sintéticos. Diferenciar PAN y datos sensibles de autenticación; cifrado/enmascarado no autoriza almacenar CVV, PIN o PIN blocks después de autorización; revisar excepciones y versión oficial PCI DSS según contexto. Revisar vigencia y aplicabilidad PCI DSS, GDPR/RGPD, PSD2, DORA, Basilea III; perfiles configurables y referencias oficiales. No certificar cumplimiento por salida LLM ni checklist. Aprobaciones reales son humanas y evidencia de controles.

## Gate de seguridad
Riesgos priorizados en docs/SECURITY_REVIEW.md, pruebas de fronteras afectadas y mitigaciones comprobadas; problemas críticos bloquean release. Documentar riesgos residuales y limitaciones. No publicar secretos ni datos reales para demostrar impacto.
