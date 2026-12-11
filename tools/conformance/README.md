# RDS conformance suite

Checks an implementation against the RDS conformance levels. It is the suite Jerónimo runs before marking an adopter's conformance as **verified** on the [governance page](../../docs/en/07-governance.md); adopters can run it themselves first.

- Python 3.10+, standard library only.
- JSON Schema validation uses the public validator at `api.dataschema.co` (`--validator` to point elsewhere).
- Exit code `0` when nothing FAILs; `--json results.json` writes the results for the record.
- Default version: `0.3`. Use `--version 0.2` or `--version 0.1` for older implementations.

| Level | Command | What it checks |
|---|---|---|
| Core | `core FILE… --type report\|status-event\|public-report` | Each object validates; public reports carry no plate, email or phone. |
| Intake | `intake --base URL --token T --yes` | `/jurisdiction` and `/categories`; `POST /reports` → `201`, same body → `200`, different body → `409`, outside the jurisdiction → `422 out_of_jurisdiction`, invalid → `400/422` problem+json, unsupported version → `406`; evidence with a wrong `sha256` rejected and a correct one accepted; events valid and ordered by `sequence`; client withdrawal. |
| Webhooks (receiver) | `webhook-listen --port 8787 --secret S`, then `intake … --callback-url <public URL>` | Every delivery has the four headers, a valid signature, a fresh timestamp and a valid Status Event; notes redeliveries and out-of-order sequences. |
| Webhooks (client) | `webhook-client --url URL --secret S` | The client accepts a valid delivery and a redelivery, and rejects a wrong secret, a body changed after signing, a stale timestamp and a missing signature. |
| Feed | `feed --base URL` | Envelope, licence and version header; every public report validates and has no personal data; `category` prefix filter, `bbox`, GeoJSON and stats. |

## Intake writes data: use a sandbox

`intake` without `--yes` only reads. With `--yes` it creates two or three test reports (tagged `rds-conformance-test`, described as a test) and withdraws them at the end. Run it against a sandbox when you have one.

## Try it locally

`mock_receiver.py` is a minimal in-memory receiver that passes the suite. It is useful for seeing what the suite expects; do not use it in production.

```bash
python mock_receiver.py --port 8790 --secret s3cret &
python rds_conformance.py webhook-listen --port 8787 --secret s3cret &
python rds_conformance.py intake --base http://localhost:8790 --yes --callback-url http://localhost:8787/hook
python rds_conformance.py webhook-client --url http://localhost:8787/hook --secret s3cret
python rds_conformance.py feed --base http://localhost:8790
```

The personal-data check looks for Colombian plate patterns, emails and Colombian mobile numbers. It is a safety net, not a guarantee: extend `PLATE` and `PHONE` for other countries.

Licence: Apache-2.0.
