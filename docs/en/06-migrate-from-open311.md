---
title: Migrating from Open311
slug: migrate-from-open311
---

# Migrating from Open311 GeoReport v2

If your city, CRM or app speaks Open311 GeoReport v2 today, you can move to RDS **without a big-bang cutover**. This page gives you everything: the field mapping, a service-code mapping template, converters in both directions, a validator for your current feed, and a step-by-step plan.

Open311 GeoReport v2 is documented at [wiki.open311.org/GeoReport_v2](https://wiki.open311.org/GeoReport_v2). It was a community effort we learned a lot from.

## Tools

| Tool | Where |
|---|---|
| Validate your current Open311 payloads | `POST https://api.dataschema.co/v1/validate/open311/georeport-v2` |
| Convert an Open311 service request → RDS Report | `POST https://api.dataschema.co/v1/convert/open311-to-rds` |
| Convert an RDS Report → Open311 service request | `POST https://api.dataschema.co/v1/convert/rds-to-open311` |
| Service-code mapping template | [`open311.service-code-map.csv`](/examples/0.1/open311.service-code-map.csv) |
| Example payloads | [`examples/0.1/`](/examples/0.1/report.traffic.json) |

Interactive docs: [api.dataschema.co/docs](https://api.dataschema.co/docs).

## Field mapping

### Service request (POST) → Report

| Open311 | RDS | Notes |
|---|---|---|
| `jurisdiction_id` | `jurisdiction_id` | Open311 ids are usually domains (`bogota.gov.co`); map them to `co.bogota`. |
| `service_code` | `category.local_code` + `category.code` | Use your mapping table to set the shared `code`. |
| `lat`, `long` | `location.geometry` (Point) | Note the order: GeoJSON is `[long, lat]`. |
| `address_string` | `location.address.formatted` | |
| `address_id` | `location.place_ref` | `{system: "<your address system>", id}` |
| `description` | `description` | |
| `media_url` | `evidence[0].url` | RDS requires `sha256`: compute it when you fetch the media. |
| `device_id` | `reporter.id` | Only if it is a pseudonym; otherwise hash it. |
| `account_id` | `reporter.id` | Same. |
| `first_name`, `last_name`, `email`, `phone` | `reporter.contact` | Only with consent (`consent_at`). |
| `attribute[...]` | category-specific fields or `extensions` | |
| — | `id` | Generate a UUID on the client. |
| — | `occurred_at`, `reported_at` | Open311 has `requested_datetime` only; use it for both if you have nothing better. |
| — | `source` | `{client_id: "<your app>"}` |

### Service request (GET) → Report + Status Events

| Open311 | RDS |
|---|---|
| `service_request_id` | `external_ids[] = {system: "open311:<jurisdiction>", id}` |
| `status` `open` | `received`, `accepted` or `in_progress` (use `status_notes` or your CRM state to be precise) |
| `status` `closed` | `resolved` (with an `outcome`) or `rejected` / `duplicate` (with a `reason`) |
| `status_notes` | Status Event `note` |
| `agency_responsible` | `assigned_to.name` |
| `service_notice` | Status Event `note` |
| `requested_datetime` | `reported_at` |
| `updated_datetime` | `status_updated_at` |
| `expected_datetime` | `extensions.open311.expected_datetime` |
| `token` | `external_ids[] = {system: "open311-token:<jurisdiction>", id}` |

### Service list → Categories

Each Open311 `service` (`service_code`, `service_name`, `description`, `group`, `keywords`) becomes an entry in `GET /categories` with its RDS `code`, the original `local_code`, and required fields derived from the service definition's attributes.

## Step-by-step plan

1. **Inventory.** Export your Open311 service list and run your current payloads through the validator. Fix what fails: most clients rely on fields that are optional in Open311.
2. **Map your service codes.** Fill [`open311.service-code-map.csv`](/examples/0.1/open311.service-code-map.csv). Use the most specific RDS code; use `x-<city>.<code>` for anything truly local, and propose it upstream if other cities need it.
3. **Add legal references.** For traffic categories, add your local infraction codes. This is what lets reports become enforcement.
4. **Run in parallel (bridge mode).** Keep the Open311 endpoint. Add the RDS Intake API next to it, backed by the same CRM, using the converters. New clients (Multando, Salvajes en la Vía, your own app) use RDS; old ones keep working.
5. **Emit Status Events.** Start recording every state change of your CRM as an RDS Status Event, and deliver webhooks. This alone fixes the biggest Open311 complaint: "I never know what happened to my report".
6. **Publish the public feed.** Expose `/feed/reports` with Public Reports. Validate them with the RDS validator before publishing.
7. **Deprecate Open311.** Announce a date, keep the read-only GET endpoints for a while, then turn them off.

## Checklist

- [ ] Open311 payloads validated, failures understood
- [ ] Every `service_code` mapped to an RDS code (or an `x-` extension)
- [ ] Legal references for traffic categories
- [ ] Client registration with `client_id` and webhook secret
- [ ] `POST /reports` idempotent by `id`
- [ ] Status Events recorded for every CRM state change
- [ ] Webhooks signed and retried
- [ ] Public feed passes `public-report.json` validation
- [ ] Privacy review (pseudonymous reporters, redacted media, location coarsening)
- [ ] Deprecation date for Open311 announced
