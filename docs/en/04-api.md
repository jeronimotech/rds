---
title: API
slug: api
---

# API

Machine-readable contract: [`openapi/0.1/rds.yaml`](/openapi/0.1/rds.yaml) (OpenAPI 3.1).

RDS defines three interfaces. A receiver implements the ones matching its [conformance levels](overview#conformance-levels).

## Common rules

- **Transport:** HTTPS only. JSON bodies, `Content-Type: application/json`.
- **Versioning:** the request header `RDS-Version: 0.1` selects the version. Receivers MUST echo the served version in the `RDS-Version` response header and MUST reject unsupported versions with `406`. Multiple versions MAY be served at once.
- **Base URL:** receivers publish a base URL per jurisdiction, e.g. `https://reports.example.gov/rds`.
- **Authentication:** Intake API calls are authenticated with OAuth 2.0 client credentials (`Authorization: Bearer <token>`); every client has a registered `client_id`. The Public Feed API MAY be anonymous.
- **Errors:** [RFC 9457](https://www.rfc-editor.org/rfc/rfc9457) problem details (`application/problem+json`) with an `errors` array of `{path, message}` for validation failures.
- **Pagination:** cursor-based. Responses include `links.next` until the last page.
- **Time filters:** `since` / `until` are RFC 3339 timestamps, inclusive / exclusive.

## 1. Intake API (client → receiver)

| Method | Path | Description |
|---|---|---|
| `GET` | `/jurisdiction` | Jurisdiction metadata: `jurisdiction_id`, name, boundary (GeoJSON), supported `rds_versions`, contact, terms. |
| `GET` | `/categories` | Categories this receiver accepts: RDS codes, `local_code`, legal references, required fields per category. |
| `POST` | `/reports` | Submit a Report. **Idempotent by `id`**: resending the same `id` with the same body returns `200` and the stored report; a different body returns `409`. New reports return `201` with `Location`. |
| `GET` | `/reports/{id}` | Current state of a report submitted by this client. |
| `GET` | `/reports?since=&status=&category=` | Reports submitted by this client, for reconciliation. |
| `POST` | `/reports/{id}/evidence` | Add Evidence after submission (`multipart/form-data` with the file and the Evidence JSON, or JSON with `url`). Receivers MUST verify `sha256`. |
| `GET` | `/reports/{id}/events` | The report's Status Events, ordered by `sequence`. |
| `POST` | `/reports/{id}/events` | Client-originated events. In 0.1 only `withdrawn` is allowed. |

Receivers MUST return `422` when a report is valid JSON but outside their competence (`out_of_jurisdiction`, unsupported category), with the reason code in the problem details.

## 2. Webhooks (receiver → client)

When a report has a `callback_url`, the receiver MUST `POST` every new Status Event to it.

```
POST {callback_url}
Content-Type: application/json
RDS-Version: 0.1
RDS-Event-Id: c1d2e3f4-a5b6-4c7d-8e9f-0a1b2c3d4e5f
RDS-Timestamp: 1765122072
RDS-Signature: v1=5257a869e7ecebeda32affa62cdca3fa51cad7e77a0e56ff536d0ce8e108d8bd

{ ...Status Event... }
```

- **Signature:** `v1=` + hex HMAC-SHA256 of `"{RDS-Timestamp}.{raw body}"` with the secret shared at client registration. Clients MUST verify it and SHOULD reject timestamps older than 5 minutes.
- **Delivery:** at-least-once. Clients MUST deduplicate by `RDS-Event-Id` and respond `2xx` quickly. Receivers retry with exponential backoff for at least 24 hours.
- **Order:** not guaranteed in transit; use `sequence`.

## 3. Public Feed API (receiver/publisher → anyone)

| Method | Path | Description |
|---|---|---|
| `GET` | `/feed/reports` | Paginated Public Reports. Filters: `since`, `until`, `updated_since`, `category` (prefix match: `traffic.parking` includes its children), `status`, `bbox=minLon,minLat,maxLon,maxLat`. |
| `GET` | `/feed/reports.geojson` | Same, as a GeoJSON FeatureCollection whose feature `properties` are Public Reports without `location`. |
| `GET` | `/feed/stats` | Aggregates: counts by category, status, outcome and period. |

Public Feed responses carry `license` (URL of the data licence) and `last_updated`. Receivers SHOULD publish under an open licence (e.g. CC BY 4.0 or ODbL).

## Response envelope

```json
{
  "rds_version": "0.1",
  "data": [ ... ],
  "links": { "next": "https://reports.example.gov/rds/feed/reports?cursor=eyJ..." },
  "last_updated": "2026-12-07T15:00:00Z",
  "license": "https://creativecommons.org/licenses/by/4.0/"
}
```

Single objects are returned under `data` as an object.
