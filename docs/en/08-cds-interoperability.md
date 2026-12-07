---
title: Interoperability with CDS
slug: cds-interoperability
---

# Interoperability with CDS

The [Curb Data Specification](https://cds.dataschema.co) (CDS), by the Open Mobility Foundation, describes curb zones, their rules, and the events that happen at them. Since **CDS 1.1** (October 2025), Curb Events can record parking violations and enforcement:

- event types `vehicle_detected`, `vehicle_violation_start`, `vehicle_violation_end`, `citation_issued`;
- an `enforcement` object (`enforcement_id`, `citation_id`, `is_warning`, `action_taken`, `citation_cost`, `violations[]`);
- `violation` objects (`violation_code`, `violation_name`, `violation_cost`);
- plate, plate jurisdiction and confidence on the vehicle.

CDS 1.0 has none of these; integration requires CDS 1.1 or later.

## Two standards, one loop

| | CDS Curb Events | RDS Reports |
|---|---|---|
| Who produces it | Sensors, cameras, meters, enforcement officers | People (and some sensors) through apps and channels |
| Where | Inside curb zones/areas/spaces defined by the city | Anywhere in the jurisdiction |
| What | Observations of occupancy and rule compliance | A request to act, with evidence, that has a lifecycle |
| Outcome | Enforcement data in the event | Status Events back to the reporter |

They meet on **illegal parking at the curb**. A citizen report becomes an input to the same enforcement pipeline that sensors feed, and the resulting citation flows back to the citizen.

```
Citizen → Multando ──RDS Report──▶ Receiver ──CDS Curb Event (vehicle_violation_start)──▶ Curb management / enforcement
                                                                                                  │
Citizen ◀── Multando ◀──RDS Status Event (resolved, citation_issued)◀── Receiver ◀──CDS Curb Event (citation_issued)
```

## Referencing curb objects from RDS

Use `location.place_ref` with these `system` values:

| `system` | CDS object | `id` |
|---|---|---|
| `cds:curb_zone` | Curb Zone | `curb_zone_id` |
| `cds:curb_area` | Curb Area | `curb_area_id` |
| `cds:curb_space` | Curb Space | `curb_space_id` |
| `cds:curb_object` | Curb Object (CDS 1.1) | `curb_object_id` |

When the city publishes a CDS Curbs API, clients SHOULD look up the zone containing the report location and fill `place_ref`. Other systems follow the same convention, e.g. `gtfs:stop` with a GTFS `stop_id`.

## RDS Report → CDS Curb Event

Applies to `traffic.parking.*` reports located in a curb zone.

| CDS Curb Event | From RDS |
|---|---|
| `event_id` | New UUID (the RDS `id` goes in `external_references`) |
| `event_type` | `vehicle_violation_start` |
| `event_location` | `location.geometry` (Point) |
| `event_time` | `occurred_at` |
| `event_publication_time` | Time of conversion |
| `curb_zone_id` / `curb_area_ids` / `curb_space_id` | `location.place_ref` |
| `data_source_type` | `other` (crowdsourced report) |
| `data_source_operator_name` | `source.client_name` |
| `data_source_device_id` (required, UUID) | UUIDv5 of `"rds:client:" + source.client_id` in the URL namespace — stable per client |
| `vehicle_license_plate`, `vehicle_license_plate_jurisdiction`, `vehicle_license_plate_confidence` | `subjects[type=vehicle].vehicle.plate`, `plate_region` (or `plate_country`), `plate_confidence × 100` (CDS uses an integer 1–100) — **sensitive**, only to authorised enforcement systems |
| `vehicle_color` | `vehicle.color` |
| `external_references` | `[{ "name": "RDS", "reference_url": "<receiver base URL>/reports/<id>", "public": false, "identifier_name": "id", "ids": [<id>] }]` |

## CDS Curb Event → RDS Status Event

| CDS | RDS Status Event |
|---|---|
| `event_type = citation_issued` and `enforcement.is_warning = false` | `status: resolved`, `outcome.type: citation_issued` |
| `enforcement.is_warning = true` | `status: resolved`, `outcome.type: warning_issued` |
| `enforcement.citation_id` | `outcome.reference` (restricted), `outcome.reference_system: "cds:citation"` |
| `enforcement.violations[].violation_code` | Added to the report's `category.legal_references[].code` |
| `event_time` | `occurred_at` and `outcome.at` |
| `event_type = vehicle_violation_end` with no citation | `status: resolved`, `outcome.type: not_verifiable` (vehicle left) or `no_action_needed` |
| `data_source_operator_name` | `actor.name`, `actor.type: agency` |

## Converters

| Conversion | Endpoint |
|---|---|
| RDS Report → CDS 1.1 Curb Event | `POST https://api.dataschema.co/v1/convert/rds-to-cds-event` |
| CDS 1.1 Curb Event → RDS Status Event | `POST https://api.dataschema.co/v1/convert/cds-event-to-rds-status?report_id=<uuid>` |

Both outputs are validated against the target schema (CDS 1.1 `curb_event`, RDS `status-event.json`) before they are returned.
