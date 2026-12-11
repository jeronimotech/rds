---
title: Gobernanza
slug: governance
---

# Gobernanza

## Custodia

RDS es mantenida por **Jerónimo** y se publica en [rds.dataschema.co](https://rds.dataschema.co), parte de [dataschema.co](https://dataschema.co), un espacio para estándares abiertos para ciudades. El objetivo es que RDS sea gobernada por quienes la adoptan: ciudades, entidades y proyectos de tecnología cívica.

## Adoptantes

| Adoptante | Rol | Conformidad | Estado |
|---|---|---|---|
| Salvajes en la Vía — Secretaría Distrital de Movilidad de Bogotá | Receptor de `co.bogota`, operado por la SDM; hoy también su propio cliente (el ciudadano reporta y la autoridad revisa en el mismo sistema) | Core, Feed: autodeclarados, verificación pendiente. Intake, Webhooks, perfil CDS: pendientes | En implementación · adoptante fundador |
| [Multando](https://multando.com) | Proyecto de código abierto de reporte ciudadano del que salió Salvajes en la Vía; cliente de cualquier receptor RDS | Lado cliente de Intake: pendiente hasta que Bogotá abra Intake | En implementación · adoptante fundador |

La conformidad es **autodeclarada** hasta que Jerónimo corre la [batería de conformidad](https://github.com/jeronimotech/rds/tree/main/tools/conformance) contra los endpoints públicos del adoptante; desde entonces figura como **verificada**, con la fecha y la versión de RDS.

## Patrocinadores

| Patrocinador | Tipo | Desde |
|---|---|---|
| [Jerónimo](https://github.com/jeronimotech) | Patrocinador fundador y mantenedor | 2026-12 |
| [Multando](https://multando.com) | Ingeniería | 2026-12 |
| [sabidurAI](https://sabidurai.co/) | Implementación | 2026-12 |
| [Rumbo Digital](https://rumbo.digital/) | Implementación | 2026-12 |
| [Trufi Association](https://www.trufi-association.org/) | Comunicación y difusión | 2026-12 |

Las organizaciones que quieran apoyar RDS pueden postularse en [rds.dataschema.co/sponsor](https://rds.dataschema.co/sponsor). Jerónimo revisa cada postulación; el patrocinio no compra decisiones en el proceso de cambios.

Las ciudades, entidades y aplicaciones que implementen RDS se incluyen aquí si lo solicitan.

## Versionamiento

RDS sigue [Versionamiento Semántico](https://semver.org) en `MAJOR.MINOR`; los objetos llevan `rds_version` como `MAJOR.MINOR`.

- **0.x — versiones previas a la 1.0.** Desde la 0.3, cada versión 0.x es una versión publicada: soportada y apta para producción. Antes de la 1.0 todavía puede haber cambios incompatibles entre versiones menores; cada uno se anuncia con una nota de migración, y la versión anterior sigue soportada mientras los adoptantes migran. La 0.1 y la 0.2 fueron borradores.
- **1.0** se publicará cuando al menos dos receptores y dos clientes hayan implementado los niveles Core e Intake en producción.
- Después de 1.0, las versiones **menores** solo agregan campos, categorías y endpoints opcionales; las versiones **mayores** pueden romper la compatibilidad, y la versión mayor anterior se soporta durante al menos 24 meses.
- La taxonomía se versiona junto con la especificación. Los códigos nunca se reutilizan.

Los receptores DEBERÍAN soportar todas las versiones que sigan dentro de su periodo de soporte; el [validador](https://api.dataschema.co/docs) soporta todas las versiones publicadas.

## Proceso de cambios

1. **Issue.** Cualquier persona abre un issue que describa el problema (no solo la solución), con casos de uso reales.
2. **Propuesta.** Un pull request sobre la especificación, los esquemas, los ejemplos y ambas versiones de idioma.
3. **Revisión.** Al menos dos semanas de revisión pública; se notifica a los adoptantes.
4. **Decisión.** Los mantenedores integran los cambios por consenso aproximado. Los desacuerdos quedan registrados en el pull request.
5. **Publicación.** Los cambios se agrupan en versiones con notas de versión.

## Licencia

- Texto de la especificación y taxonomía: [Creative Commons Atribución 4.0 Internacional (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/).
- JSON Schemas, archivos OpenAPI, ejemplos y herramientas: [Apache License 2.0](https://www.apache.org/licenses/LICENSE-2.0).

## Estándares relacionados

RDS está diseñada para convivir con otros estándares abiertos de movilidad, no para superponerse con ellos: un reporte puede referenciar una zona de bordillo de [CDS](https://cds.dataschema.co) o una parada de [GTFS](https://gtfs.dataschema.co) mediante `location.place_ref`, y RDS toma convenciones (JSON Schema, OpenAPI, GeoJSON, encabezados `RDS-Version`) de [MDS](https://mds.dataschema.co) y CDS.
