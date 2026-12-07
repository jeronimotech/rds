---
title: Taxonomy
slug: taxonomy
---

# Category taxonomy

Machine-readable file: [`taxonomy/0.1/categories.json`](/taxonomy/0.1/categories.json)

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

## Domains in 0.1

| Domain | Status | Scope |
|---|---|---|
| `traffic` | stable | Parking, moving violations, vehicle condition |
| `infrastructure` | stable | Roads, sidewalks, bike lanes, signals, signage, lighting, drainage |
| `transit` | provisional | Public transport service quality |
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

## Extending the taxonomy

- **Private extension:** use `x-<namespace>.<code>` (e.g. `x-bogota.ciclovia_dominical`). Valid everywhere, meaningful only to those who know the namespace. Clients SHOULD also send the closest standard parent in `tags` or extensions.
- **Proposing a shared code:** open an issue with the proposed code, names in at least English and Spanish, a definition, and at least one jurisdiction that will use it. See [Governance](governance).
