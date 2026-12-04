# ADR 1 · Núcleo local y contratos

Se adopta un único paquete Python 3.11+ con modelos Pydantic en los límites. Los adaptadores llaman al dominio en proceso. SQLite alberga catálogo y búsqueda léxica, con transacciones por documento. Un índice vectorial secundario puede reconstruirse a partir del catálogo. La estrategia de búsqueda se devuelve con cada resultado. Delimitar por proyecto y ruta lógica precede a la consulta.

Las ubicaciones son inclusivas y comienzan en uno. Un resultado identifica revisión y fragmento. El grafo conserva las referencias sin destino junto con su expresión. El workflow distingue verificaciones locales y aprobaciones pendientes. uv.lock fija las versiones probadas para desarrollo. Las capacidades opcionales declaran sus dependencias al implementarse.
