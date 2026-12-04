# LegacyForge para IBM i

La CLI incluye generación opcional con citas y métricas. [Proveedores, consentimiento y pruebas locales](docs/progress/E2.md).

Localiza qué programas dependen de un COPYBOOK y prepara un diseño con referencias comprobables. La CLI y el servidor MCP de lectura comparten un motor Python local. El kit incluye dieciocho perfiles de Claude Code e instrucciones para el flujo secuencial de Codex. [Dialectos y tickets de revisión](docs/progress/E3.md).

## Probar el cambio de precisión de LEDGER

Desde el checkout con uv y Python 3.11+:

```sh
uv sync --locked
uv run legacyforge doctor
uv run legacyforge kit demo-kit
uv run legacyforge --root demo-kit index examples/demo/guide.md
uv run legacyforge --root demo-kit search liquidación
uv run legacyforge --root demo-kit analyze examples/demo/src/POSTBATCH.cbl examples/demo/src/UPDATEBAL.cbl examples/demo/src/LEDGER.cpy examples/demo/src/RUNPOST.clle
uv run legacyforge --root demo-kit impact LEDGER
uv run legacyforge --root demo-kit workflow LF-001 LEDGER liquidación
```

POSTBATCH y UPDATEBAL comparten el COPYBOOK. RUNPOST lanza el batch. El ticket en `demo-kit/workspaces/<clave-del-proyecto>/LF-001/` contiene las líneas que justifican esas dependencias, la fuente funcional y las revisiones pendientes. Para limitarse al análisis, terminar en `impact`. Con una wheel instalada se usan los mismos comandos sin el prefijo `uv run`.

La biblioteca web permite subir un documento, buscarlo y abrir la cita exacta. Instala el extra `web` para el arranque nativo o utiliza Docker Compose. El perfil opcional de n8n consulta el mismo catálogo con una clave de lectura. [Arranque, API y migración de clientes](docs/WEB.md).

La búsqueda por texto en la CLI funciona sin claves ni descargas de modelos. El extra semántico usa pesos locales y tiene una revisión de seguridad pendiente para distribución. El repositorio es de uso interno. [Integración MCP](docs/CLIENTS.md) · [Motor](docs/KNOWLEDGE.md) · [Evidencias](docs/IMPLEMENTATION_STATUS.md) · [Revisión de seguridad](docs/SECURITY_REVIEW.md) · [Alcance pendiente](docs/ROADMAP.md).
