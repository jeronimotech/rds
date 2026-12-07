---
title: Interoperabilidad con CDS
slug: cds-interoperability
---

# Interoperabilidad con CDS

La [Curb Data Specification](https://cds.dataschema.co) (CDS), de la Open Mobility Foundation, describe las zonas de bordillo (curb zones), sus reglas y los eventos que ocurren en ellas. Desde **CDS 1.1** (octubre de 2025), los Curb Events pueden registrar infracciones de parqueo y su sanción:

- tipos de evento `vehicle_detected`, `vehicle_violation_start`, `vehicle_violation_end`, `citation_issued`;
- un objeto `enforcement` (`enforcement_id`, `citation_id`, `is_warning`, `action_taken`, `citation_cost`, `violations[]`);
- objetos `violation` (`violation_code`, `violation_name`, `violation_cost`);
- placa, jurisdicción de la placa y nivel de confianza en el vehículo.

CDS 1.0 no tiene nada de esto; la integración requiere CDS 1.1 o posterior.

## Dos estándares, un mismo ciclo

| | Curb Events de CDS | Reportes RDS |
|---|---|---|
| Quién lo produce | Sensores, cámaras, parquímetros, agentes de tránsito | Personas (y algunos sensores) a través de aplicaciones y canales |
| Dónde | Dentro de zonas/áreas/espacios de bordillo definidos por la ciudad | En cualquier lugar de la jurisdicción |
| Qué | Observaciones de ocupación y de cumplimiento de reglas | Una solicitud de actuación, con evidencia, que tiene un ciclo de vida |
| Resultado | Datos de sanción en el evento | Eventos de estado de vuelta al reportante |

Se encuentran en el **parqueo ilegal en el bordillo**. Un reporte ciudadano se convierte en una entrada del mismo flujo de control y sanción que alimentan los sensores, y el comparendo resultante regresa al ciudadano.

```
Citizen → Multando ──RDS Report──▶ Receiver ──CDS Curb Event (vehicle_violation_start)──▶ Curb management / enforcement
                                                                                                  │
Citizen ◀── Multando ◀──RDS Status Event (resolved, citation_issued)◀── Receiver ◀──CDS Curb Event (citation_issued)
```

## Referencia a objetos de bordillo desde RDS

Se usa `location.place_ref` con estos valores de `system`:

| `system` | Objeto CDS | `id` |
|---|---|---|
| `cds:curb_zone` | Curb Zone | `curb_zone_id` |
| `cds:curb_area` | Curb Area | `curb_area_id` |
| `cds:curb_space` | Curb Space | `curb_space_id` |
| `cds:curb_object` | Curb Object (CDS 1.1) | `curb_object_id` |

Cuando la ciudad publica una Curbs API de CDS, los clientes DEBERÍAN buscar la zona que contiene la ubicación del reporte y diligenciar `place_ref`. Otros sistemas siguen la misma convención, p. ej. `gtfs:stop` con un `stop_id` de GTFS.

## Reporte RDS → Curb Event de CDS

Aplica a los reportes `traffic.parking.*` ubicados en una zona de bordillo.

| Curb Event de CDS | Desde RDS |
|---|---|
| `event_id` | UUID nuevo (el `id` de RDS va en `external_references`) |
| `event_type` | `vehicle_violation_start` |
| `event_location` | `location.geometry` (Point) |
| `event_time` | `occurred_at` |
| `event_publication_time` | Momento de la conversión |
| `curb_zone_id` / `curb_area_ids` / `curb_space_id` | `location.place_ref` |
| `data_source_type` | `other` (reporte colaborativo) |
| `data_source_operator_name` | `source.client_name` |
| `data_source_device_id` (obligatorio, UUID) | UUIDv5 de `"rds:client:" + source.client_id` en el espacio de nombres URL — estable por cliente |
| `vehicle_license_plate`, `vehicle_license_plate_jurisdiction`, `vehicle_license_plate_confidence` | `subjects[type=vehicle].vehicle.plate`, `plate_region` (o `plate_country`), `plate_confidence × 100` (CDS usa un entero de 1 a 100) — **sensible**, solo para sistemas de control y sanción autorizados |
| `vehicle_color` | `vehicle.color` |
| `external_references` | `[{ "name": "RDS", "reference_url": "<receiver base URL>/reports/<id>", "public": false, "identifier_name": "id", "ids": [<id>] }]` |

## Curb Event de CDS → Evento de estado RDS

| CDS | Evento de estado RDS |
|---|---|
| `event_type = citation_issued` y `enforcement.is_warning = false` | `status: resolved`, `outcome.type: citation_issued` |
| `enforcement.is_warning = true` | `status: resolved`, `outcome.type: warning_issued` |
| `enforcement.citation_id` | `outcome.reference` (restringido), `outcome.reference_system: "cds:citation"` |
| `enforcement.violations[].violation_code` | Se agrega a `category.legal_references[].code` del reporte |
| `event_time` | `occurred_at` y `outcome.at` |
| `event_type = vehicle_violation_end` sin comparendo | `status: resolved`, `outcome.type: not_verifiable` (el vehículo se fue) o `no_action_needed` |
| `data_source_operator_name` | `actor.name`, `actor.type: agency` |

## Conversores

| Conversión | Endpoint |
|---|---|
| Reporte RDS → Curb Event de CDS 1.1 | `POST https://api.dataschema.co/v1/convert/rds-to-cds-event` |
| Curb Event de CDS 1.1 → Evento de estado RDS | `POST https://api.dataschema.co/v1/convert/cds-event-to-rds-status?report_id=<uuid>` |

Ambas salidas se validan contra el esquema de destino (`curb_event` de CDS 1.1, `status-event.json` de RDS) antes de devolverse.
