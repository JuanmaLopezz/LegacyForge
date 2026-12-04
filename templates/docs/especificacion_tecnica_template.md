# Especificación Técnica: [NOMBRE DEL COMPONENTE]

| Campo | Valor |
|-------|-------|
| Documento | ET-[SISTEMA]-[NÚMERO] |
| Versión | 1.0 |
| Fecha | YYYY-MM-DD |
| Autor | [ANALISTA PROGRAMADOR] |
| Estado | BORRADOR / REVISIÓN / APROBADO |
| Ticket | [ID del requerimiento] |

---

## 1. Objetivo

Descripción clara y concisa de qué debe hacer el programa, transacción o módulo.
Incluir el contexto de negocio que justifica el desarrollo.

---

## 2. Alcance

### Incluido
- [Item 1]
- [Item 2]

### Excluido
- [Item excluido 1]

---

## 3. Sistemas y componentes afectados

### Tablas DB2
| Esquema | Tabla | Operación | Descripción |
|---------|-------|-----------|-------------|
| ESQXXX | TABLA1 | SELECT / INSERT / UPDATE / DELETE | |

### Ficheros
| Nombre lógico | Biblioteca/objeto | Tipo | Longitud | Operación |
|---------|---------|--------------|-------|-----------|
| INFILE | LFTST/LFENT | SEQ | 100 | READ |

### Programas relacionados
| Programa | Tipo | Relación |
|----------|------|----------|
| PROG001 | BATCH | Llamado (CALL) |

### Interfaces externas
| Sistema | Protocolo | Dirección | Descripción |
|---------|-----------|-----------|-------------|
| | MQ / CD / API | ENTRADA / SALIDA | |

---

## 4. Flujo de proceso

```
INICIO
  │
  ├─► [1000-INICIALIZAR]
  │       Abrir ficheros
  │       Conectar DB2
  │
  ├─► [2000-LEER-ENTRADA] ◄─────────────────┐
  │       Leer registro                       │
  │                                           │
  ├─► [3000-PROCESAR]                         │
  │       Validar datos                       │
  │       Acceder DB2                         │
  │       Generar salida                      │
  │       └──────────────────────────────────┘ (hasta fin fichero)
  │
  └─► [9800-FINALIZAR]
          Cerrar ficheros
          RC final
          STOP RUN
```

---

## 5. Estructuras de datos

### COPYBOOK: [NOMBRE]CPY

```cobol
       01  [NOMBRE]-AREA.
           05  [CAMPO-1]        PIC X(n).   *> descripción
           05  [CAMPO-2]        PIC 9(n).   *> descripción
```

### Registro de entrada (si aplica)

| Campo | Posición | Longitud | Tipo | Descripción |
|-------|----------|----------|------|-------------|
| CAMPO1 | 1 | 10 | CHAR | |

### Registro de salida (si aplica)

| Campo | Posición | Longitud | Tipo | Descripción |
|-------|----------|----------|------|-------------|

---

## 6. Reglas de negocio

1. [Regla 1]: descripción detallada.
2. [Regla 2]: descripción detallada.

---

## 7. Condiciones de error

| Código RC | Código SQL | Condición | Acción | Mensaje |
|-----------|-----------|-----------|--------|---------|
| 0 | — | Proceso OK | Continuar | |
| 4 | +100 | Sin registros | Warning | RGS NO ENCONTRADOS |
| 8 | — | Error fichero | Error controlado | ERROR FS=xx |
| 12 | -xxx | Error SQL grave | Error controlado | SQL ERROR: xxx |

---

## 8. Consideraciones de rendimiento

- Volumen estimado de registros: [N]
- Ventana batch disponible: [HH:MM — HH:MM]
- Requerimientos de CPU/Elapsed: [valores SLA]
- Estrategia de commit: cada [N] registros

---

## 9. Consideraciones de seguridad

- Datos sensibles tratados: [PAN / PII / ninguno]
- Perfiles IBM i requeridos: [lista]
- Trazabilidad requerida: [sí/no — descripción]

---

## 10. Dependencias y prerrequisitos

- [Dependencia 1]
- [Dependencia 2]

---

## Historial de cambios

| Versión | Fecha | Autor | Descripción |
|---------|-------|-------|-------------|
| 1.0 | YYYY-MM-DD | [ANALISTA PROGRAMADOR] | Versión inicial |
