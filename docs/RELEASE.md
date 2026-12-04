# Revisión previa a distribución

1. Confirmar con el titular derechos del código, historial, documentación y perfiles. La agencia conserva su indicación de uso interno. La aprobación explícita sigue pendiente.
2. Revisar la procedencia en MIGRATION.md y el inventario de dependencias del lock. Adjuntar los avisos exigidos por cada licencia de terceros. MIT es una opción permisiva breve. Apache-2.0 incluye concesión de patentes y condiciones de avisos. Proponer Apache-2.0 a revisión del titular si busca una concesión expresa de patentes. Ninguna decisión está aplicada.
3. Ejecutar `uv audit --locked`, revisar avisos y resolver el bloqueo del extra Chroma. Exportar inventario con `uv export --locked --format cyclonedx1.5 --all-extras --no-dev -o dist/sbom.cdx.json`.
4. Construir localmente con `uv build`. Inspeccionar wheel y sdist, instalar la wheel en un entorno vacío y ejecutar el recorrido del README, incluyendo la invocación por MCP. Verificar exclusión de secretos, plan interno, tickets, caches, pesos y datos reales.
5. Revisar documentación, soportes, exclusiones y registro final. Las integraciones actuales se distribuyen en el kit local. Un plugin de marketplace y OpenSSF Scorecard externo requieren revisión posterior. Un análisis de prácticas Scorecard y una medida de impacto Criticality Score tienen fines distintos. [Referencia de plugins Claude Code](https://code.claude.com/docs/en/plugins).

El propietario decide por separado licencia, avisos de terceros, visibilidad, distribución e incorporación a registros. La construcción local deja los artefactos en `dist/`.
