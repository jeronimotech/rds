# Changelog

## 0.3 — released (2026-12-11)

**First release.** 0.3 is no longer a draft: it is published, supported and fit for production (see [Versioning](docs/en/07-governance.md#versioning)). Content is unchanged since 2026-12-09.


Taxonomy only; schemas are unchanged apart from `rds_version`. Proposed by Multando in [#2](https://github.com/jeronimotech/rds/issues/2).

| Code | Replaces in Multando |
|---|---|
| `traffic.moving.impaired_driving` | `x-multando.drunk_driving` |
| `traffic.moving.stop_sign` | `x-multando.stop_sign` |
| `traffic.moving.illegal_lane_change` | `x-multando.illegal_lane_change` |
| `traffic.moving.no_seatbelt` | `x-multando.no_seatbelt` |
| `traffic.moving.no_lights` | `x-multando.no_lights_at_night` |
| `traffic.moving.blocking_crosswalk` | `x-multando.blocking_crosswalk` |
| `traffic.moving.horn_misuse` | `x-multando.horn_misuse` |
| `traffic.vehicle.no_mandatory_insurance` | `x-multando.no_mandatory_insurance` |

All provisional, each with `"since": "0.3"`. `drunk_driving` was renamed `impaired_driving` because the definition covers substances other than alcohol. Like 0.2, released without the two-week review because the change is additive; objections are welcome as issues.

**Migrating from 0.2:** set `rds_version` (and `taxonomy_version`) to `"0.3"` and replace the `x-multando.*` codes above. Category codes are not enumerated in the schemas, so 0.2 objects that already carry these codes also validate; `taxonomy_version` says which list they come from.

## 0.2 — draft (2026-12-09)

Proposed by Salvajes en la Vía / Secretaría Distrital de Movilidad de Bogotá from their implementation of Core and Feed (2026-12-07). Released by the maintainer without the usual two-week review because every change is additive and came from the only production implementation; objections are still welcome as issues and can be addressed in 0.3 (provisional codes may change before 1.0). Every change is additive or relaxes a constraint: a valid 0.1 object stays valid once `rds_version` is set to `"0.2"`.

### Taxonomy

| Code | Status | Why |
|---|---|---|
| `traffic.moving.restricted_zone_or_hours` | provisional | Licence-plate restrictions (*pico y placa*) and freight windows exist in most Latin American cities; Colombia C.14. |
| `traffic.moving.illegal_overtaking` | provisional | Sanctioned for *where* it happens, not how aggressive it was, so it should not fold into `dangerous_maneuver`; Colombia D.6. |
| `transit.unsafe_refueling` | provisional | An operational-safety conduct of public transport; Colombia E.1. The `transit` domain now covers operational safety as well as service quality. |

Each new entry carries `"since": "0.2"`.

### Status events

- `reason.code` adds `outside_program_scope`, `plate_unreadable` and `false_report`.
- `outcome.type` adds `statute_expired` and `duplicate_proceeding`.
- `duplicate_of` is no longer required when `status = duplicate` (now SHOULD). Receivers that know a report is a duplicate without having kept the original no longer have to downgrade it to `rejected` + `already_known`.

### Evidence

- New `integrity` field: `sha256` (default) or `unverified`. `sha256` stays required unless `integrity` is `unverified`, in which case it MUST be absent. This lets receivers publish legacy evidence that was never hashed at capture, honestly flagged, instead of dropping it.

### Guidance (taxonomy document)

- When a jurisdiction's legal catalogue is coarser than the taxonomy, emit the most general RDS code that is still true and keep precision in `legal_references`.
- Colombian legal codes appear in two spellings (`C.2` in the infractions manual, `C02` on citation forms); both denote the same conduct. Consumers should normalise before comparing.

### Not changed

- `public-report.json` still has no `outcome.reference`: citation numbers never reach open data.

### Migrating from 0.1

1. Set `rds_version` to `"0.2"` (and `taxonomy_version`, if you send it).
2. Replace private extensions with the new shared codes where they match. For Bogotá: `x-salvajes.restricted_zone_or_hours` → `traffic.moving.restricted_zone_or_hours`, `x-salvajes.illegal_overtaking` → `traffic.moving.illegal_overtaking`, `x-salvajes.refueling_with_passengers` → `transit.unsafe_refueling`.
3. Replace `other` with the new reason and outcome codes where they apply.
4. Consumers: accept `duplicate` events without `duplicate_of`, and do not treat `integrity: "unverified"` evidence as tamper-evident.

0.1 stays published and validated at `schemas/0.1/`; receivers SHOULD serve both while clients migrate (`RDS-Version` header).

## 0.1 — draft (2026-12-07)

First public draft: Report, Status Event and Public Report schemas, Intake API, Webhooks and Public Feed API, taxonomy, Open311 migration guide and CDS 1.1 interoperability.
