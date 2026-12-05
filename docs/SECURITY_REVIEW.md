# Revisión de procedencia y seguridad

> Actualización 2026-12-05, versión 0.4.2: ChromaDB ha sido eliminado del código de ejecución y del lock; se conserva ONNX con búsqueda coseno exacta en SQLite. [CI](https://github.com/JuanmaLopezz/LegacyForge/actions/runs/47510553221) auditó 60 paquetes externos sin vulnerabilidades conocidas ni estados adversos, y escaneó 395 blobs alcanzables sin coincidencias en los patrones revisados. No constituye garantía de seguridad o titularidad. [E5](progress/E5.md). Los datos y avisos siguientes describen el candidato histórico 0.4.1.

> Actualización 2026-12-05: el repositorio es público y se ha adoptado Apache-2.0 para el material que sus licenciantes tienen derecho a licenciar. El análisis histórico siguiente no acredita titularidad ni elimina los bloqueos de publicación de paquetes. [Estado comunitario](COMMUNITY.md).

La revisión histórica de la agencia declaraba uso interno. DocuSense carece de fichero de licencia en la revisión auditada. askmydocs declara MIT en README y carece de LICENSE en su árbol. La autoría de commits no acredita por sí sola derechos de distribución. Se conservan referencias, requisitos funcionales y pruebas de comportamiento. La incorporación literal de código externo y la distribución quedan pendientes de revisión por el titular. Plan de revisión en [MIGRATION](MIGRATION.md).

El barrido local de los 2, 1 y 15 commits accesibles buscó cabeceras de claves privadas, patrones de proveedores y secuencias de 16 dígitos en blobs de texto. Cero coincidencias para esos patrones. Falta revisión humana de datos identificativos, propiedad empresarial, adjuntos y dependencias antes de distribuir.

La ampliación web para un operador local usa claves independientes de lectura y escritura. La API comprueba autorización antes de consultar el catálogo y fija el proyecto al arrancar. La UI presenta texto literal y limpia las consultas y la clave al cerrar sesión. La red de Compose mantiene API y n8n internos. El gateway publica loopback y n8n accede al motor con la clave lectora. Las subidas se guardan en la base de datos del proyecto, por lo que las copias del volumen también contienen los originales. [Pruebas E1](progress/E1.md).

Prioridad alta: confinar rutas, limitar ficheros y descompresión, tratar texto recuperado como datos, separar espacios y excluir secretos de logs. DocuSense construye rutas de subida con el nombre recibido y usa innerHTML con resultados. askmydocs actualiza un registro JSON sin transacción. Mantener proveedores, tracing y ejecución remota fuera de la ruta local. Los ejercicios y tickets usan datos sintéticos.

## Revisión histórica del paquete 0.4.1

El 4 de diciembre de 2026, `uv audit --locked` detectó cuatro avisos en 106 paquetes auditados. Los cuatro afectan a `chromadb==1.5.9`, última versión publicada en PyPI en esa consulta. GitHub Advisory Database y el auditor carecían de una versión corregida para los cuatro. `uv audit --locked --no-extra semantic` devolvió cero avisos conocidos en 44 paquetes. [Versiones de ChromaDB en PyPI](https://pypi.org/project/chromadb/#history).

| Aviso | Severidad publicada | Área afectada |
|---|---|---|
| [CVE-2026-45829](https://github.com/advisories/GHSA-f4j7-r4q5-qw2c) | Crítica | Inyección de código en el servidor antes de autenticación. |
| [CVE-2026-45830](https://github.com/advisories/GHSA-2wm9-hf6c-p5cr) | Alta | Autorización de operaciones entre tenants. |
| [CVE-2026-45831](https://github.com/advisories/GHSA-xph7-9rjv-w5fr) | Alta | Permisos RBAC sin comprobación del ámbito del recurso. |
| [CVE-2026-45833](https://github.com/advisories/GHSA-36p7-vc44-83pf) | Crítica | Inyección de código en el servidor con acceso autenticado. |

El extra `semantic` de 0.4.1 usaba `PersistentClient` en el proceso local, con telemetría de Chroma desactivada y embeddings calculados con pesos ONNX locales. LegacyForge publica su propia API y MCP con operaciones acotadas. El despliegue Compose instala el extra `web`. Esta configuración evita exponer las interfaces de servidor descritas en los avisos y reduce el alcance observado, mientras que los metadatos de la wheel y de la sdist siguen permitiendo instalar la dependencia vulnerable. Queda bloqueada la distribución de ese candidato. Para cerrar el bloqueo hay que verificar una corrección o sustituir el backend. Una edición inicial de alcance reducido requeriría artefactos nuevos que excluyan el extra afectado y una revisión completa de dependencias, documentación y pruebas.

Límite de confianza: operador local único y directorio bajo su control. La protección de rutas comprueba componentes y reparse points, pero no ofrece aislamiento frente a otro proceso con permisos de escritura concurrentes en la misma carpeta. Conservar el catálogo y los pesos en disco de confianza. Los parsers tienen límites de entrada y expansión; un documento hostil complejo puede agotar recursos nativos. Priorizar copias revisadas o aislamiento del proceso para material no confiable. El borrado lógico no es borrado forense. En 0.4.2 los vectores se vinculan a chunks SQLite; al migrar, reconstruir con el modelo autorizado y revisar por separado la antigua copia Chroma. El borrado no es forense. La detección por patrones requiere revisión humana complementaria.
