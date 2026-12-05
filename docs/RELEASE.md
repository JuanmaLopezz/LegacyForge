# Revisión previa a distribución de paquetes

**Actualización 5 de diciembre de 2026:** el repositorio público incorpora Apache-2.0 para el material que sus licenciantes tienen derecho a licenciar. La colaboración pública está habilitada mediante la guía y plantillas. La publicación de paquetes y la validación productiva siguen siendo decisiones separadas. [Estado comunitario](COMMUNITY.md).

1. Completar la revisión humana de titularidad, historial, documentación, perfiles y privacidad. Confirmar derechos sobre todo el material y retirar o sustituir cualquier componente no autorizado.
2. Revisar procedencia en MIGRATION.md, inventario de dependencias y avisos exigidos por cada licencia de terceros. LICENSE y NOTICE recogen la decisión de licencia del proyecto, no sustituyen esa revisión.
3. Ejecutar `uv audit --locked`, revisar avisos y verificar la eliminación de ChromaDB y el resto de avisos del nuevo lock. Exportar inventario con `uv export --locked --format cyclonedx1.5 --all-extras --no-dev -o dist/sbom.cdx.json`.
4. Construir con `uv build`, verificar inclusión de LICENSE y NOTICE, inspeccionar wheel/sdist, instalar en aislamiento y repetir demo, MCP y exclusión de secretos, tickets, caches, pesos y datos reales.
5. Repetir Twine estricto, índice Python local y validación del plugin, incluyendo sus avisos de licencia. Comprobar nombre y titularidad de PyPI antes de autorizar una subida. Ejecutar CI remota y OpenSSF Scorecard. [Evidencia E4](progress/E4.md).

El candidato histórico 0.4.1 queda bloqueado por los avisos de ChromaDB. El candidato de migración mantiene el extra semántico con SQLite y ONNX, sin ChromaDB. Antes de publicar exige verificar el lock, generar SBOM y artefactos nuevos, repetir pruebas y completar los pasos anteriores. [Revisión de seguridad](SECURITY_REVIEW.md).

La consulta pública del nombre provisional legacyforge devolvió HTTP 404 el 4 de diciembre de 2026. La disponibilidad definitiva y la autorización de cada canal de distribución siguen pendientes.
