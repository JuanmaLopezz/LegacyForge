# M10 — Preparación open source y distribución (A8/E4)

## O1. Titularidad/licencia
Revisar origen, commits y licencia de código y dependencias; conservar atribuciones, inventario de materiales y notices. Agencia indica uso interno, AskMyDocs declara MIT sin LICENSE observado; público no significa libre de reutilización. Evaluar MIT y Apache-2.0 y recomendar según dependencias, patentes y objetivos; no relicenciar sin autorización del titular. Obtener autorización explícita antes de cambiar visibilidad, publicar, distribuir o renombrar. No publicar componentes de empresa/cliente ni historial confidencial. M07 S1.

## O2. Entregables
README principal inglés y README.es.md, quickstart reproducible, arquitectura, instalación MCP/Claude Code/Codex, ejemplos sintéticos, guía desarrollo/contribución, código de conducta, SECURITY.md, templates issues/PR, CHANGELOG, roadmap público propuesto, guía de release, metadatos pyproject/PyPI, evaluación de plugin Claude Code según mecanismo oficial vigente, SBOM y evaluación OpenSSF Scorecard si viable. Diferenciar funciones implementadas, experimentales y pendientes. Priorizar docs breves, punteros y ejemplos funcionales.

Preparar paquete y release local, validar distribución y exclusiones; no publicar en PyPI, marketplaces, registros, GitHub releases ni cambiar visibilidad sin permiso. Distribución plugin opcional con validación real de esquema. No confundir Scorecard (prácticas de seguridad) con Criticality Score (impacto). No interpretar ninguna de estas métricas como prueba de adopción real.

## O3. Adopción (E4, posterior a autorización)
Documentar problema IBM i y beneficios medibles, tutorial y caso sintético, difusión en comunidades COBOL/IBM i, feedback y contribuciones auténticas; responder issues y mantener releases. No comprar ni fabricar estrellas, PR, forks, dependientes, descargas o usuarios. No enviar campañas ni publicar sin autorización.

## Gate A8
Paquete local instalable y docs verificadas (M08 Q4), inventario de licencia/titularidad y riesgos, lista de publicación pendiente de aprobación. Si no hay derechos, dejar publicación bloqueada aunque MVP técnico funcione. E4 solo después de autorización humana.
