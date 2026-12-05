# Estado operativo · 5 de diciembre de 2026

## Estado vigente (prevalece sobre el registro histórico)

- Repositorio público LegacyForge, licencia Apache-2.0, rama principal main. Titular autoriza continuar preparación y colaboración sobre material que tiene derecho a licenciar.
- E5 completado: migración ChromaDB a SQLite/ONNX, PR #5 y #6 fusionadas. Versión 0.4.2. [Evidencia](../docs/progress/E5.md).
- CI: 59 pruebas aprobadas, 3 omitidas, 60 paquetes externos auditados sin avisos conocidos y 395 blobs escaneados sin coincidencias en patrones revisados. Twine, wheel/sdist, plugin ZIP, SBOM, Docker y CLI/MCP instalado validados.
- Artefactos de revisión: [GitHub Actions](https://github.com/JuanmaLopezz/LegacyForge/actions/runs/47510553221/artifacts/15929185762). Issue #4 cerrada.
- Siguiente: revisión humana de procedencia, privacidad y avisos de terceros; registro PyPI, publicación/marketplace y pruebas con pesos ONNX reales, navegador y entorno IBM i autorizado. No publicar automáticamente sin cerrar estas comprobaciones.

## Registro histórico del 4 de diciembre de 2026

El siguiente registro describe A0–E4 y el candidato 0.4.1, no el estado vigente de E5. [Estado comunitario](../docs/COMMUNITY.md).

- MVP A0–A9 y ampliaciones E1–E4 validados localmente. Última entrega: [E4 · distribución para revisión local](../docs/progress/E4.md).
- Rama `feature/legacyforge`, base `ef9e3f6929a9a0aac47ee5836cb5040e715f3c76`. Nombre LegacyForge provisional.
- Motor SQLite/FTS5 con extra Chroma/ONNX. CLI, MCP, REST y biblioteca web comparten catálogo y referencias. El webhook de n8n consulta REST con una clave lectora.
- **Gate final A0–E4: PASS para revisión interna y BLOCKED para publicación.** La comprobación de cierre parte de `d7df25d`. Pasaron 58 pruebas con Edge y ONNX locales, Ruff, el lock, Twine estricto, la instalación desde sdist en aislamiento, el smoke CLI/MCP y la prueba real de Compose y n8n. Se corrigió una regresión de E4 que excluía `docs/PYPI.md` del contexto Docker e impedía construir la imagen.
- E1: 35 pruebas aprobadas en 11,95 s con Edge y pesos ONNX locales. Ruff y lock verificados. En Compose se recuperó la cita tras recrear la API y tras reiniciar n8n. La prueba desmontó su pila y sus volúmenes.
- Wheel 0.2.0 instalada y probada en un entorno vacío con y sin el extra web. SHA-256 de la wheel: `7ad94723e3e1c2d0b9ca3e549326fb179663bf9c96aae3a83ca390a06cccba31`. SHA-256 de la sdist: `0f175eba96d18875d8a75fe16ba4fcce79ac19de58197625abe01409c362ac83`. [Índice de evidencia](../docs/IMPLEMENTATION_STATUS.md).

| Tarea | Estado | Evidencia o dependencia |
|---|---|---|
| A0 | DONE | [Auditoría](../docs/progress/A0.md) |
| A1 | DONE | [Contratos](../docs/progress/A1.md) |
| A2 | DONE | [IBM i y perfiles](../docs/progress/A2.md) |
| A3 | DONE | [Motor local](../docs/progress/A3.md) |
| A4 | DONE | [CLI y MCP](../docs/progress/A4.md) |
| A5 | DONE | [Análisis](../docs/progress/A5.md) |
| A6 | DONE | [Workflow](../docs/progress/A6.md) |
| A7 | DONE | [QA](../docs/progress/A7.md) |
| A8 | DONE | [Empaquetado](../docs/progress/A8.md) |
| A9 | DONE | [Gate y candidatura](../docs/progress/A9.md) |
| E1 | DONE | [Pruebas REST, navegador, Docker y n8n](../docs/progress/E1.md) · [Arranque y migración de clientes](../docs/WEB.md) |
| E2 | DONE | Wheel 0.3.0. Suite local: 40 pruebas aprobadas en 13,40 s, incluidas cinco de E2 repetidas desde la wheel en aislamiento. Contratos Ollama, OpenAI y Anthropic con servidores simulados en loopback. Langfuse con transporte en memoria. Sin envíos externos. Inferencia con pesos generativos y recepción en una instancia real de Langfuse pendientes de disponibilidad local. [Evidencia](../docs/progress/E2.md) |
| E3 | DONE | Wheel 0.4.0. 57 pruebas locales aprobadas en 14,45 s. Claude Code detectó 18 perfiles. Grafo CLI/MCP y tickets comprobados desde una instalación aislada. Doce casos de revisión y tres dialectos probados con fuentes sintéticas. Compilación y ejecución fuera del gate comprobado. [Evidencia y límites](../docs/progress/E3.md) |
| E4 | LOCAL VALIDADO · PUBLICACIÓN PENDIENTE | 0.4.1: wheel y sdist aceptadas por Twine estricto, instalación vía índice HTTP de loopback, plugin con 18 perfiles y MCP conectado, SBOM CycloneDX de 102 componentes y 58 pruebas locales. Pendientes: derechos, licencia, atribución, avisos Chroma, nombre y publicación en registros, Scorecard externo, adopción y candidatura. [Evidencia y hashes](../docs/progress/E4.md) |

## Pendientes históricos antes de publicar 0.4.1

| Estado | Requisito pendiente | Evidencia y criterio de cierre |
|---|---|---|
| BLOCKED | ChromaDB en el candidato completo | `uv audit --locked` detectó CVE-2026-45829 y CVE-2026-45833 (críticas) y CVE-2026-45830 y CVE-2026-45831 (altas) en 1.5.9. Era la versión publicada más reciente y los cuatro avisos carecían de versión corregida indicada. `uv audit --locked --no-extra semantic` registró cero avisos conocidos en 44 paquetes. El uso local reduce la exposición, pero los artefactos completos aún ofrecen el extra vulnerable. Confirmar una corrección, cambiar el backend o preparar y volver a verificar un candidato sin ese extra. [Avisos y alcance](../docs/SECURITY_REVIEW.md). |
| BLOCKED | Titularidad, licencia y privacidad | El titular debe confirmar derechos del código, perfiles, documentación y material derivado de los repositorios auxiliares, decidir licencia y atribución, completar avisos de terceros y revisar datos internos e historial antes de distribuir. [Procedencia](../docs/MIGRATION.md) · [Revisión de release](../docs/RELEASE.md). |
| BLOCKED | Autorización y registros | Visibilidad, PyPI, GitHub Releases y marketplace requieren autorización. La consulta pública del nombre provisional `legacyforge` en PyPI devolvió HTTP 404. La comprobación definitiva del nombre y de la cuenta responsable sigue pendiente. |
| NOT_RUN | Entornos y validaciones externas | CI remota, compilación COBOL y ejecución IBM i. En E2 siguen pendientes la inferencia real y una instancia real de Langfuse. En E3 falta ejecutar agentes con un modelo. El alcance publicado debe reflejar esas limitaciones. |
| NOT_RUN | Adopción y candidatura | Scorecard externo, adopción verificable y elegibilidad personal. El dossier existe y su revisión es independiente de la capacidad técnica local. [Dossier](../docs/OPEN_SOURCE_IMPACT.md). |

La sdist revisada está en `dist/revision-final/`. SHA-256 `2081a7838d4f6cf352d5c30995b7d8b1391d00086c1f941f49fa471df411530f`. Los hashes originales de E4 se conservan en su evidencia histórica.

Los requisitos detallados siguen en [ROUTER](ROUTER.md) y sus módulos. Próximas decisiones humanas en [la revisión de release](../docs/RELEASE.md).
