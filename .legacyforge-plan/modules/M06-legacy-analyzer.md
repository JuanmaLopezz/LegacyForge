# M06 — Análisis estático y dependencias (A5/E3)

## Alcance incremental
MVP: analizador de COBOL IBM i en formato fijo y libre (declarar cobertura y límites), con PROGRAM-ID, COPY/INCLUDE, CALL literales, símbolos básicos y relaciones SQL/CL detectables en fixtures. Índice de símbolos y grafo ligero en SQLite/memoria; dependientes directos y transitivos, ciclos y relaciones desconocidas. Integrar con CLI/MCP y fuentes por ruta/línea.

Ampliar progresivamente: DIVISION, SECTION, párrafos, variables y estructuras, COPY REPLACING, COPYBOOKs anidados, CALL dinámicas, PERFORM, SELECT/FD, accesos a ficheros, SQL embebido (tablas/vistas/procedimientos), relaciones CL, parámetros entrada/salida, códigos retorno, COMMIT/ROLLBACK, bibliotecas y objetos IBM i. Manejar comentarios, continuaciones, formatos y dialectos. Soporte complementario DDS/RPG cuando sea útil; no prometer análisis completo.

## Diseño
Usa parser/lexer apropiado o aproximaciones conservadoras verificadas; no prometer exactitud absoluta por regex. Registrar tipo de arista, evidencia y distinción confirmada / inferida / llamada dinámica sin resolver / desconocida / no soportada. No fabricar destinos ni inferir ejecución efectiva de un programa por una mera referencia. Indexar hash/versión y refrescar tras cambios; evitar bases de grafos externas innecesarias. Contrato M01 C3.

## Validación
Fixtures sintéticos con casos normales, comentarios, falsos positivos, recursividad/ciclos, llamadas dinámicas, COPY anidados y archivos no soportados; comparar aristas esperadas y reales. Medir precisión/cobertura en corpus definido, no extrapolar. Separar análisis estático, lint, compilación GnuCOBOL (subconjunto), compilación IBM i real y pruebas de ejecución.

## Gate A5
Indexación de ejemplo reproducible, referencias directas/transitivas con evidencia de líneas, incertidumbre declarada, sin destinos inventados. Tests deterministas y resultados. Exponer mediante M05 al integrar A6; mantener backlog E3 para cobertura avanzada.
