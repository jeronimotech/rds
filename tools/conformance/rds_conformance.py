#!/usr/bin/env python3
"""RDS conformance suite.

Checks an implementation against the RDS conformance levels (Core, Intake,
Webhooks, Feed). Standard library only; JSON Schema validation is delegated to
the public validator at api.dataschema.co (override with --validator).

    python rds_conformance.py core report.json events.json --type status-event
    python rds_conformance.py intake --base https://sandbox.example.gov/rds --token T --yes
    python rds_conformance.py feed --base https://example.gov/rds
    python rds_conformance.py webhook-client --url https://app.example/rds/webhook --secret S
    python rds_conformance.py webhook-listen --port 8787 --secret S

Exit code 0 when no check FAILs. --json writes the results as JSON.

Licence: Apache-2.0. Part of https://github.com/jeronimotech/rds
"""

from __future__ import annotations

import argparse
import hashlib
import hmac
import json
import re
import sys
import time
import uuid
from dataclasses import asdict, dataclass, field
from datetime import datetime, timedelta, timezone
from http.server import BaseHTTPRequestHandler, HTTPServer
from typing import Any
from urllib import error, parse, request

DEFAULT_VERSION = "0.3"
DEFAULT_VALIDATOR = "https://api.dataschema.co"
UA = "rds-conformance/1.0 (+https://github.com/jeronimotech/rds)"
TEST_TAG = "rds-conformance-test"

PASS, FAIL, WARN, SKIP = "PASS", "FAIL", "WARN", "SKIP"


# ----------------------------------------------------------------- results

@dataclass
class Check:
    level: str
    name: str
    result: str
    detail: str = ""


@dataclass
class Run:
    checks: list[Check] = field(default_factory=list)

    def add(self, level: str, name: str, ok: bool | None, detail: str = "", warn: bool = False) -> bool:
        result = SKIP if ok is None else PASS if ok else (WARN if warn else FAIL)
        self.checks.append(Check(level, name, result, detail))
        mark = {PASS: "\033[32mPASS\033[0m", FAIL: "\033[31mFAIL\033[0m", WARN: "\033[33mWARN\033[0m", SKIP: "SKIP"}[result]
        if not sys.stdout.isatty():
            mark = result
        print(f"  {mark}  [{level}] {name}" + (f" — {detail}" if detail else ""))
        return bool(ok)

    @property
    def failed(self) -> int:
        return sum(c.result == FAIL for c in self.checks)

    def summary(self) -> None:
        counts = {r: sum(c.result == r for c in self.checks) for r in (PASS, FAIL, WARN, SKIP)}
        print("\n" + " · ".join(f"{k} {v}" for k, v in counts.items()))


# ----------------------------------------------------------------- HTTP

@dataclass
class Resp:
    status: int
    headers: dict[str, str]
    body: bytes

    def json(self) -> Any:
        try:
            return json.loads(self.body or b"null")
        except ValueError:
            return None

    def header(self, name: str) -> str | None:
        return self.headers.get(name.lower())


def http(method: str, url: str, body: bytes | None = None, headers: dict[str, str] | None = None, timeout: float = 30) -> Resp:
    h = {"User-Agent": UA, "Accept": "application/json", **(headers or {})}
    req = request.Request(url, data=body, method=method, headers=h)
    try:
        with request.urlopen(req, timeout=timeout) as r:
            return Resp(r.status, {k.lower(): v for k, v in r.headers.items()}, r.read())
    except error.HTTPError as e:
        return Resp(e.code, {k.lower(): v for k, v in (e.headers or {}).items()}, e.read() if e.fp else b"")
    except (error.URLError, TimeoutError, ConnectionError) as e:
        return Resp(0, {}, str(e).encode())


def jbody(obj: Any) -> bytes:
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":")).encode()


class Validator:
    def __init__(self, base: str, version: str):
        self.base, self.version = base.rstrip("/"), version

    def check(self, doc_type: str, obj: Any) -> tuple[bool, str]:
        r = http("POST", f"{self.base}/v1/validate/rds/{self.version}/{doc_type}", jbody(obj), {"Content-Type": "application/json"})
        data = r.json() or {}
        if r.status != 200 or "valid" not in data:
            return False, f"validator HTTP {r.status}"
        if data["valid"]:
            return True, ""
        errs = data.get("errors") or []
        first = errs[0] if errs else {}
        return False, f"{len(errs)} error(s), e.g. {first.get('path', '')}: {first.get('message', '')}"[:300]


# ----------------------------------------------------------------- privacy heuristics

PLATE = re.compile(r"\b[A-Z]{3}[- ]?\d{2}[A-Z0-9]\b")  # Colombian car/moto plates; extend per country
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")
PHONE = re.compile(r"(?<!\d)(?:\+?57)?3\d{9}(?!\d)")


def privacy_leaks(obj: Any) -> list[str]:
    text = json.dumps(obj, ensure_ascii=False)
    found = []
    for label, rx in (("plate-like string", PLATE), ("email", EMAIL), ("phone number", PHONE)):
        m = rx.search(text)
        if m:
            found.append(f"{label} '{m.group(0)}'")
    return found


# ----------------------------------------------------------------- core

def cmd_core(a: argparse.Namespace, run: Run) -> None:
    v = Validator(a.validator, a.version)
    for path in a.files:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        items = data if isinstance(data, list) else data.get("data", [data]) if isinstance(data, dict) and isinstance(data.get("data"), list) else [data]
        for i, obj in enumerate(items):
            ok, msg = v.check(a.type, obj)
            run.add("Core", f"{path}[{i}] valid {a.type} {a.version}", ok, msg)
            if a.type == "public-report":
                leaks = privacy_leaks(obj)
                run.add("Core", f"{path}[{i}] no personal data", not leaks, ", ".join(leaks))


# ----------------------------------------------------------------- intake

def _point_in(boundary: dict | None) -> list[float] | None:
    if not boundary:
        return None
    coords = boundary.get("coordinates")
    if boundary.get("type") == "MultiPolygon":
        coords = coords[0] if coords else None
    ring = coords[0] if coords else None
    if not ring:
        return None
    xs, ys = [p[0] for p in ring], [p[1] for p in ring]
    return [round(sum(xs) / len(xs), 6), round(sum(ys) / len(ys), 6)]


def _now(delta_s: int = 0) -> str:
    return (datetime.now(timezone.utc) + timedelta(seconds=delta_s)).isoformat(timespec="seconds")


def make_report(version: str, jurisdiction: str, category: str, point: list[float], client_id: str,
                callback_url: str | None = None) -> dict:
    r = {
        "rds_version": version,
        "id": str(uuid.uuid4()),
        "jurisdiction_id": jurisdiction,
        "category": {"code": category},
        "description": "RDS conformance test. Please ignore; it will be withdrawn.",
        "occurred_at": _now(-120),
        "reported_at": _now(-60),
        "location": {"geometry": {"type": "Point", "coordinates": point}, "source": "manual"},
        "source": {"client_id": client_id, "client_name": "rds-conformance", "channel": "api"},
        "tags": [TEST_TAG],
    }
    if callback_url:
        r["callback_url"] = callback_url
    return r


def cmd_intake(a: argparse.Namespace, run: Run) -> None:
    base = a.base.rstrip("/")
    v = Validator(a.validator, a.version)
    hv = {"RDS-Version": a.version, "Content-Type": "application/json"}
    if a.token:
        hv["Authorization"] = f"Bearer {a.token}"

    # discovery
    r = http("GET", f"{base}/jurisdiction", headers=hv)
    jur = (r.json() or {}).get("data") or {}
    run.add("Intake", "GET /jurisdiction → 200", r.status == 200, f"HTTP {r.status}")
    run.add("Intake", "jurisdiction has jurisdiction_id, name, rds_versions",
            all(k in jur for k in ("jurisdiction_id", "name", "rds_versions")), json.dumps(sorted(jur))[:120])
    run.add("Intake", f"rds_versions includes {a.version}", a.version in (jur.get("rds_versions") or []), str(jur.get("rds_versions")))
    run.add("Intake", "jurisdiction declares retention policy", bool(jur.get("retention")), "", warn=True)
    run.add("Intake", "RDS-Version echoed on /jurisdiction", r.header("RDS-Version") == a.version, str(r.header("RDS-Version")))

    r = http("GET", f"{base}/categories", headers=hv)
    cats = (r.json() or {}).get("data") or []
    run.add("Intake", "GET /categories → 200 with codes", r.status == 200 and bool(cats) and all("code" in c for c in cats), f"HTTP {r.status}, {len(cats)} categories")

    if not a.yes:
        run.add("Intake", "write checks (POST /reports …)", None, "skipped: pass --yes to create (and then withdraw) test reports")
        return

    jid = a.jurisdiction or jur.get("jurisdiction_id")
    point = [float(x) for x in a.point.split(",")] if a.point else _point_in(jur.get("boundary"))
    category = a.category or next((c["code"] for c in cats if not c["code"].startswith("x-")), None)
    if not (jid and point and category):
        run.add("Intake", "test report can be built", False, "need --jurisdiction, --point LON,LAT and --category (not discoverable)")
        return

    report = make_report(a.version, jid, category, point, a.client_id, a.callback_url)
    ok, msg = v.check("report", report)
    run.add("Intake", "test report is itself valid (sanity)", ok, msg)

    r = http("POST", f"{base}/reports", jbody(report), hv)
    run.add("Intake", "POST /reports new id → 201", r.status == 201, f"HTTP {r.status} {r.body[:160]!r}" if r.status != 201 else "")
    run.add("Intake", "201 carries Location", bool(r.header("Location")), "", warn=True)
    run.add("Intake", "RDS-Version echoed on POST /reports", r.header("RDS-Version") == a.version, str(r.header("RDS-Version")))
    stored = (r.json() or {}).get("data")
    if stored is not None:
        ok, msg = v.check("report", stored)
        run.add("Intake", "response data is a valid report", ok, msg)

    r = http("POST", f"{base}/reports", jbody(report), hv)
    run.add("Intake", "same id, same body → 200 (idempotent)", r.status == 200, f"HTTP {r.status}")

    changed = {**report, "description": report["description"] + " (changed)"}
    r = http("POST", f"{base}/reports", jbody(changed), hv)
    run.add("Intake", "same id, different body → 409", r.status == 409, f"HTTP {r.status}")

    far = [float(x) for x in a.outside.split(",")]
    outside = make_report(a.version, jid, category, far, a.client_id)
    r = http("POST", f"{base}/reports", jbody(outside), hv)
    reason = (r.json() or {}).get("reason_code")
    run.add("Intake", "location outside jurisdiction → 422", r.status == 422, f"HTTP {r.status}")
    run.add("Intake", "422 names reason_code out_of_jurisdiction", reason == "out_of_jurisdiction", str(reason), warn=True)
    if r.status in (200, 201):
        _withdraw(base, hv, outside["id"], a)

    r = http("POST", f"{base}/reports", jbody({"rds_version": a.version, "id": str(uuid.uuid4())}), hv)
    problem = r.json() or {}
    run.add("Intake", "invalid report → 400/422", r.status in (400, 422), f"HTTP {r.status}")
    run.add("Intake", "error is problem+json with errors[]", "json" in (r.header("Content-Type") or "") and isinstance(problem.get("errors"), list),
            str(r.header("Content-Type")), warn=True)

    r = http("POST", f"{base}/reports", jbody({**report, "id": str(uuid.uuid4())}), {**hv, "RDS-Version": "9.9"})
    run.add("Intake", "unsupported RDS-Version → 406", r.status == 406, f"HTTP {r.status}")

    r = http("GET", f"{base}/reports/{report['id']}", headers=hv)
    run.add("Intake", "GET /reports/{id} → 200", r.status == 200, f"HTTP {r.status}")

    # evidence: a wrong sha256 must be rejected
    payload = b"rds-conformance evidence " + uuid.uuid4().bytes
    meta = {"id": str(uuid.uuid4()), "media_type": "application/octet-stream", "sha256": "0" * 64, "size_bytes": len(payload)}
    boundary = uuid.uuid4().hex
    mp = (f"--{boundary}\r\nContent-Disposition: form-data; name=\"metadata\"\r\nContent-Type: application/json\r\n\r\n").encode() + jbody(meta) + \
         (f"\r\n--{boundary}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"e.bin\"\r\nContent-Type: application/octet-stream\r\n\r\n").encode() + \
         payload + f"\r\n--{boundary}--\r\n".encode()
    mh = {k: v_ for k, v_ in hv.items() if k != "Content-Type"} | {"Content-Type": f"multipart/form-data; boundary={boundary}"}
    r = http("POST", f"{base}/reports/{report['id']}/evidence", mp, mh)
    run.add("Intake", "evidence with wrong sha256 → rejected (4xx)", 400 <= r.status < 500, f"HTTP {r.status}")
    meta_ok = {**meta, "id": str(uuid.uuid4()), "sha256": hashlib.sha256(payload).hexdigest()}
    mp_ok = mp.replace(jbody(meta), jbody(meta_ok))
    r = http("POST", f"{base}/reports/{report['id']}/evidence", mp_ok, mh)
    run.add("Intake", "evidence with correct sha256 → 201", r.status == 201, f"HTTP {r.status}")

    r = http("GET", f"{base}/reports/{report['id']}/events", headers=hv)
    events = (r.json() or {}).get("data") or []
    run.add("Intake", "GET /reports/{id}/events → 200", r.status == 200, f"HTTP {r.status}, {len(events)} events")
    for e in events[:20]:
        ok, msg = v.check("status-event", e)
        run.add("Core", f"event {e.get('status')} #{e.get('sequence')} valid", ok, msg)
    seqs = [e.get("sequence") for e in events if e.get("sequence") is not None]
    run.add("Intake", "events ordered by sequence", seqs == sorted(seqs), str(seqs))

    ok = _withdraw(base, hv, report["id"], a)
    run.add("Intake", "client withdrawal (POST /events withdrawn) → 201", ok)


def _withdraw(base: str, hv: dict, rid: str, a: argparse.Namespace) -> bool:
    ev = {"rds_version": a.version, "event_id": str(uuid.uuid4()), "report_id": rid, "status": "withdrawn",
          "reason": {"code": "reporter_request", "detail": "RDS conformance test"}, "occurred_at": _now(),
          "actor": {"type": "client", "id": a.client_id}}
    return http("POST", f"{base}/reports/{rid}/events", jbody(ev), hv).status == 201


# ----------------------------------------------------------------- feed

def cmd_feed(a: argparse.Namespace, run: Run) -> None:
    base = a.base.rstrip("/")
    v = Validator(a.validator, a.version)
    hv = {"RDS-Version": a.version}
    url, pages, seen, checked = f"{base}/feed/reports", 0, set(), 0
    while url and pages < a.max_pages:
        r = http("GET", url, headers=hv)
        page = r.json() or {}
        if pages == 0:
            run.add("Feed", "GET /feed/reports → 200", r.status == 200, f"HTTP {r.status}")
            run.add("Feed", "envelope has rds_version and data[]", "rds_version" in page and isinstance(page.get("data"), list))
            run.add("Feed", "licence declared in the response", bool(page.get("license")), str(page.get("license")))
            run.add("Feed", "RDS-Version echoed", r.header("RDS-Version") == a.version, str(r.header("RDS-Version")), warn=True)
        if r.status != 200:
            return
        for obj in page.get("data") or []:
            if checked >= a.max_items:
                break
            checked += 1
            ok, msg = v.check("public-report", obj)
            if not ok or a.verbose:
                run.add("Feed", f"public report {obj.get('id')} valid", ok, msg)
            leaks = privacy_leaks(obj)
            if leaks:
                run.add("Feed", f"public report {obj.get('id')} has no personal data", False, ", ".join(leaks))
            if obj.get("id") in seen:
                run.add("Feed", f"report {obj.get('id')} appears once across pages", False)
            seen.add(obj.get("id"))
        pages += 1
        nxt = (page.get("links") or {}).get("next")
        url = parse.urljoin(url, nxt) if nxt else None
    run.add("Feed", f"{checked} public reports checked against the schema and for personal data", checked > 0, f"{pages} page(s)")

    r = http("GET", f"{base}/feed/reports", headers=hv)
    first = ((r.json() or {}).get("data") or [{}])[0]
    code = (first.get("category") or {}).get("code", "")
    prefix = code.split(".")[0] if code else ""
    if prefix:
        r = http("GET", f"{base}/feed/reports?category={parse.quote(prefix)}", headers=hv)
        data = (r.json() or {}).get("data") or []
        run.add("Feed", f"category={prefix} filters by prefix", r.status == 200 and all((d.get("category") or {}).get("code", "").startswith(prefix) for d in data))
    r = http("GET", f"{base}/feed/reports?bbox=0,0,0.0001,0.0001", headers=hv)
    run.add("Feed", "bbox filter accepted", r.status == 200, f"HTTP {r.status}")

    r = http("GET", f"{base}/feed/reports.geojson", headers=hv)
    gj = r.json() or {}
    run.add("Feed", "GET /feed/reports.geojson → FeatureCollection", r.status == 200 and gj.get("type") == "FeatureCollection", f"HTTP {r.status}")
    leaks = privacy_leaks(gj.get("features", [])[: a.max_items])
    run.add("Feed", "GeoJSON has no personal data", not leaks, ", ".join(leaks))

    r = http("GET", f"{base}/feed/stats", headers=hv)
    run.add("Feed", "GET /feed/stats → 200", r.status == 200, f"HTTP {r.status}")


# ----------------------------------------------------------------- webhooks

def sign(secret: str, ts: int, raw: bytes) -> str:
    return "v1=" + hmac.new(secret.encode(), f"{ts}.".encode() + raw, hashlib.sha256).hexdigest()


def sample_event(version: str) -> dict:
    return {"rds_version": version, "event_id": str(uuid.uuid4()), "report_id": str(uuid.uuid4()), "sequence": 2,
            "status": "received", "previous_status": "submitted", "occurred_at": _now(),
            "actor": {"type": "receiver", "id": "rds-conformance"}}


def cmd_webhook_client(a: argparse.Namespace, run: Run) -> None:
    """Act as a receiver and send signed deliveries to a client's webhook endpoint."""
    ev = sample_event(a.version)
    raw = jbody(ev)

    def deliver(raw_body: bytes, ts: int, sig: str | None, event_id: str) -> Resp:
        h = {"Content-Type": "application/json", "RDS-Version": a.version, "RDS-Event-Id": event_id, "RDS-Timestamp": str(ts)}
        if sig is not None:
            h["RDS-Signature"] = sig
        return http("POST", a.url, raw_body, h)

    now = int(time.time())
    r = deliver(raw, now, sign(a.secret, now, raw), ev["event_id"])
    run.add("Webhooks", "valid signature → 2xx", 200 <= r.status < 300, f"HTTP {r.status}")
    r = deliver(raw, now, sign(a.secret, now, raw), ev["event_id"])
    run.add("Webhooks", "same RDS-Event-Id redelivered → 2xx (dedupe, no error)", 200 <= r.status < 300, f"HTTP {r.status}")

    ev2 = sample_event(a.version)
    raw2 = jbody(ev2)
    r = deliver(raw2, now, sign("wrong-secret", now, raw2), ev2["event_id"])
    run.add("Webhooks", "wrong secret → rejected (4xx)", 400 <= r.status < 500, f"HTTP {r.status}")
    tampered = raw2.replace(b'"received"', b'"accepted"')
    r = deliver(tampered, now, sign(a.secret, now, raw2), ev2["event_id"])
    run.add("Webhooks", "body changed after signing → rejected (4xx)", 400 <= r.status < 500, f"HTTP {r.status}")
    old = now - 3600
    r = deliver(raw2, old, sign(a.secret, old, raw2), ev2["event_id"])
    run.add("Webhooks", "timestamp older than 5 minutes → rejected (4xx)", 400 <= r.status < 500, f"HTTP {r.status}")
    r = deliver(raw2, now, None, ev2["event_id"])
    run.add("Webhooks", "missing signature → rejected (4xx)", 400 <= r.status < 500, f"HTTP {r.status}")


def cmd_webhook_listen(a: argparse.Namespace, run: Run) -> None:
    """Act as a client: receive deliveries from a receiver and check each one. Ctrl-C to stop."""
    v = Validator(a.validator, a.version)
    seen: dict[str, int] = {}
    last_seq: dict[str, int] = {}

    class H(BaseHTTPRequestHandler):
        def log_message(self, *args: Any) -> None:
            pass

        def do_POST(self) -> None:  # noqa: N802
            raw = self.rfile.read(int(self.headers.get("Content-Length") or 0))
            ts, sig, eid = self.headers.get("RDS-Timestamp"), self.headers.get("RDS-Signature"), self.headers.get("RDS-Event-Id")
            print(f"\ndelivery {eid}")
            has = all((ts, sig, eid, self.headers.get("RDS-Version")))
            run.add("Webhooks", "RDS-Version, RDS-Event-Id, RDS-Timestamp, RDS-Signature present", has)
            good = bool(ts and sig) and hmac.compare_digest(sign(a.secret, int(ts), raw), sig)
            run.add("Webhooks", "signature verifies", good)
            fresh = bool(ts) and abs(time.time() - int(ts)) <= 300
            run.add("Webhooks", "timestamp within 5 minutes", fresh, str(ts))
            try:
                ev = json.loads(raw or b"{}")
            except ValueError:
                ev = {}
            ok, msg = v.check("status-event", ev)
            run.add("Webhooks", "body is a valid status event", ok, msg)
            run.add("Webhooks", "RDS-Event-Id matches event_id", eid == ev.get("event_id"), "")
            if eid in seen:
                print(f"  note: redelivery #{seen[eid] + 1} of {eid} (allowed: at-least-once)")
            seen[eid] = seen.get(eid, 0) + 1
            rid, seq = ev.get("report_id"), ev.get("sequence")
            if rid and isinstance(seq, int):
                if rid in last_seq and seq <= last_seq[rid]:
                    print(f"  note: out-of-order sequence {seq} after {last_seq[rid]} (clients must order by sequence)")
                last_seq[rid] = max(seq, last_seq.get(rid, 0))
            self.send_response(204 if (good and fresh and has) else 401)
            self.end_headers()

    print(f"Listening on :{a.port}. Expose it (e.g. with a tunnel) and use that URL as callback_url. Ctrl-C to stop.")
    try:
        HTTPServer(("", a.port), H).serve_forever()
    except KeyboardInterrupt:
        pass


# ----------------------------------------------------------------- CLI

def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="RDS conformance suite", formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--version", default=DEFAULT_VERSION, help=f"RDS version (default {DEFAULT_VERSION})")
    common.add_argument("--validator", default=DEFAULT_VALIDATOR, help="validator base URL")
    common.add_argument("--json", metavar="FILE", help="also write results as JSON")
    sub = p.add_subparsers(dest="cmd", required=True)

    c = sub.add_parser("core", parents=[common], help="validate Report / Status Event / Public Report files")
    c.add_argument("files", nargs="+")
    c.add_argument("--type", default="report", choices=["report", "status-event", "public-report"])

    i = sub.add_parser("intake", parents=[common], help="test a receiver's Intake API (use a sandbox)")
    i.add_argument("--base", required=True, help="receiver base URL, e.g. https://sandbox.example.gov/rds")
    i.add_argument("--token", help="Bearer token of a registered client")
    i.add_argument("--client-id", default="rds-conformance")
    i.add_argument("--jurisdiction", help="jurisdiction_id (default: from /jurisdiction)")
    i.add_argument("--point", help="LON,LAT inside the jurisdiction (default: centre of its boundary)")
    i.add_argument("--outside", default="0,0", help="LON,LAT outside the jurisdiction (default 0,0)")
    i.add_argument("--category", help="category code to use (default: first in /categories)")
    i.add_argument("--callback-url", help="send this callback_url to test webhooks with webhook-listen")
    i.add_argument("--yes", action="store_true", help="allow creating (and then withdrawing) test reports")

    f = sub.add_parser("feed", parents=[common], help="test a public feed")
    f.add_argument("--base", required=True)
    f.add_argument("--max-pages", type=int, default=3)
    f.add_argument("--max-items", type=int, default=50)
    f.add_argument("--verbose", action="store_true", help="print a line for every valid item too")

    w = sub.add_parser("webhook-client", parents=[common], help="send signed deliveries to a client's webhook endpoint")
    w.add_argument("--url", required=True)
    w.add_argument("--secret", required=True)

    l = sub.add_parser("webhook-listen", parents=[common], help="receive deliveries from a receiver and check them")
    l.add_argument("--port", type=int, default=8787)
    l.add_argument("--secret", required=True)

    a = p.parse_args(argv)
    run = Run()
    print(f"RDS {a.version} conformance · {a.cmd}\n")
    {"core": cmd_core, "intake": cmd_intake, "feed": cmd_feed,
     "webhook-client": cmd_webhook_client, "webhook-listen": cmd_webhook_listen}[a.cmd](a, run)
    run.summary()
    if a.json:
        with open(a.json, "w", encoding="utf-8") as fh:
            json.dump({"rds_version": a.version, "command": a.cmd, "run_at": _now(), "checks": [asdict(c) for c in run.checks]}, fh, indent=2, ensure_ascii=False)
    return 1 if run.failed else 0


if __name__ == "__main__":
    sys.exit(main())
