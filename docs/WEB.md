# Biblioteca local de LegacyForge

La API y la interfaz web abren el catálogo del proyecto seleccionado al arrancar. Una fuente indexada mediante la web queda disponible para la CLI, MCP y los tickets del mismo proyecto. SQLite conserva los bytes de la subida y la procedencia de cada fragmento.

## Arrancar desde el checkout en PowerShell

```powershell
uv sync --locked --extra web
python scripts/init_web_secrets.py
$env:LEGACYFORGE_API_TOKEN_FILE = (Resolve-Path .legacyforge/secrets/api_writer).Path
$env:LEGACYFORGE_READ_TOKEN_FILE = (Resolve-Path .legacyforge/secrets/api_reader).Path
uv run --locked --extra web legacyforge --root . --project demo serve
```

Abre `http://127.0.0.1:8765/` e introduce el contenido de `api_writer` para indexar o borrar, o el de `api_reader` para consultar. Elige **Documentos** para subir una guía y **Buscar** para localizar un término. **Abrir cita** vuelve a leer el fragmento por su identificador y muestra su ubicación y versión. El historial conserva las últimas ocho consultas durante la sesión. Desconectar limpia la clave, los resultados y el historial de la página.

El generador conserva las claves existentes. Guarda su directorio en una ubicación accesible solo al operador. En Windows se heredan los permisos de la carpeta. Se puede seleccionar otra con `LEGACYFORGE_SECRETS_DIR` y ajustar las dos rutas del ejemplo. La CLI también acepta las claves por las variables homónimas sin el sufijo `_FILE`. El valor del fichero tiene prioridad. Con la wheel instalada con el extra `web`, ejecuta `legacyforge --root . --project demo serve` en ese entorno. Usa Ctrl+C para terminar.

## API v1

El esquema de la instancia está en `/openapi.json`. En las rutas de proyecto se envía la cabecera `Authorization: Bearer <clave>`. La raíz del proyecto y su identificador los fija el operador al arrancar. Para cambiar de puerto utiliza `serve --port 8766`.

| Método y ruta | Acceso | Entrada y resultado |
|---|---|---|
| `GET /health` | Público | Comprueba SQLite y devuelve `{"status":"ok"}`. |
| `GET /api/v1/project` | Lectura | Proyecto, documentos, fragmentos, permiso efectivo y estrategias disponibles. |
| `POST /api/v1/documents?filename=guia.md` | Escritura | Cuerpo binario `application/octet-stream` de hasta 8 MiB. Devuelve los metadatos de la revisión. Para texto exportado se admite el parámetro `encoding`. |
| `GET /api/v1/documents?limit=50&offset=0` | Lectura | Página de documentos. El máximo son 100 por petición. |
| `GET /api/v1/documents/{document_id}` | Lectura | Metadatos de la revisión vigente, incluida la huella SHA-256. |
| `POST /api/v1/search` | Lectura | JSON con `query`, y opcionalmente `limit` (1–50), `strategy` y `document_id`. Devuelve una lista de fragmentos con texto, puntuación y referencia. Una búsqueda sin coincidencias devuelve `[]`. |
| `GET /api/v1/documents/{document_id}/chunks/{chunk_id}` | Lectura | Resuelve una cita contra la revisión vigente. Devuelve 404 si ya no está en el catálogo. |
| `DELETE /api/v1/documents/{document_id}?confirm=true` | Escritura | Borra la entrada activa y la copia de la subida. Devuelve 204. Sin confirmación devuelve 409. |

Cada subida admite un único nombre de archivo. El motor lo registra como `.uploads/<nombre>` dentro del catálogo. Repetir nombre y contenido conserva la revisión. Cambiar el contenido crea una nueva versión con el mismo identificador de documento. Los ficheros ya presentes en el proyecto se indexan con `legacyforge index <ruta-relativa>`. Formatos, límites de extracción y codificaciones en [Motor de conocimiento](KNOWLEDGE.md).

FTS5 está disponible en la instalación web y en Compose. Para búsqueda semántica o híbrida en ejecución nativa, instala también el extra `semantic`. Prepara el índice con `legacyforge --root . --project demo vectors --model <directorio-local>` y arranca `serve --model <directorio-local>` en el mismo proyecto. Reconstruye los vectores después de modificar el catálogo. La política de distribución del extra figura en la [revisión de seguridad](SECURITY_REVIEW.md).

## Docker y webhook de n8n

Desde el checkout con Docker Compose v2 y contenedores Linux, usa el mismo generador de claves. El primer build necesita acceso a las imágenes y dependencias, o una caché local preparada.

```powershell
python scripts/init_web_secrets.py
docker compose up --build -d --wait gateway
docker compose --profile n8n up -d --wait n8n
```

La primera orden de Compose sirve API y web en `127.0.0.1:8765`. La segunda habilita la automatización. Para cambiar el puerto publicado define `LEGACYFORGE_PORT` antes de levantar la pila. El catálogo del contenedor utiliza el volumen `catalog`, independiente del directorio nativo. n8n usa `n8n_data` para el flujo y sus credenciales cifradas. Conserva `n8n_encryption` junto con las copias de seguridad del volumen. Para detener ambos servicios y conservar los datos, usa `docker compose --profile n8n down`.

Con un documento sobre «liquidación» indexado en la biblioteca de Compose, el siguiente ejemplo devuelve sus citas.

```powershell
$hook = @{ 'X-LegacyForge-Webhook' = (Get-Content .legacyforge/secrets/webhook_key -Raw).Trim() }
$busqueda = @{ query = 'liquidación'; limit = 3 } | ConvertTo-Json
$resultado = Invoke-RestMethod -Method Post -Uri 'http://127.0.0.1:8765/webhook/legacyforge-search' -Headers $hook -ContentType 'application/json; charset=utf-8' -Body ([Text.Encoding]::UTF8.GetBytes($busqueda))
$resultado.hits | Select-Object text, reference
```

El webhook recibe el mismo cuerpo que la búsqueda REST y devuelve `{"hits":[...]}`. La clave de entrada es distinta del token de lectura que n8n presenta a la API. El gateway solo dirige esa ruta a n8n. La red interna aísla los procesos de API y n8n, la protección SSRF de n8n está activa, y el flujo fija el destino en `api` con redirecciones desactivadas. El editor está deshabilitado. Para sustituir una clave de acceso, baja la pila, reemplaza su fichero en el directorio privado y repite las órdenes de arranque. El inicializador actualiza sus credenciales si cambian la clave de lectura, la del webhook o el flujo.

## Migración de clientes

| Operación | DocuSense | askmydocs | LegacyForge |
|---|---|---|---|
| Salud y estado | `/estado` | `/health` | `/health` para disponibilidad y `/api/v1/project` para los contadores. |
| Ingesta y subida | `/ingestar`, `/subir` | `/documents/upload` | Enviar bytes y nombre a `POST /api/v1/documents` o usar la CLI para ficheros del proyecto. |
| Gestión y consulta de fuentes | `/documentos/{nombre}` | `/documents/`, `/documents/{document_id}` | Listar para obtener el ID. Usarlo para metadatos, citas y borrado confirmado. Para leer una fuente por API, resolver sus fragmentos. |
| Consulta | `/consulta` | `/query/` | `POST /api/v1/search` entrega evidencia recuperada. La generación de respuestas pertenece a E2. |

Las pruebas usan documentos sintéticos, un operador local y claves efímeras. El borrado retira la fuente del catálogo lógico. Las copias de seguridad y el ciclo de vida de los volúmenes quedan bajo control del operador. [Pruebas reproducibles de E1](progress/E1.md).
