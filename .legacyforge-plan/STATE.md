# Estado operativo · 4 de diciembre de 2026

- MVP A0–A9 y ampliaciones E1–E4 validados localmente. Última entrega: [E4 · distribución para revisión local](../docs/progress/E4.md).
- Rama `feature/legacyforge`, base `ef9e3f6929a9a0aac47ee5836cb5040e715f3c76`. Nombre LegacyForge provisional.
- Motor SQLite/FTS5 con extra Chroma/ONNX. CLI, MCP, REST y biblioteca web comparten catálogo y referencias. El webhook de n8n consulta REST con una clave lectora.
- Distribución y cambios de licencia/visibilidad pendientes de autorización. Chroma tiene cuatro avisos abiertos. IBM i y CI remota sin ejecutar. Elegibilidad de candidatura sin verificar.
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

Los requisitos detallados siguen en [ROUTER](ROUTER.md) y sus módulos. Próximas decisiones humanas en [la revisión de release](../docs/RELEASE.md).
