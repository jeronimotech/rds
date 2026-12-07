---
title: Migración desde Open311
slug: migrate-from-open311
---

# Migración desde Open311 GeoReport v2

Si una ciudad, un CRM o una aplicación usa hoy Open311 GeoReport v2, puede pasar a RDS **sin un cambio abrupto de un día para otro**. Esta página reúne todo lo necesario: la correspondencia de campos, una plantilla de correspondencia de códigos de servicio, conversores en ambos sentidos, un validador para el feed actual y un plan paso a paso.

Open311 GeoReport v2 está documentado en [wiki.open311.org/GeoReport_v2](https://wiki.open311.org/GeoReport_v2). Fue un esfuerzo comunitario del que aprendimos mucho.

## Herramientas

| Herramienta | Dónde |
|---|---|
| Validar los payloads actuales de Open311 | `POST https://api.dataschema.co/v1/validate/open311/georeport-v2` |
| Convertir una solicitud de servicio Open311 → Reporte RDS | `POST https://api.dataschema.co/v1/convert/open311-to-rds` |
| Convertir un Reporte RDS → solicitud de servicio Open311 | `POST https://api.dataschema.co/v1/convert/rds-to-open311` |
| Plantilla de correspondencia de códigos de servicio | [`open311.service-code-map.csv`](/examples/0.1/open311.service-code-map.csv) |
| Payloads de ejemplo | [`examples/0.1/`](/examples/0.1/report.traffic.json) |

Documentación interactiva: [api.dataschema.co/docs](https://api.dataschema.co/docs).

## Correspondencia de campos

### Solicitud de servicio (POST) → Reporte

| Open311 | RDS | Notas |
|---|---|---|
| `jurisdiction_id` | `jurisdiction_id` | Los identificadores de Open311 suelen ser dominios (`bogota.gov.co`); se mapean a `co.bogota`. |
| `service_code` | `category.local_code` + `category.code` | Se usa la tabla de correspondencia para asignar el `code` compartido. |
| `lat`, `long` | `location.geometry` (Point) | Atención al orden: GeoJSON usa `[long, lat]`. |
| `address_string` | `location.address.formatted` | |
| `address_id` | `location.place_ref` | `{system: "<your address system>", id}` |
| `description` | `description` | |
| `media_url` | `evidence[0].url` | RDS exige `sha256`: se calcula al obtener el medio. |
| `device_id` | `reporter.id` | Solo si es un seudónimo; si no, se le aplica un hash. |
| `account_id` | `reporter.id` | Igual. |
| `first_name`, `last_name`, `email`, `phone` | `reporter.contact` | Solo con consentimiento (`consent_at`). |
| `attribute[...]` | campos específicos de la categoría o `extensions` | |
| — | `id` | Se genera un UUID en el cliente. |
| — | `occurred_at`, `reported_at` | Open311 solo tiene `requested_datetime`; se usa para ambos si no hay nada mejor. |
| — | `source` | `{client_id: "<your app>"}` |

### Solicitud de servicio (GET) → Reporte + Eventos de estado

| Open311 | RDS |
|---|---|
| `service_request_id` | `external_ids[] = {system: "open311:<jurisdiction>", id}` |
| `status` `open` | `received`, `accepted` o `in_progress` (se usa `status_notes` o el estado del CRM para precisar) |
| `status` `closed` | `resolved` (con un `outcome`) o `rejected` / `duplicate` (con un `reason`) |
| `status_notes` | `note` del Evento de estado |
| `agency_responsible` | `assigned_to.name` |
| `service_notice` | `note` del Evento de estado |
| `requested_datetime` | `reported_at` |
| `updated_datetime` | `status_updated_at` |
| `expected_datetime` | `extensions.open311.expected_datetime` |
| `token` | `external_ids[] = {system: "open311-token:<jurisdiction>", id}` |

### Lista de servicios → Categorías

Cada `service` de Open311 (`service_code`, `service_name`, `description`, `group`, `keywords`) se convierte en una entrada de `GET /categories` con su `code` RDS, el `local_code` original y los campos obligatorios derivados de los atributos de la definición del servicio.

## Plan paso a paso

1. **Inventario.** Exportar la lista de servicios de Open311 y pasar los payloads actuales por el validador. Corregir lo que falle: la mayoría de los clientes dependen de campos que en Open311 son opcionales.
2. **Mapear los códigos de servicio.** Diligenciar [`open311.service-code-map.csv`](/examples/0.1/open311.service-code-map.csv). Usar el código RDS más específico; usar `x-<city>.<code>` para lo que sea realmente local, y proponerlo al estándar si otras ciudades lo necesitan.
3. **Agregar referencias normativas.** Para las categorías de tránsito, agregar los códigos de infracción locales. Esto es lo que permite que los reportes se conviertan en sanciones.
4. **Operar en paralelo (modo puente).** Mantener el endpoint de Open311. Agregar a su lado la API de recepción de RDS, respaldada por el mismo CRM, usando los conversores. Los clientes nuevos (Multando, Salvajes en la Vía, la app propia) usan RDS; los antiguos siguen funcionando.
5. **Emitir Eventos de estado.** Empezar a registrar cada cambio de estado del CRM como un Evento de estado RDS y entregar webhooks. Solo esto resuelve la mayor queja sobre Open311: "Nunca sé qué pasó con mi reporte".
6. **Publicar el feed público.** Exponer `/feed/reports` con Reportes públicos. Validarlos con el validador de RDS antes de publicarlos.
7. **Retirar Open311.** Anunciar una fecha, mantener por un tiempo los endpoints GET de solo lectura y luego apagarlos.

## Lista de verificación

- [ ] Payloads de Open311 validados y fallos comprendidos
- [ ] Cada `service_code` mapeado a un código RDS (o a una extensión `x-`)
- [ ] Referencias normativas para las categorías de tránsito
- [ ] Registro de clientes con `client_id` y secreto de webhook
- [ ] `POST /reports` idempotente por `id`
- [ ] Eventos de estado registrados para cada cambio de estado del CRM
- [ ] Webhooks firmados y con reintentos
- [ ] El feed público pasa la validación de `public-report.json`
- [ ] Revisión de privacidad (reportantes seudónimos, medios anonimizados, reducción de precisión de la ubicación)
- [ ] Fecha de retiro de Open311 anunciada
