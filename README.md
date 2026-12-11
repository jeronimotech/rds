# RDS — Report Data Specification

**Version 0.3 — Released** · [rds.dataschema.co](https://rds.dataschema.co) · [Español](docs/es/01-overview.md)

RDS is an open data standard for **reports that people make about their city** — a car parked on a bike lane, a broken traffic light, a pothole — and for what happens to them afterwards. It defines the report, how it travels from the apps where people report to the authorities that act, how its status changes, and how it is published as open data without exposing anyone.

The first domain covered in depth is traffic; the model is designed for any city topic.

- **Maintained by:** Jerónimo
- **Implementing:** Salvajes en la Vía (receiver for Bogotá, Secretaría Distrital de Movilidad) · [Multando](https://multando.com) (open-source client). Conformance is self-declared until verified; see [Governance](docs/en/07-governance.md).
- **Sponsors:** Jerónimo (founding) · Multando (engineering) · sabidurAI, Rumbo Digital (implementation) · Trufi Association (communications) — [become a sponsor](https://rds.dataschema.co/en/sponsor)

## Contents

| Path | Content |
|---|---|
| [`docs/en/`](docs/en/) · [`docs/es/`](docs/es/) | The specification, in English and Spanish |
| [`schemas/0.3/`](schemas/0.3/) | JSON Schema 2020-12: `report`, `status-event`, `public-report`, `common` |
| [`openapi/0.3/rds.yaml`](openapi/0.3/rds.yaml) | OpenAPI 3.1: Intake API, webhooks, Public Feed API |
| [`taxonomy/0.3/categories.json`](taxonomy/0.3/categories.json) | Shared category taxonomy (EN/ES names) |
| [`examples/0.3/`](examples/0.3/) | Example payloads and the Open311 service-code mapping template |
| [`tools/conformance/`](tools/conformance/) | Conformance suite (Core, Intake, Webhooks, Feed) and a mock receiver |
| [`CHANGELOG.md`](CHANGELOG.md) | What changed in each version and how to migrate. `0.1/` folders stay published. |

## Specification

1. [Overview](docs/en/01-overview.md)
2. [Data model](docs/en/02-data-model.md)
3. [Taxonomy](docs/en/03-taxonomy.md)
4. [API](docs/en/04-api.md)
5. [Privacy](docs/en/05-privacy.md)
6. [Migrating from Open311](docs/en/06-migrate-from-open311.md)
7. [Governance](docs/en/07-governance.md)
8. [Interoperability with CDS](docs/en/08-cds-interoperability.md)

## Validate

```bash
curl -X POST https://api.dataschema.co/v1/validate/rds/0.3/report \
  -H 'content-type: application/json' -d @examples/0.3/report.traffic.json
```

Or use [validator.dataschema.co](https://validator.dataschema.co/en?standard=rds).

## Contributing

Open an issue describing the problem and real use cases, then a pull request that updates the docs (both languages), schemas and examples together. See [Governance](docs/en/07-governance.md).

## License

- Specification text and taxonomy: [CC BY 4.0](LICENSE-CC-BY-4.0)
- JSON Schemas, OpenAPI, examples: [Apache-2.0](LICENSE-APACHE-2.0)
