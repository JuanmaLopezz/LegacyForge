# M00 — Auditoría, inventario y línea base (A0)

## Fuentes
- Principal: https://github.com/JuanmaLopezz/agency-agents-cobol
- Solo lectura: https://github.com/JuanmaLopezz/DocuSense y https://github.com/JuanmaLopezz/askmydocs
- Si el entorno no puede acceder, registrar repositorio y error; no inventar ni sustituirlo por un proyecto nuevo sin justificación. No pedir credenciales en texto.

## A. Trabajo
1. Verificar rama, estado Git, commit base y permisos de los tres repos. Crear rama de trabajo del principal sin perder modificaciones existentes. Inventariar árboles, archivos clave, historia relevante, dependencias, licencias, pruebas, configuraciones y funcionalidades reales. Revisar todos los agentes, estándares y plantillas; distribuir lecturas por áreas, no en un solo contexto.
2. Identificar solapamientos, funcionalidades a preservar, bugs, riesgos, deuda, inconsistencias de documentación. Ejecutar tests existentes y registrar entorno, comandos, fallos y bloqueos. No declarar tests pasados por lo que diga un README.
3. Revisar titularidad, historial Git y secretos de los tres proyectos antes de reutilizar o preparar publicación; usar M07 S1 y M10 O1. Aislar lo dudoso. No escanear servicios ajenos ni exponer hallazgos sensibles.
4. Crear mapa de migración por componente con ruta origen, commit, licencia/procedencia, destino, sustitución y test de paridad. Priorizar camino crítico A0–A9 y backlog E. No crear un motor nuevo ignorando implementaciones útiles.
5. Generar `docs/AUDIT.md`, `docs/ARCHITECTURE.md` (borrador), `docs/ROADMAP.md`, `docs/SECURITY_REVIEW.md`, `docs/MIGRATION.md`; actualizar progresivamente en tareas responsables. Cada doc breve y enlazado, sin duplicar contenidos.

## B. Hipótesis iniciales (verificar; no son resultados de pruebas)
- Agencia: 11 perfiles Markdown, CLAUDE.md, config YAML, guías y plantillas, sin tests/CI visibles en árbol consultado; README indica uso interno. QA mezcla conceptos z/OS con IBM i. Checklist de seguridad confunde protección de PAN con restricciones de CVV/PIN.
- DocuSense: FastAPI, SQLite, ChromaDB, embeddings multilingües, PDF/Excel/CSV/Word, n8n y HTML integrado. Deduplica por nombre; revisar rutas de uploads y `innerHTML`, borrado y citas.
- AskMyDocs: FastAPI/Pydantic, LangChain, ChromaDB, Streamlit, Docker, LangFuse, tests; registro JSON no transaccional, modelo fijado, fuentes recuperadas no equivalen a citas utilizadas, lectura TXT puede perder caracteres. README declara MIT pero no se observó LICENSE; validar.
- Datos históricos vistos: 0 estrellas/forks en los tres; repos COBOL privado, los otros públicos. No asumir que estas cifras históricas siguen vigentes.

## Gate A0
Inventario y baseline reales, mapa de migración y riesgos priorizados; rutas y referencias verificadas; blockers de acceso/titularidad explícitos. A1 puede avanzar en arquitectura limpia si una migración concreta queda bloqueada, sin fingir paridad. No finalizar el objetivo aquí.
