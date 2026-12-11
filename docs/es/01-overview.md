---
title: Visión general
slug: overview
---

# Especificación de Datos de Reportes (RDS)

**Versión 0.3 — Publicada.** Mantenida por **Jerónimo** en [dataschema.co](https://dataschema.co).

RDS es un estándar de datos abierto para los **reportes que las personas hacen sobre su ciudad**: un carro parqueado sobre una ciclorruta, un semáforo dañado, un hueco, un bus que no paró. Define cómo se describe un reporte, cómo circula entre las aplicaciones donde las personas reportan y las autoridades que actúan, cómo cambia su estado con el tiempo y cómo puede publicarse como dato abierto sin exponer a nadie.

El primer dominio cubierto a fondo es el de **tránsito y comportamiento vial**. El modelo es independiente del dominio, y la taxonomía crece por dominios (infraestructura, espacio público, medio ambiente, transporte público) mediante el proceso de gobernanza.

## Por qué un nuevo estándar

[Open311 GeoReport v2](https://wiki.open311.org/GeoReport_v2) demostró que las ciudades y las aplicaciones cívicas quieren intercambiar solicitudes de servicio. También está, en buena medida, sin mantenimiento, y las implementaciones reales se toparon una y otra vez con los mismos límites:

| Vacío en GeoReport v2 | Qué hace RDS |
|---|---|
| Cada ciudad inventa sus propios `service_code`, así que las aplicaciones no funcionan entre ciudades | Una **taxonomía compartida y versionada** (`traffic.parking.bike_lane`) con espacio para códigos locales y referencias normativas |
| El estado solo es `open` / `closed` | Un **ciclo de vida basado en eventos** con motivos y resultados (p. ej. *comparendo impuesto*) |
| Un solo `media_url`, sin integridad | **Objetos de evidencia** con hashes SHA-256, momento y lugar de captura, y metadatos de anonimización |
| Sin modelo de privacidad; los datos personales y las placas se filtran a los feeds públicos | **Clases de privacidad** en cada campo sensible y un esquema separado para el **feed público** |
| Solo consulta periódica (polling) | **Webhooks firmados** para los cambios de estado |
| Solo punto + dirección | Puntos, líneas y polígonos **GeoJSON**, precisión y referencias a activos conocidos (p. ej. zonas de bordillo (curb zones) de CDS) |
| Pensado primero para XML, especificado de forma laxa | **JSON Schema 2020-12** + **OpenAPI 3.1**, validable por máquina |

RDS **no** reemplaza los CRM municipales ni los sistemas de control y sanción. Es el contrato entre ellos y todo lo demás.

## Roles

- **Reportante** — la persona, funcionario o sensor que observa algo.
- **Cliente** — la aplicación o canal que captura el reporte (p. ej. Multando, Salvajes en la Vía, una app municipal, un bot de WhatsApp).
- **Receptor** — el sistema que acepta reportes para una jurisdicción y los lleva hasta su resolución (el 311/CRM de una ciudad, una autoridad de transporte o un agregador que actúa en su nombre).
- **Consumidor** — cualquiera que lea el feed público: investigadores, periodistas, otras ciudades, la ciudadanía.

```
Reporter → Client ──(Intake API)──▶ Receiver ──(Webhooks)──▶ Client → Reporter
                                       │
                                       └──(Public Feed API)──▶ Consumers
```

## Partes de la especificación

| Parte | Contenido | Artefactos normativos |
|---|---|---|
| [Modelo de datos](data-model) | Reporte, Evento de estado, Reporte público, tipos comunes | `schemas/0.3/*.json` |
| [Taxonomía](taxonomy) | Códigos de categoría compartidos y cómo extenderlos | `taxonomy/0.3/categories.json` |
| [API](api) | API de recepción, Webhooks, API de feed público | `openapi/0.3/rds.yaml` |
| [Privacidad](privacy) | Clases de privacidad, qué se puede publicar, retención | — |
| [Migración desde Open311](migrate-from-open311) | Correspondencia de campos, conversores, plan paso a paso | `examples/0.3/open311.*` |
| [Interoperabilidad con CDS](cds-interoperability) | Zonas de bordillo, infracciones y comparendos (CDS 1.1) | — |
| [Gobernanza](governance) | Versionamiento, proceso de cambios, adoptantes, licencia | — |

## Niveles de conformidad

Cada implementación declara qué niveles soporta:

1. **RDS Core** — produce o consume objetos Reporte y Evento de estado válidos frente a los esquemas, usando códigos de la taxonomía.
2. **RDS Intake** — un receptor implementa la API de recepción.
3. **RDS Webhooks** — un receptor entrega Eventos de estado firmados a `callback_url`.
4. **RDS Feed** — un receptor (o publicador) expone la API de feed público con objetos Reporte público.

Las palabras clave DEBE (MUST), NO DEBE (MUST NOT), DEBERÍA (SHOULD), NO DEBERÍA (SHOULD NOT) y PUEDE (MAY) se interpretan según lo descrito en [RFC 2119](https://www.rfc-editor.org/rfc/rfc2119).

## Validar los datos

Todo objeto de esta especificación puede validarse en línea o mediante la API en [api.dataschema.co](https://api.dataschema.co/docs): se selecciona el estándar `rds` y la versión (`0.3`, o `0.2` / `0.1` para objetos anteriores). Ver [cambios](https://github.com/jeronimotech/rds/blob/main/CHANGELOG.md).
