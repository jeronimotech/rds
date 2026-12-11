---
title: Governance
slug: governance
---

# Governance

## Stewardship

RDS is stewarded by **Jerónimo** and published at [rds.dataschema.co](https://rds.dataschema.co), part of [dataschema.co](https://dataschema.co), a home for open standards for cities. The goal is for RDS to be governed by its adopters: cities, agencies and civic tech projects.

## Adopters

| Adopter | Role | Conformance | Status |
|---|---|---|---|
| Salvajes en la Vía — Secretaría Distrital de Movilidad de Bogotá | Receiver for `co.bogota`, operated by the SDM; today also its own client (citizens report and the authority reviews in the same system) | Core, Feed: self-declared, verification pending. Intake, Webhooks, CDS profile: pending | Implementing · founding adopter |
| [Multando](https://multando.com) | Open-source citizen-reporting project from which Salvajes en la Vía was built; a client of any RDS receiver | Client side of Intake: pending until Bogotá opens Intake | Implementing · founding adopter |

Conformance is **self-declared** until Jerónimo has run the [conformance suite](https://github.com/jeronimotech/rds/tree/main/tools/conformance) against the adopter's public endpoints; it then reads **verified**, with the date and the RDS version.

## Sponsors

| Sponsor | Type | Since |
|---|---|---|
| [Jerónimo](https://github.com/jeronimotech) | Founding sponsor and maintainer | 2026-12 |
| [Multando](https://multando.com) | Engineering | 2026-12 |
| [sabidurAI](https://sabidurai.co/) | Implementation | 2026-12 |
| [Rumbo Digital](https://rumbo.digital/) | Implementation | 2026-12 |
| [Trufi Association](https://www.trufi-association.org/) | Communications and outreach | 2026-12 |

Organisations that want to support RDS can apply at [rds.dataschema.co/sponsor](https://rds.dataschema.co/sponsor). Jerónimo reviews every application; sponsorship does not buy decisions in the change process.

Cities, agencies and apps that implement RDS are listed here at their request.

## Versioning

RDS follows [Semantic Versioning](https://semver.org) on `MAJOR.MINOR`; objects carry `rds_version` as `MAJOR.MINOR`.

- **0.x — pre-1.0 releases.** From 0.3, each 0.x version is a release: published, supported and fit for production. Breaking changes are still possible between minor versions before 1.0; each is announced with a migration note, and the previous version stays supported while adopters migrate. 0.1 and 0.2 were drafts.
- **1.0** will be released once at least two receivers and two clients have implemented the Core and Intake levels in production.
- After 1.0, **minor** versions only add optional fields, categories and endpoints; **major** versions may break compatibility, and the previous major is supported for at least 24 months.
- The taxonomy is versioned with the spec. Codes are never reused.

Receivers SHOULD support every version that is still within its support window; the [validator](https://api.dataschema.co/docs) supports every published version.

## Change process

1. **Issue.** Anyone opens an issue describing the problem (not just the solution), with real use cases.
2. **Proposal.** A pull request against the spec, schemas, examples and both language versions.
3. **Review.** At least two weeks of public review; adopters are notified.
4. **Decision.** Maintainers merge by rough consensus. Disagreements are recorded in the pull request.
5. **Release.** Changes are grouped into versions with release notes.

## Licence

- Specification text and taxonomy: [Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/).
- JSON Schemas, OpenAPI files, examples and tooling: [Apache License 2.0](https://www.apache.org/licenses/LICENSE-2.0).

## Related standards

RDS is designed to sit next to other open mobility standards, not to overlap them: a report can reference a [CDS](https://cds.dataschema.co) curb zone or a [GTFS](https://gtfs.dataschema.co) stop through `location.place_ref`, and RDS borrows conventions (JSON Schema, OpenAPI, GeoJSON, `RDS-Version` headers) from [MDS](https://mds.dataschema.co) and CDS.
