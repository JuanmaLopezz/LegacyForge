# Agencia de Agentes IA — COBOL/CL/DB2 Bancario (IBM i / AS400)

Repositorio de la agencia multi-agente especializada en desarrollo COBOL/CL/DB2 sobre
plataforma **IBM i (AS/400)** para el sector bancario. Diseñada para ser usada con
**Claude Code**.

---

## Descripción

Esta agencia implementa un equipo virtual de desarrollo IBM i compuesto por 11 agentes
especializados que colaboran para entregar soluciones de calidad bancaria. El sistema está
basado en `CLAUDE.md`, que Claude Code carga automáticamente al abrir el directorio.

## Agentes disponibles

| Agente | Responsabilidad principal |
|---|---|
| [LÍDER TÉCNICO] | Análisis de requerimientos, coordinación, validación global |
| [ANALISTA PROGRAMADOR] | Especificaciones técnicas, COPYBOOKs, contratos de interfaz |
| [PROGRAMADOR BATCH] | ILE COBOL batch, ficheros físicos/lógicos, commitment control |
| [PROGRAMADOR CL] | CL/CLLE, SBMJOB, CRTSQLCBLI/CRTBNDCBL, OVRDBF, MONMSG |
| [PROGRAMADOR DB2] | SQL embebido, stored procedures, Visual Explain, CRTSQLCBLI |
| [ARQUITECTO] | Subsistemas IBM i, integraciones (MQ, IWS), seguridad, HA/DR |
| [SEGURIDAD] | PCI-DSS, GDPR, PSD2, Basilea III, GRTOBJAUT, QAUDJRN |
| [QA] | Planes de prueba, unitaria, integración, regresión, rendimiento |
| [ESTÁNDARES] | Revisión de código ILE COBOL/CL/SQL, naming conventions |
| [SCM] | RDi/ARCAD/Git, gestión de entornos DEV/TEST/PRE/PRO, release notes |
| [DOCUMENTALISTA] | Manuales, runbooks de CL, guías de instalación |

## Estructura del repositorio

```
agency-agents-cobol/
├── CLAUDE.md                        # System prompt principal de la agencia
├── README.md                        # Este archivo
├── .gitignore
├── config/
│   └── project_config.yaml          # Configuración del proyecto IBM i
├── agents/                          # Prompts detallados por agente
├── templates/
│   ├── cobol/                       # ILE COBOL (batch, interactivo, copybook)
│   ├── cl/                          # CL programs (batch, compilación)
│   ├── sql/                         # DB2 for i stored procedures
│   └── docs/                        # Plantillas de documentación
├── standards/                       # Guías de estilo COBOL, CL, SQL
└── workspaces/                      # Entregables por requerimiento/ticket
```

## Requisitos

- [Claude Code](https://claude.ai/code) instalado
- Acceso a una sesión Claude con modelo claude-sonnet-4-6 o superior

## Inicio rápido

```bash
# 1. Clonar el repositorio
git clone https://github.com/JuanmaLopezz/agency-agents-cobol.git
cd agency-agents-cobol

# 2. Configurar el proyecto
#    Edita config/project_config.yaml con los datos de tu entidad IBM i

# 3. Abrir Claude Code en el directorio
claude

# 4. La agencia está lista. Escribe tu primer requerimiento.
```

## Cómo invocar un agente específico

```
[ANALISTA PROGRAMADOR] Necesito el diseño técnico para el módulo de transferencias SEPA
[PROGRAMADOR DB2] Optimiza esta consulta: SELECT * FROM CUENTAS WHERE SALDO > 0
[PROGRAMADOR CL] Escribe el programa CL de compilación para BCOBP001
[QA] Genera el plan de pruebas para el programa BCOBP001
[ESTÁNDARES] Revisa el código del fichero templates/cobol/batch_template.cbl
```

## Flujo de trabajo típico

```
Usuario → [LÍDER TÉCNICO] → [ANALISTA PROGRAMADOR]
                          → [PROGRAMADOR BATCH / CL / DB2]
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
