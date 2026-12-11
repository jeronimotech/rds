---
title: Overview
slug: overview
---

# Report Data Specification (RDS)

**Version 0.3 — Released.** Stewarded by **Jerónimo** at [dataschema.co](https://dataschema.co).

RDS is an open data standard for **reports that people make about their city**: a car parked on a bike lane, a broken traffic light, a pothole, a bus that did not stop. It defines how a report is described, how it moves between the apps where people report and the authorities that act, how its status changes over time, and how it can be published as open data without exposing anyone.

The first domain covered in depth is **traffic and road behaviour**. The model is domain-agnostic, and the taxonomy grows by domain (infrastructure, public space, environment, transit) through the governance process.

## Why a new standard

[Open311 GeoReport v2](https://wiki.open311.org/GeoReport_v2) proved that cities and civic apps want to exchange service requests. It is also largely unmaintained, and real deployments ran into the same limits again and again:

| Gap in GeoReport v2 | What RDS does |
|---|---|
| Every city invents its own `service_code`s, so apps cannot work across cities | A **shared, versioned taxonomy** (`traffic.parking.bike_lane`) with room for local codes and legal references |
| Status is only `open` / `closed` | An **event-sourced lifecycle** with reasons and outcomes (e.g. *citation issued*) |
| One `media_url`, no integrity | **Evidence objects** with SHA-256 hashes, capture time and place, redaction metadata |
| No privacy model; personal data and plates leak into public feeds | **Privacy classes** on every sensitive field and a separate **public feed** schema |
| Polling only | **Signed webhooks** for status changes |
| Point + address only | **GeoJSON** points, lines and polygons, accuracy, references to known assets (e.g. CDS curb zones) |
| XML-first, loosely specified | **JSON Schema 2020-12** + **OpenAPI 3.1**, machine-validatable |

RDS is **not** a replacement for city CRMs or enforcement systems. It is the contract between them and everything else.

## Roles

- **Reporter** — the person, official or sensor that observes something.
- **Client** — the app or channel that captures the report (e.g. Multando, Salvajes en la Vía, a city app, a WhatsApp bot).
- **Receiver** — the system that accepts reports for a jurisdiction and drives them to resolution (a city's 311/CRM, a transit authority, or an aggregator acting on its behalf).
- **Consumer** — anyone reading the public feed: researchers, journalists, other cities, the public.

```
Reporter → Client ──(Intake API)──▶ Receiver ──(Webhooks)──▶ Client → Reporter
                                       │
                                       └──(Public Feed API)──▶ Consumers
```

## Parts of the specification

| Part | Content | Normative artifacts |
|---|---|---|
| [Data model](data-model) | Report, Status Event, Public Report, common types | `schemas/0.3/*.json` |
| [Taxonomy](taxonomy) | Shared category codes and how to extend them | `taxonomy/0.3/categories.json` |
| [API](api) | Intake API, Webhooks, Public Feed API | `openapi/0.3/rds.yaml` |
| [Privacy](privacy) | Privacy classes, what may be published, retention | — |
| [Migrating from Open311](migrate-from-open311) | Field mapping, converters, step-by-step plan | `examples/0.3/open311.*` |
| [Interoperability with CDS](cds-interoperability) | Curb zones, violations and citations (CDS 1.1) | — |
| [Governance](governance) | Versioning, change process, adopters, licence | — |

## Conformance levels

An implementation declares which levels it supports:

1. **RDS Core** — produces or consumes Report and Status Event objects valid against the schemas, using taxonomy codes.
2. **RDS Intake** — a receiver implements the Intake API.
3. **RDS Webhooks** — a receiver delivers signed Status Events to `callback_url`.
4. **RDS Feed** — a receiver (or publisher) exposes the Public Feed API with Public Report objects.

The key words MUST, MUST NOT, SHOULD, SHOULD NOT and MAY are to be interpreted as described in [RFC 2119](https://www.rfc-editor.org/rfc/rfc2119).

## Validate your data

Every object in this specification can be validated online or through the API at [api.dataschema.co](https://api.dataschema.co/docs) — select standard `rds` and the version (`0.3`, or `0.2` / `0.1` for older objects). See the [changelog](https://github.com/jeronimotech/rds/blob/main/CHANGELOG.md).
