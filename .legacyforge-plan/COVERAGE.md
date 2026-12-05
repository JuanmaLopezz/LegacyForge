# Trazabilidad del prompt maestro anterior — consulta excepcional

Esta matriz documenta el alcance vigente del plan modular y su organización en 18 áreas, evitando almacenar un megaprompt duplicado. Se han añadido protocolo de carga, estado y delegación; el nombre LegacyForge sigue siendo provisional. La ejecución se divide en MVP vertical y backlog: no se eliminan requisitos por no pertenecer al MVP.

| Sección original | Nuevo destino |
|---|---|
| 1 Repositorios de origen | M00; POLICY P2 |
| 2 Principios de desarrollo | POLICY P1–P5; M01 |
| 3 Auditoría inicial | M00; M07 S1 |
| 4 Arquitectura objetivo | M01 |
| 5 Perfeccionamiento de agencia | M03 A–B; M02 |
| 6 Orquestación de agentes | M03 W; M01 C2; templates/DELEGATION y WORKFLOW |
| 7 Motor unificado | M04; M01 C1 |
| 8 Integración MCP | M05; M07 S2 |
| 9 Analizador estático | M06; M01 C3 |
| 10 Conocimiento IBM i | M02; M07 S3 |
| 11 Seguridad y privacidad | M07; POLICY P3 |
| 12 Proveedores IA | M09 P; M04 K4–K5; M05 |
| 13 UX | M05 CLI; M09 E1 |
| 14 Calidad y pruebas | M08 |
| 15 Open source | M10; M07 S1 |
| 16 Impacto y participación comunitaria | M11 |
| 17 Plan implementación | ROUTER; STATE; M00; templates/TASK |
| 18 Criterios finalización | M12; gates de cada módulo |

Decisiones nuevas: se organiza la implementación por dependencias; se priorizan CLI/MCP, recuperación y análisis local; UI, integraciones y cobertura avanzada quedan en backlog hasta validar el MVP. Se añade control explícito de publicación y de envíos externos. No confundir alcance objetivo con hechos ya implementados. No cargar esta matriz automáticamente.
