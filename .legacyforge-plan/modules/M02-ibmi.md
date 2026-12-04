# M02 — Especialización y corrección IBM i (A2)

## Trabajo
- Auditar todos los agentes, guías, plantillas COBOL/CL/SQL y configuración. Eliminar confusiones z/OS: CICS, COMMAREA, JCL, SDSF, RMF, IFCID, datasets y DB2 SSID fuera de su ámbito; conservar comparaciones explícitas si aportan valor.
- Validar con documentación oficial IBM por versión: ILE COBOL, CL/CLLE, Db2 for i, DDS, PF/LF/DSPF, activation groups, library lists, job queues, job logs, journaling, commitment control, SQLCODE/SQLSTATE, CCSID/codificaciones, autoridades de objetos, RDi y SCM, compilación/precompilación SQL. No presentar versiones ni sintaxis supuestas como hechos.
- Revisar cuatro divisiones, formato fijo/libre configurable, límites de columnas, SQL estático o dinámico según proyecto, naming, convenciones y estándares reales. No imponer reglas que no correspondan al dialecto.
- Revisar plantillas batch, interactivo, COPYBOOK, CL compilación/ejecución y stored procedures: apertura/cierre, FILE STATUS, códigos de retorno, errores, transacciones, rollback, journaling, idempotencia/reinicio, precisión decimal, datos de prueba y condiciones de recuperación.
- Generalizar `config/project_config.yaml` con perfiles por proyecto: versión IBM i/Db2/ILE, bibliotecas y objetos, entornos, SCM, idioma, normas, herramientas. Configuración de ejemplo sintética; no indexar ni versionar configuración sensible real. Eliminar supuestos rígidos y contactos ficticios presentados como reales.
- Documentar referencias IBM por versión, limitaciones, diferencias entre GnuCOBOL e ILE COBOL. Si se usa GnuCOBOL, tests solo del subconjunto compatible; no decir que se compiló en IBM i. Las tareas reales de IBM i requieren autorización y entorno de prueba, nunca producción.

## Gate A2 (plataforma)
Revisión de agentes y plantillas con inventario de cambios, ejemplos sintéticos, validación estática/compilador disponible con resultados reales y discrepancias pendientes. Las plantillas corregidas deben incluir advertencias de supuestos y comandos no ejecutados. Cumplir M07 S3.
