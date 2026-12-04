# Impacto y candidatura · revisión del 4 de diciembre de 2026

LegacyForge resuelve una pregunta concreta en proyectos IBM i: qué programas revisar ante un cambio en un COPYBOOK y de dónde procede la información funcional usada en el diseño. En la demo sintética, dos programas usan LEDGER y un CL depende de él transitivamente. Un cliente MCP recuperó la fuente y el manifiesto desde una instalación limpia. El corpus, las consultas y las limitaciones se encuentran en [evaluación](EVALUATION.md). Son resultados de laboratorio.

## Evidencia pública y criterios

Consulta de los tres repositorios mediante GitHub el 4 de diciembre: cada uno mostraba 0 estrellas y 0 forks. En esos repositorios, la búsqueda de PR fusionadas entre 2025-12-04 y 2026-12-04 devolvió cero resultados. La agencia es privada y declara uso interno. Los dos auxiliares son públicos y requieren revisión de sus licencias. No hay evidencia verificada de dependientes, descargas, adopción productiva ni dependencia del ecosistema en este dossier. [Agencia](https://github.com/JuanmaLopezz/agency-agents-cobol) · [DocuSense](https://github.com/JuanmaLopezz/DocuSense) · [askmydocs](https://github.com/JuanmaLopezz/askmydocs).

Anthropic mostraba formulario y términos para seis meses de Claude Ultra, con un cupo anunciado de hasta 10.000 aprobaciones. Las plazas disponibles y la aceptación individual son desconocidas. La vía de mantenimiento admite criterios alternativos: 500 repositorios dependientes, 100 paquetes dependientes, 200.000 descargas mensuales, un rol reconocido, 100 PR propias fusionadas en repositorios públicos ajenos en doce meses, 20 colaboradores externos con PR fusionadas en un repositorio en doce meses o Criticality Score ≥0,4. También se evalúa discrecionalmente dependencia demostrable del ecosistema. [Página oficial](https://claude.com/contact-sales/claude-for-oss) · [Términos §2](https://www.anthropic.com/claude-for-oss-terms).

**Resultado: elegibilidad personal sin verificar.** El MVP privado por sí solo no acredita distribución bajo licencia OSI ni una de las vías anteriores. La revisión de una persona solicitante también abarca antigüedad y estado de cuenta, contribución pública reciente, edad, residencia y restricciones de los términos. Otros proyectos del mantenedor están fuera del alcance auditado. Sin solicitud enviada.

En E4 se volvieron a consultar la página y los términos oficiales el 4 de diciembre de 2026. Seguían mostrando la oferta y el formulario. Los términos exigen una cuenta GitHub de al menos dos años y actividad open source pública en los 90 días anteriores. La validación local del plugin y del índice Python acredita preparación técnica. No se verificaron nuevas métricas públicas ni un caso para la vía excepcional. [Términos §2](https://www.anthropic.com/claude-for-oss-terms) · [Formulario oficial](https://claude.com/contact-sales/claude-for-oss).

## English draft for the maintainer

> I maintain LegacyForge, a local-first engineering toolkit for IBM i. It lets an engineer trace a change through COBOL and CL source members and retrieve supporting documentation with verifiable citations. Our synthetic demonstration identifies direct and transitive dependents of a shared copybook. We tested the installed package through the CLI and an MCP client.
>
> I would use Claude Code to review language coverage, improve source-grounded designs and maintain reproducible examples. The project is currently private and its distribution rights are under review. We have demonstrated local functionality. Public downstream usage and a qualifying contribution record would need independent evidence before submission.

El titular podrá actualizar este borrador con enlaces verificables y la vía aplicable cuando exista evidencia y autorice la candidatura.
