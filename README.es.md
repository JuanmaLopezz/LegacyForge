# LegacyForge — Plataforma de ingeniería asistida por IA para IBM i

**Conocimiento local, análisis de código y workflows de ingeniería basados en evidencias para COBOL, CL y Db2 for i.**

[English — documentación principal](README.md) · [Arquitectura](docs/ARCHITECTURE.md) · [Evidencias](docs/IMPLEMENTATION_STATUS.md) · [Hoja de ruta](docs/ROADMAP.md)

![Versión](https://img.shields.io/badge/version-0.4.2-blue)
![Python](https://img.shields.io/badge/Python-3.11%2B-blue)
![MCP](https://img.shields.io/badge/MCP-read--only-555)
[![Licencia Apache 2.0](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](LICENSE)
[![CI](https://github.com/JuanmaLopezz/LegacyForge/actions/workflows/ci.yml/badge.svg)](https://github.com/JuanmaLopezz/LegacyForge/actions/workflows/ci.yml)
![Estado](https://img.shields.io/badge/status-early%20development-orange)

> **Estado del proyecto:** herramienta local funcional, validada mediante fuentes sintéticas y pruebas de integración documentadas. El repositorio público recibe contribuciones bajo Apache 2.0. La publicación de paquetes sigue bloqueada por la revisión de procedencia, privacidad y comprobaciones finales de release. No es un compilador, entorno de ejecución ni sistema de despliegue certificado para IBM i.

**Ayúdanos a construir el futuro de la ingeniería COBOL asistida por IA.** Tanto si eres programador, analista funcional, analista técnico o especialista IBM i, tu experiencia cuenta. [Colabora](#construyamos-legacyforge-entre-todos) · [Comparte tu opinión o propone una mejora](https://github.com/JuanmaLopezz/LegacyForge/issues/new/choose) · [Deja una estrella](https://github.com/JuanmaLopezz/LegacyForge)

## Qué es LegacyForge

Los sistemas empresariales legacy acumulan décadas de reglas de negocio, COPYBOOKs compartidos, procesos batch, dependencias de base de datos y documentación operativa. Comprender el alcance de una modificación exige localizar el código afectado y las fuentes funcionales antes de implementar una solución.

LegacyForge reúne un motor documental local, un analizador estático de código, workflows de revisión y 18 perfiles de ingeniería asistida por IA. Permite abordar preguntas como:

- ¿Qué programas y procesos dependen de un COPYBOOK?
- ¿Dónde está documentada una regla de negocio y cuál es el pasaje exacto que la respalda?
- ¿Qué llamadas, objetos SQL, archivos e interfaces deben revisarse?
- ¿Qué evidencias, pruebas y aprobaciones faltan en una propuesta?
- ¿Cómo proporcionar contexto relevante a Claude Code o Codex sin cargar repetidamente todo el proyecto?

Su plataforma principal es IBM i (AS/400), con especial atención a ILE COBOL, CL/CLLE y Db2 for i. También incluye un subconjunto de análisis léxico para GnuCOBOL y Enterprise COBOL. La recuperación de conocimiento y el análisis estático no necesitan una conexión a un IBM i real.

## Funcionalidades

| Componente | Capacidad |
|---|---|
| Equipo de ingeniería IA | 18 perfiles, adaptadores nativos Claude Code y flujo secuencial Codex |
| Motor documental | Ingesta, citas versionadas, SQLite FTS5 y búsqueda semántica/híbrida opcional |
| Análisis de código | Símbolos, referencias, dependencias, ciclos e impacto directo/transitivo |
| Workflows | 12 casos de revisión y flujo de diseño de impacto |
| MCP | Acceso de lectura a conocimiento, análisis y evidencias de tickets |
| CLI | Indexación, búsqueda, análisis, generación de kits y servicios |
| Web y REST | Subida, búsqueda, consulta de citas y borrado confirmado |
| Automatización | Docker Compose y webhook autenticado de n8n |
| Generación opcional | Selección de extractos con Ollama, Anthropic u OpenAI |
| Observabilidad | Métricas opcionales en Langfuse local sin contenido de consultas |
| Distribución | Wheel, sdist, plugin local Claude Code e inventario SBOM |

## 1. Arquitectura

```mermaid
flowchart TD
    DOC["Documentos y fuentes exportadas"] --> K["Motor de conocimiento"]
    SRC["Fuentes COBOL / CL / SQL"] --> A["Analizador estático"]
    K --> DB["SQLite + FTS5"]
    K -. opcional .-> V["ONNX local + SQLite"]
    A --> G["Grafo de dependencias"]
    DB --> W["Workflows de revisión"]
    G --> W
    W --> T["Tickets y evidencias"]
    CLI["CLI"] --> K
    CLI --> A
    CLI --> W
    MCP["MCP de lectura"] --> DB
    MCP --> G
    MCP --> T
    CLIENT["Claude Code / Codex"] --> MCP
    WEB["Web / REST"] --> K
    N["n8n opcional"] --> WEB
```

La CLI, MCP, REST y los workflows comparten un motor Python y un catálogo por proyecto. SQLite conserva el contenido y su procedencia. La raíz autorizada y el identificador de proyecto delimitan el ámbito de trabajo.

[Arquitectura](docs/ARCHITECTURE.md) · [Procedencia de componentes](docs/MIGRATION.md)

## 2. Equipo de 18 agentes especializados

| Perfil | Responsabilidad |
|---|---|
| Líder técnico | Alcance, riesgos y coordinación |
| Analista funcional | Requisitos, reglas de negocio y aceptación |
| Analista programador | Diseño técnico, interfaces y estructuras |
| Programador batch | ILE COBOL, archivos y transacciones |
| Programador interactivo | COBOL interactivo y pantallas DDS |
| Programador CL | CL/CLLE, trabajos y compilación |
| Programador Db2 | SQL embebido y objetos de base de datos |
| Arquitecto | Arquitectura IBM i e integraciones |
| Seguridad | Autorizaciones y revisión de seguridad |
| QA | Planes de prueba y regresión |
| Estándares | Revisión de código y convenciones |
| SCM | Control de versiones y preparación de releases |
| Documentalista | Documentación técnica y runbooks |
| Ingeniero de conocimiento | Ingesta, recuperación y citas |
| Analista de impacto | Dependencias y alcance de cambios |
| Ingeniero de modernización | Evolución incremental del código legacy |
| Investigador de incidentes | Análisis de problemas y evidencias |
| Ingeniero de rendimiento | Revisión y propuestas de optimización |

Los perfiles canónicos residen en `agents/`, y sus adaptadores de Claude Code en `.claude/agents/`. Definen entradas, entregables, herramientas permitidas, presupuesto inicial y escalado. Codex utiliza [AGENTS.md](AGENTS.md) para seleccionar perfiles y transferir evidencias de forma secuencial. El descubrimiento de los 18 agentes está validado; su ejecución completa con un modelo queda pendiente.

El kit incluye además plantillas COBOL batch, interactivo y COPYBOOK, CL batch y compilación, procedimientos almacenados Db2, guías de estilo, especificaciones técnicas, planes de prueba y runbooks.

## 3. Motor de conocimiento local

LegacyForge reúne las capacidades documentales exploradas en DocuSense y AskMyDocs en un único motor independiente de ambos proyectos.

| Formato | Localizador |
|---|---|
| Texto, Markdown, JSON, YAML y logs | Ubicación textual |
| COBOL, CL, SQL, DDS, RPG y COPYBOOK | Ubicación en el fuente |
| PDF con capa de texto | Página |
| DOCX | Párrafo del cuerpo |
| XLSX | Hoja y fila |
| CSV | Registro lógico |

Cada fragmento conserva identidad, SHA-256, versión y ubicación. El catálogo deduplica contenido, conserva identidades por ruta, gestiona actualizaciones transaccionales y mantiene la última revisión correcta si falla una reingesta.

Estrategias disponibles:

- **FTS5:** búsqueda léxica local sin claves ni modelos.
- **Semántica:** embeddings ONNX locales y almacenamiento vectorial SQLite opcional.
- **Híbrida:** combinación de posiciones léxicas y similitud coseno.

Es necesario reconstruir el índice vectorial tras cambiar el catálogo o modelo. No se admite XLS antiguo, OCR ni interpretación visual. XLSX utiliza valores de fórmulas en caché; el texto EBCDIC requiere seleccionar una codificación apropiada.

**Migración semántica (0.4.2):** LegacyForge sustituye ChromaDB por vectores en SQLite con búsqueda coseno exacta. Reconstruye el índice con el modelo local de confianza tras actualizar. FTS5 sigue funcionando sin modelos. La migración superó CI remota; consulta las evidencias de release. [Motor documental](docs/KNOWLEDGE.md) · [Seguridad](docs/SECURITY_REVIEW.md).

## 4. Analizador de código y dependencias

Construye una instantánea léxica de un conjunto explícito de fuentes y conserva líneas y hashes como evidencia:

- PROGRAM-ID, divisiones, secciones, párrafos y jerarquía de datos.
- Dependencias COPY, calificación y referencias REPLACING compatibles.
- CALL literal y dinámico, PERFORM y THRU.
- SELECT, FD, operaciones y referencias básicas a archivos/dispositivos.
- SQL embebido, tablas, vistas, procedimientos, DDL básico y COMMIT/ROLLBACK.
- Relaciones CL con programas y archivos.
- Símbolos, referencias, ciclos y dependientes directos y transitivos.

Los dialectos disponibles son `ibmi`, `gnucobol` y `enterprise`, con formato automático, fijo o libre. Las referencias ambiguas y dinámicas conservan su incertidumbre. No se expande completamente COPY REPLACING; el análisis completo DDS/RPG, SQL dinámico y miembros con múltiples programas quedan fuera del subconjunto verificado.

No sustituye la compilación ni la ejecución en una partición IBM i autorizada. [Dialectos](docs/progress/E3.md) · [Alcance IBM i](docs/IBM_I.md).

## 5. Workflows y tickets de ingeniería

Cada ticket combina evidencias documentales, dependencias, un encargo específico y estado de revisión. Se comprueba la vigencia de las citas y del grafo, y se bloquea una propuesta ante falta de evidencia requerida o fallos de lint.

| Caso | Entrada requerida |
|---|---|
| `functional`, `new-program`, `documentation` | Consulta |
| `impact`, `code-review`, `sql` | Símbolo o ruta |
| `design`, `interactive`, `incident`, `modernization`, `performance`, `testing` | Ambas |

El comando original `workflow` genera un diseño basado en impacto. La revisión de estándares, QA y seguridad, la aprobación humana y la ejecución IBM i son pasos diferenciados. MCP permite recuperar el manifiesto y las evidencias del ticket.

## 6. Inicio rápido sin claves API

Requisitos: Git, Python 3.11+ con SQLite FTS5 y [uv](https://docs.astral.sh/uv/). La instalación necesita acceso a las dependencias; después la demo sintética funciona offline.

```sh
git clone https://github.com/JuanmaLopezz/LegacyForge.git
cd LegacyForge
uv sync --locked
uv run legacyforge doctor
uv run legacyforge kit demo-kit
uv run legacyforge --root demo-kit index examples/demo/guide.md
uv run legacyforge --root demo-kit search liquidación
uv run legacyforge --root demo-kit analyze examples/demo/src/POSTBATCH.cbl examples/demo/src/UPDATEBAL.cbl examples/demo/src/LEDGER.cpy examples/demo/src/RUNPOST.clle
uv run legacyforge --root demo-kit impact LEDGER
uv run legacyforge --root demo-kit workflow LF-001 LEDGER liquidación
```

```mermaid
flowchart LR
    RUNPOST["RUNPOST.clle"] --> POSTBATCH["POSTBATCH.cbl"]
    POSTBATCH --> LEDGER["LEDGER.cpy"]
    UPDATEBAL["UPDATEBAL.cbl"] --> LEDGER
```

POSTBATCH y UPDATEBAL dependen directamente de LEDGER. RUNPOST depende transitivamente a través del batch. El ticket en `demo-kit/workspaces/<clave-del-proyecto>/LF-001/` reúne las fuentes funcionales, el grafo y el diseño. Utiliza nombres nuevos de kit y ticket al repetir. Con la wheel instalada, omite `uv run`.

## 7. CLI y MCP

| Comando | Función |
|---|---|
| `doctor` | Comprobar el entorno |
| `kit` | Crear proyecto de ejemplo |
| `index` | Indexar rutas explícitas |
| `search` | Recuperar evidencias |
| `vectors` | Construir/reconciliar índice vectorial opcional |
| `delete` | Previsualizar borrado; requiere confirmación para ejecutarlo |
| `analyze` | Construir instantánea del grafo |
| `graph` | Consultar declaraciones y referencias |
| `impact` | Obtener dependientes directos y transitivos |
| `workflow` | Generar ticket de impacto a diseño |
| `review` | Generar ticket de revisión específico |
| `answer` | Seleccionar extracto citado con un modelo opcional |
| `mcp` | Servidor MCP stdio de lectura |
| `serve` | API y biblioteca web local |

Las opciones globales `--root` y `--project` preceden al subcomando. Consulta `legacyforge --help` y la ayuda de cada comando.

Con el ejecutable instalado y disponible en PATH, registra MCP en el cliente:

```sh
claude mcp add --transport stdio --scope local legacyforge -- legacyforge --root "/ruta/al/proyecto" --project demo mcp
codex mcp add legacyforge -- legacyforge --root "/ruta/al/proyecto" --project demo mcp
```

Las 13 herramientas MCP de lectura son:

- Conocimiento: `search_knowledge`, `get_document`, `get_document_excerpt`, `list_documents`.
- Contexto: `get_project_context`, `get_ticket_context`.
- Código: `find_symbol`, `find_references`, `get_dependencies`, `analyze_impact`, `inspect_source_graph`, `search_code`, `validate_source`.

El servidor no permite mutaciones mediante MCP. La recuperación no requiere claves de proveedor, aunque el cliente IA puede transmitir los extractos a su propio proveedor. Usa únicamente material autorizado.

[Configuración de clientes](docs/CLIENTS.md) · [Plugin Claude Code](docs/progress/E4.md).

## 8. Biblioteca web, API REST y n8n

La interfaz permite subir documentos, consultar metadatos, buscar y reabrir citas. CLI y API comparten el catálogo del mismo proyecto. Hay credenciales separadas de lectura y escritura.

Arranque nativo en PowerShell:

```powershell
uv sync --locked --extra web
python scripts/init_web_secrets.py
$env:LEGACYFORGE_API_TOKEN_FILE = (Resolve-Path .legacyforge/secrets/api_writer).Path
$env:LEGACYFORGE_READ_TOKEN_FILE = (Resolve-Path .legacyforge/secrets/api_reader).Path
uv run --locked --extra web legacyforge --root . --project demo serve
```

Abre [http://127.0.0.1:8765/](http://127.0.0.1:8765/) y utiliza la clave correspondiente. No subas secretos a Git. La API ofrece salud, información del proyecto, subida, listado, búsqueda, resolución de citas y borrado confirmado. Su esquema está en `/openapi.json`.

```powershell
python scripts/init_web_secrets.py
docker compose up --build -d --wait gateway
docker compose --profile n8n up -d --wait n8n
```

Compose publica el gateway en loopback y mantiene API y n8n en redes internas. El webhook opcional `/webhook/legacyforge-search` consulta el catálogo con permisos de lectura. Los catálogos nativo y de contenedor son independientes.

[Configuración completa, endpoints y migración de clientes](docs/WEB.md).

## 9. Generación opcional y eficiencia de contexto

La generación es independiente de la indexación y el análisis. El comando `answer` selecciona un pasaje exacto entre hasta cinco fuentes FTS5 y verifica documento, versión y fragmento. Devuelve `insufficient_evidence` ante selección inválida o ausencia de fuentes; la relevancia requiere revisión humana.

```sh
uv run legacyforge --root demo-kit answer "liquidación" --provider ollama --model <modelo-instalado>
```

Ollama requiere un servicio local y modelo instalado; OpenAI y Anthropic requieren claves API dedicadas y consentimiento por consulta con `--allow-cloud`. Las llamadas cloud pueden transmitir extractos y generar cargos independientes de las suscripciones.

La eficiencia se persigue mediante recuperación selectiva, perfiles especializados, entregas acotadas entre roles, persistencia de tickets y reutilización del catálogo. La generación tiene presupuesto configurable (8.192 bytes por defecto) y salida limitada a 512 tokens. Langfuse local es opcional y registra métricas sin enviar texto de la consulta o fuentes.

No se ha medido todavía el ahorro de tokens real. Los contratos de proveedores se probaron con servidores simulados, no con inferencia real. [Generación y métricas](docs/progress/E2.md).

## 10. Organización del repositorio

```text
src/legacyforge/      Motor Python, CLI, MCP, REST, web y generación
agents/               Perfiles canónicos
.claude/agents/       Adaptadores Claude Code
config/               Configuración
standards/            Guías COBOL, CL y SQL
templates/            Plantillas de código y documentación
examples/demo/       Fuentes sintéticas y guía funcional
tests/                Pruebas automatizadas
benchmarks/           Evaluación reproducible
scripts/              Build, sincronización y smoke tests
deploy/               Configuración gateway y n8n
docs/                 Arquitectura, evidencias y roadmap
workspaces/           Convención de tickets
AGENTS.md             Instrucciones Codex
CLAUDE.md             Instrucciones Claude Code
```

El plan de desarrollo emplea módulos por tarea y registros persistentes para limitar el contexto cargado.

## 11. Validación y madurez

### Línea de desarrollo 0.4.2

El candidato 0.4.2 superó [GitHub Actions](https://github.com/JuanmaLopezz/LegacyForge/actions/runs/47510553221) el 5 de diciembre de 2026: 59 pruebas correctas, 3 omitidas, 60 paquetes externos auditados sin vulnerabilidades conocidas y 395 objetos Git escaneados sin coincidencias con los patrones de credenciales revisados. También superó Twine estricto, construcción de wheel/sdist/plugin, comprobaciones de licencia, construcción Docker e instalación aislada con CLI/MCP. Son resultados de la revisión probada, no garantías de seguridad, confidencialidad o preparación para producción. [Evidencia de release](docs/progress/E5.md).

### Evidencia histórica 0.4.1 (4 de diciembre de 2026):

| Comprobación | Resultado registrado |
|---|---|
| Suite local | 58 pruebas superadas |
| Ruff | Lint y formato correctos |
| Distribución Python | Wheel y sdist aceptadas por Twine estricto |
| Instalación aislada | Smoke tests desde wheel/sdist e índice local |
| Plugin Claude Code | 18 perfiles reconocidos y MCP conectado |
| MCP | Negociación stdio y recuperación de evidencias |
| Web y automatización | Navegador, REST, Compose y n8n probados |
| Evaluación sintética original | 4/4 citas y 4/4 aristas esperadas |
| Inventario | SBOM CycloneDX de 102 componentes |

Son resultados registrados en el repositorio, no certificación independiente ni evidencia de adopción productiva. Quedan pendientes inferencia real de agentes, recepción real Langfuse, compilación GnuCOBOL y compilación/ejecución IBM i.

```sh
uv sync --locked
uv run pytest -q
uv run ruff check .
uv run ruff format --check .
uv run python benchmarks/evaluate.py
```

Las pruebas opcionales de navegador y semántica requieren sus prerrequisitos documentados. [Evaluación](docs/EVALUATION.md) · [Evidencias](docs/IMPLEMENTATION_STATUS.md) · [Distribución](docs/progress/E4.md).

## 12. Seguridad, hoja de ruta y licencia

**Ejemplos ficticios:** Los nombres de entidades bancarias, bibliotecas IBM i, programas, objetos de base de datos, tickets y escenarios operativos utilizados en los ejemplos del proyecto son ficticios o sintéticos. Las referencias históricas a uso interno, equipos y procesos de aprobación describen escenarios ilustrativos de desarrollo y no hacen referencia a ninguna empresa, cliente o entorno corporativo real.

LegacyForge está diseñado para un operador local de confianza, no para un servicio multiusuario expuesto a Internet. Delimita rutas, separa credenciales, exige operaciones de escritura explícitas y trata las fuentes recuperadas como datos. No realiza despliegues ni ejecuciones en producción IBM i. Las copias del catálogo pueden incluir documentos originales; el borrado lógico no es borrado forense. Los controles locales no acreditan cumplimiento normativo.

La auditoría histórica registró cuatro avisos abiertos en ChromaDB 1.5.9. La línea de desarrollo actual lo sustituye por un índice vectorial transaccional SQLite. La búsqueda exacta recorre los vectores disponibles; no hay mediciones de escalabilidad. La migración superó auditoría y empaquetado remotos. Antes de distribuir quedan la revisión de procedencia y privacidad y las comprobaciones finales de los artefactos.

Próximos objetivos: validar workflows con modelos reales, ampliar cobertura de dialectos, medir la búsqueda semántica a escala, mantener CI remota, ejecutar pruebas IBM i autorizadas, completar las revisiones de publicación y aprender de las aportaciones de la comunidad.

### Construyamos LegacyForge entre todos

LegacyForge es una invitación a la comunidad COBOL a construir algo útil entre todos. Décadas de conocimiento acumulado por programadores y analistas merecen conservarse, compartirse y potenciarse con las herramientas actuales. Queremos que la evolución del proyecto responda a las necesidades de quienes trabajan cada día con sistemas legacy.

**Todo el mundo puede aportar, incluso sin escribir código.**

- ⭐ **Deja una estrella en GitHub** si consideras interesante el proyecto. Ayuda a que otros profesionales lo descubran.
- **Comparte tu experiencia y feedback:** cuéntanos qué problemas encuentras en tu trabajo diario, qué funciona, qué falta y qué mejoras te resultarían útiles. [Abre una issue](https://github.com/JuanmaLopezz/LegacyForge/issues/new/choose).
- **Prueba la demo sintética:** comparte resultados reproducibles, dificultades de instalación o comportamientos inesperados. La búsqueda FTS5 y el análisis estático básico no necesitan claves API de IA.
- **Aporta código, pruebas o documentación:** mejora la cobertura COBOL/CL/SQL, los perfiles de agentes, los workflows, ejemplos, usabilidad o traducciones. Consulta las [tareas para nuevos colaboradores](https://github.com/JuanmaLopezz/LegacyForge/issues?q=is%3Aissue+is%3Aopen+label%3A%22good+first+issue%22) o crea un [fork](https://github.com/JuanmaLopezz/LegacyForge/fork) y envía una pull request.
- **Difunde el proyecto:** compártelo con compañeros y comunidades COBOL e IBM i.

### Condiciones de colaboración y uso responsable

Aporta únicamente material que tengas derecho a compartir bajo Apache-2.0. Utiliza ejemplos sintéticos y reproducibles; nunca subas código de empresas o clientes, documentación confidencial, credenciales ni datos empresariales o personales reales. Conserva los avisos exigidos de terceros y verifica las contribuciones asistidas por IA antes de enviarlas. Las aportaciones se revisan antes de integrarse. Comunica posibles vulnerabilidades en privado según [SECURITY.md](SECURITY.md).

LegacyForge está en desarrollo activo y diseñado para un operador local de confianza. El código se ofrece bajo los términos de Apache-2.0, sin garantías. Revisa los resultados antes de utilizarlos: no constituyen una aprobación para producción, certificación normativa ni sustituyen las pruebas en un entorno IBM i autorizado. Las revisiones pendientes de procedencia, privacidad y publicación externa se documentan en [RELEASE.md](docs/RELEASE.md). El resultado de CI no certifica todas las configuraciones.

**Construyamos juntos un mejor ecosistema de ingeniería para desarrolladores y analistas COBOL.**

[Seguridad](docs/SECURITY_REVIEW.md) · [Política de seguridad](SECURITY.md) · [Release](docs/RELEASE.md) · [Roadmap](docs/ROADMAP.md) · [Contribuciones](CONTRIBUTING.md) · [Changelog](CHANGELOG.md).

**Licencia:** el material original de LegacyForge se ofrece bajo [Apache 2.0](LICENSE), en la medida de los derechos de sus licenciantes. Consulta [NOTICE](NOTICE) para atribución y derechos de terceros. Las dependencias conservan sus licencias. La revisión de procedencia y privacidad continúa; no se conceden derechos sobre material empresarial o ajeno. Los artefactos Python y Claude Code no están publicados en PyPI o marketplaces.

LegacyForge es un proyecto independiente, sin afiliación ni respaldo implícito de los titulares de las tecnologías mencionadas.
