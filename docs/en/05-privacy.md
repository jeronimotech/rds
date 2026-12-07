---
title: Privacy
slug: privacy
---

# Privacy

Reports about a city are reports about people: who reported, who was reported, where they were. RDS treats privacy as part of the data model, not as an afterthought.

## Privacy classes

Every field in the [data model](data-model) has a class:

| Class | Who may receive it | Examples |
|---|---|---|
| **public** | Anyone, including the open data feed | category, coarse location, status, outcome type |
| **restricted** | The client and the receiver, for the purpose of handling the report | description, evidence originals, reporter pseudonym, callback URL, citation reference |
| **sensitive** | The receiver only, when needed to act, with access logging | plates, reporter contact details, anything identifying a person |

Fields with a `privacy` property (`subjects[].privacy`, `evidence[].privacy`, `outcome.reference_privacy`, `note_privacy`) may be set to a *more* restrictive class than the default, never a less restrictive one.

## Rules

1. **Minimisation.** Clients MUST send only what the receiver needs for the category. Receivers declare required fields per category in `GET /categories`.
2. **Pseudonymous reporters.** `reporter.id` MUST NOT be an email, phone number, national id or anything reversible to one by the receiver.
3. **Consent for contact.** `reporter.contact` requires `consent_at` and MUST NOT be forwarded to third parties.
4. **No sensitive data in the public feed.** Public Reports are validated against `public-report.json`, which forbids reporter data, subjects (except `vehicle_class`), raw evidence and restricted references.
5. **Redacted media only.** Only `public_url` media, with faces and plates blurred, may be published.
6. **Location coarsening.** When a location could reveal a home or a private place, publishers MUST snap or round it and declare `precision_m`. Publishers MAY truncate `occurred_at` to the hour.
7. **Retention.** Receivers SHOULD delete sensitive fields once the report is closed and any legal process is over, and document their retention period in `GET /jurisdiction`.
8. **Reporter safety.** Receivers MUST NOT reveal the reporter's identity to the reported party.

## Legal frameworks

RDS does not replace local law. Implementations in Colombia must comply with the *Ley Estatutaria 1581 de 2012* (habeas data) and its regulations; in the EU, with the GDPR; elsewhere, with the applicable rules. The privacy classes are designed to make that compliance easier to implement and audit.
