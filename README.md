# Agencia de Agentes IA — COBOL/DB2 Bancario (IBM z/OS)

Repositorio de la agencia multi-agente especializada en desarrollo COBOL/DB2 sobre
plataforma IBM z/OS para el sector bancario. Diseñada para ser usada con **Claude Code**.

---

## Descripción

Esta agencia implementa un equipo virtual de desarrollo mainframe compuesto por 11 agentes
especializados que colaboran para entregar soluciones de calidad bancaria. El sistema está
basado en `CLAUDE.md`, que Claude Code carga automáticamente al abrir el directorio.

## Agentes disponibles

| Agente | Responsabilidad principal |
|---|---|
| [LÍDER TÉCNICO] | Análisis de requerimientos, coordinación, validación global |
| [ANALISTA PROGRAMADOR] | Especificaciones técnicas, COPYBOOKs, contratos de interfaz |
| [PROGRAMADOR BATCH] | COBOL batch, JCL, VSAM/GDG, checkpoints, ABEND recovery |
| [PROGRAMADOR CICS] | Transacciones CICS, mapas BMS, COMMAREA |
| [PROGRAMADOR DB2] | SQL embebido, stored procedures, EXPLAIN, bind packages |
| [ARQUITECTO] | Subsistemas, integraciones (MQ, zConnect), RACF, HA/DR |
| [SEGURIDAD] | PCI-DSS, GDPR, PSD2, Basilea III, cifrado, trazabilidad |
| [QA] | Planes de prueba, unitaria, integración, regresión, rendimiento |
| [ESTÁNDARES] | Revisión de código, naming conventions, conformidad |
| [SCM] | Endevor/Git, gestión de entornos DEV/INT/PRE/PRO, release notes |
| [DOCUMENTALISTA] | Manuales, runbooks, guías de instalación |

## Estructura del repositorio

```
agency-agents-cobol/
├── CLAUDE.md                        # System prompt principal de la agencia
├── README.md                        # Este archivo
├── .gitignore
├── config/
│   └── project_config.yaml          # Configuración del proyecto
├── agents/                          # Prompts detallados por agente
├── templates/
│   ├── cobol/                       # Plantillas COBOL (batch, CICS, copybook)
│   ├── jcl/                         # Plantillas JCL
│   ├── sql/                         # Plantillas SQL/DB2
│   └── docs/                        # Plantillas de documentación
├── standards/                       # Guías de estilo COBOL, JCL, SQL
└── workspaces/                      # Entregables por requerimiento/ticket
```

## Requisitos

- [Claude Code](https://claude.ai/code) instalado
- Acceso a una sesión Claude con modelo claude-sonnet-4-6 o superior

## Inicio rápido

```bash
# 1. Clonar el repositorio
git clone https://github.com/<org>/agency-agents-cobol.git
cd agency-agents-cobol

# 2. Configurar el proyecto
#    Edita config/project_config.yaml con los datos de tu entidad

# 3. Abrir Claude Code en el directorio
claude

# 4. La agencia está lista. Escribe tu primer requerimiento.
```

## Cómo invocar un agente específico

```
[ANALISTA PROGRAMADOR] Necesito el diseño técnico para el módulo de transferencias SEPA
[PROGRAMADOR DB2] Optimiza esta consulta: SELECT * FROM CUENTAS WHERE SALDO > 0
[QA] Genera el plan de pruebas para el programa BCOBP001
[ESTÁNDARES] Revisa el código del fichero templates/cobol/batch_template.cbl
```

## Flujo de trabajo típico

```
Usuario → [LÍDER TÉCNICO] → [ANALISTA PROGRAMADOR]
                          → [PROGRAMADOR BATCH / CICS / DB2]
                          → [ESTÁNDARES] (revisión obligatoria)
                          → [QA] (plan de pruebas obligatorio)
                          → [SCM] (gestión de pase)
                          → [DOCUMENTALISTA] (documentación)
```

## Normativa soportada

- PCI-DSS v4.0
- GDPR / RGPD
- PSD2
- Basilea III

## Licencia

Uso interno — consulta con el equipo de arquitectura antes de compartir externamente.
