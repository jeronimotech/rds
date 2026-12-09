---
title: Taxonomy
slug: taxonomy
---

# Category taxonomy

Machine-readable file: [`taxonomy/0.3/categories.json`](/taxonomy/0.3/categories.json)

## Codes

A category code is lowercase, dot-separated, from general to specific:

```
traffic.parking.bike_lane
└─domain └─group └─category
```

- Codes are **stable identifiers**. Names and descriptions can be improved; a published code is never reused for a different meaning.
- A report SHOULD use the most specific code that applies. A parent code (`traffic.parking`) is valid when the client cannot tell more.
- Each entry is `stable` (normative in this version) or `provisional` (may change before 1.0).
- Names are provided in English and Spanish; more languages are welcome.

## Domains in 0.3

| Domain | Status | Scope |
|---|---|---|
| `traffic` | stable | Parking, moving violations, vehicle condition |
| `infrastructure` | stable | Roads, sidewalks, bike lanes, signals, signage, lighting, drainage |
| `transit` | provisional | Public transport service quality and operational safety |
| `public_space` | provisional | Obstruction, dumping, vandalism |
| `environment` | provisional | Noise, trees, water |
| `safety` | provisional | Road hazards, minor crashes |
| `other` | stable | Anything else |

## Local codes and legal references

Cities have their own service catalogues and their own laws. RDS keeps both, without forcing them into the shared code:

```json
"category": {
  "code": "traffic.parking.bike_lane",
  "local_code": "BIKE_LANE_PARKING",
  "legal_references": [
    { "jurisdiction_id": "co", "code": "C02", "source": "Ley 769 de 2002, art. 131" }
  ]
}
```

- `local_code` is the receiver's own code (for example its Open311 `service_code`).
- `legal_references` link the report to the rule it concerns. A receiver SHOULD publish, for its jurisdiction, a table from RDS codes to legal codes so that clients can fill this in.

The legal reference above is illustrative; each jurisdiction maintains its own table.

## When the legal catalogue is coarser than the taxonomy

A jurisdiction's infraction code may cover what RDS splits into several categories. In Colombia, for example, code C.2 (parking in a prohibited place) covers both `traffic.parking.prohibited_zone` and `traffic.parking.double`, and D.5 covers both `traffic.moving.on_sidewalk` and `traffic.moving.on_bike_lane`.

- A receiver whose own classification only knows the legal code SHOULD emit the most general RDS code that is still true (for example `traffic.parking`) and keep the precise legal code in `legal_references`.
- A client that knows the specific situation (the reporter chose "parked on the bike lane") SHOULD send the specific RDS code; the receiver adds the coarser legal code. Precision is never discarded, only not invented.

## Writing legal codes

Legal codes are copied as the jurisdiction publishes them, but the same code may be written in more than one way. In Colombia, the infractions manual writes letter, dot and number without padding (`C.2`, `D.4`, `D.16`), while citation (*comparendo*) forms and case-management systems write letter and two zero-padded digits (`C02`, `D04`, `D16`). Both denote the same conduct.

- Within a `legal_references` entry, `code` SHOULD use the form of the official instrument named in `source`; `description` SHOULD carry the official wording.
- Consumers that join RDS data with local systems SHOULD normalise both forms before comparing.

## Added in 0.3

Proposed by Multando ([#2](https://github.com/jeronimotech/rds/issues/2)) for `co.bogota` and other Colombian cities. All provisional.

| Code | Name | Note |
|---|---|---|
| `traffic.moving.impaired_driving` | Driving under the influence of alcohol or other substances | A reporter can only describe signs; the receiver decides. Receivers SHOULD treat it as an alert to act on, not as evidence against a person. |
| `traffic.moving.stop_sign` | Failing to stop at a stop sign | Traffic lights stay under `red_light`. |
| `traffic.moving.illegal_lane_change` | Illegal or unsignalled lane change | Sanctioned for the manoeuvre, like `illegal_overtaking`; not `dangerous_maneuver`. |
| `traffic.moving.no_seatbelt` | Not wearing a seat belt | Counterpart of `no_helmet`. |
| `traffic.moving.no_lights` | Driving at night or in low visibility without the required lights | |
| `traffic.moving.blocking_crosswalk` | Vehicle stopped on a pedestrian crossing | Parked on it is `traffic.parking.crosswalk`; stopped in the box is `blocking_intersection`. |
| `traffic.moving.horn_misuse` | Horn misuse | Handled by traffic authorities; general noise stays under `environment.noise`. |
| `traffic.vehicle.no_mandatory_insurance` | No mandatory liability insurance (e.g. SOAT) | Usually confirmed by the receiver against a registry, not from the photo. |

## Added in 0.2

| Code | Status | Name | Proposed by |
|---|---|---|---|
| `traffic.moving.restricted_zone_or_hours` | provisional | Driving in a restricted area or at prohibited hours (licence-plate restrictions, freight windows) | Bogotá (SDM) — Colombia C.14 |
| `traffic.moving.illegal_overtaking` | provisional | Illegal overtaking (shoulder, tunnel, bridge, curve, level crossing, uncontrolled junction) | Bogotá (SDM) — Colombia D.6 |
| `transit.unsafe_refueling` | provisional | Refuelling a public transport vehicle with passengers on board | Bogotá (SDM) — Colombia E.1 |

## Extending the taxonomy

- **Private extension:** use `x-<namespace>.<code>` (e.g. `x-bogota.ciclovia_dominical`). Valid everywhere, meaningful only to those who know the namespace. Clients SHOULD also send the closest standard parent in `tags` or extensions.
- **Proposing a shared code:** open an issue with the proposed code, names in at least English and Spanish, a definition, and at least one jurisdiction that will use it. See [Governance](governance).
