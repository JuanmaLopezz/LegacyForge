# Área de trabajo — Requerimientos y Tickets

Cada requerimiento o ticket debe tener su propio subdirectorio aquí.

## Estructura por ticket

```
workspaces/
└── TK-001-nombre-requerimiento/
    ├── especificacion_tecnica.md    # Entregable del [ANALISTA PROGRAMADOR]
    ├── cobol/
    │   └── PROG001.cbl              # Entregable del [PROGRAMADOR BATCH/CICS]
    ├── jcl/
    │   └── PROG001.jcl
    ├── sql/
    │   └── PROG001_db2.sql          # Entregable del [PROGRAMADOR DB2]
    ├── copybooks/
    │   └── PROG001CPY.cpy
    ├── docs/
    │   ├── plan_pruebas.md          # Entregable del [QA]
    │   ├── informe_estandares.md    # Entregable del [ESTÁNDARES]
    │   ├── informe_seguridad.md     # Entregable del [SEGURIDAD]
    │   └── runbook.md               # Entregable del [DOCUMENTALISTA]
    └── release_notes.md             # Entregable del [SCM]
```

## Cómo crear un nuevo workspace

Pide al [LÍDER TÉCNICO] que inicie el análisis y los entregables
se irán guardando en `workspaces/<ID_TICKET>/` conforme avance el flujo.
