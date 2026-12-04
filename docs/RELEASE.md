# Revisión previa a distribución

1. Confirmar con el titular derechos del código, historial, documentación y perfiles. La agencia conserva su indicación de uso interno. La aprobación explícita sigue pendiente.
2. Revisar la procedencia en MIGRATION.md y el inventario de dependencias del lock. Adjuntar los avisos exigidos por cada licencia de terceros. MIT es una opción permisiva breve. Apache-2.0 incluye concesión de patentes y condiciones de avisos. Proponer Apache-2.0 a revisión del titular si busca una concesión expresa de patentes. Ninguna decisión está aplicada.
3. Ejecutar `uv audit --locked`, revisar avisos y resolver el bloqueo del extra Chroma. Exportar inventario con `uv export --locked --format cyclonedx1.5 --all-extras --no-dev -o dist/sbom.cdx.json`.
4. Construir localmente con `uv build`. Inspeccionar wheel y sdist, instalar la wheel en un entorno vacío y ejecutar el recorrido del README, incluyendo la invocación por MCP. Verificar exclusión de secretos, plan interno, tickets, caches, pesos y datos reales.
5. Repetir Twine en modo estricto, el índice Python de loopback y la validación del plugin en el cliente real. Comprobar la disponibilidad y titularidad del nombre PyPI antes de autorizar una subida. OpenSSF Scorecard externo queda pendiente de un repositorio autorizado para publicación. Scorecard examina prácticas de desarrollo y Criticality Score estima impacto. [Comandos y evidencia E4](progress/E4.md).

El candidato completo 0.4.1 queda bloqueado por los avisos de ChromaDB. El éxito de la auditoría sin el extra semántico solo cubre la selección auditada. Una edición que lo excluya exige regenerar metadatos, lock, SBOM y artefactos y repetir las pruebas. [Revisión de seguridad](SECURITY_REVIEW.md).

La consulta pública del nombre provisional `legacyforge` devolvió HTTP 404 el 4 de diciembre de 2026. La asignación efectiva del nombre, la titularidad, la licencia, los avisos definitivos, la atribución del plugin y el permiso para cada canal requieren decisión del propietario antes de publicar. [Consulta de metadatos de PyPI](https://pypi.org/pypi/legacyforge/json).
