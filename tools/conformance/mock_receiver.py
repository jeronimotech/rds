#!/usr/bin/env python3
"""Minimal in-memory RDS receiver, for testing the conformance suite itself.

Not for production: no auth, no persistence, no schema validation beyond the
required fields. Shows the behaviour the suite expects.

    python mock_receiver.py --port 8790 [--secret S]
    python rds_conformance.py intake --base http://localhost:8790 --yes
"""

from __future__ import annotations

import argparse
import hashlib
import hmac
import json
import re
import time
import uuid
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib import request

VERSIONS = ("0.1", "0.2", "0.3")
BOX = (-74.25, 4.45, -73.98, 4.84)  # rough Bogotá bounding box (lon/lat)
REQUIRED = ("rds_version", "id", "jurisdiction_id", "category", "occurred_at", "reported_at", "location", "source")

reports: dict[str, dict] = {}
events: dict[str, list[dict]] = {}
SECRET = ""


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def deliver(report: dict, ev: dict) -> None:
    url = report.get("callback_url")
    if not url or not SECRET:
        return
    raw = json.dumps(ev).encode()
    ts = int(time.time())
    sig = "v1=" + hmac.new(SECRET.encode(), f"{ts}.".encode() + raw, hashlib.sha256).hexdigest()
    req = request.Request(url, raw, method="POST", headers={"Content-Type": "application/json", "RDS-Version": ev["rds_version"],
                                                            "RDS-Event-Id": ev["event_id"], "RDS-Timestamp": str(ts), "RDS-Signature": sig})
    try:
        request.urlopen(req, timeout=5).read()
    except Exception:  # noqa: BLE001 — a real receiver retries with backoff
        pass


def add_event(rid: str, status: str, version: str, **extra) -> dict:
    lst = events.setdefault(rid, [])
    ev = {"rds_version": version, "event_id": str(uuid.uuid4()), "report_id": rid, "sequence": len(lst) + 1,
          "status": status, "occurred_at": now(), "actor": {"type": "receiver", "id": "mock"}, **extra}
    if lst:
        ev["previous_status"] = lst[-1]["status"]
    lst.append(ev)
    deliver(reports[rid], ev)
    return ev


class H(BaseHTTPRequestHandler):
    def log_message(self, *args) -> None:
        pass

    def send(self, status: int, body=None, ctype="application/json", headers=None) -> None:
        raw = b"" if body is None else json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("RDS-Version", self.version)
        for k, v in (headers or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(raw)

    def problem(self, status: int, title: str, reason: str | None = None, errors=None) -> None:
        body = {"title": title, "status": status, "errors": errors or []}
        if reason:
            body["reason_code"] = reason
        self.send(status, body, "application/problem+json")

    def negotiate(self) -> bool:
        self.version = self.headers.get("RDS-Version") or VERSIONS[-1]
        if self.version not in VERSIONS:
            self.version = VERSIONS[-1]
            self.problem(406, "Unsupported RDS-Version")
            return False
        return True

    def body(self) -> bytes:
        return self.rfile.read(int(self.headers.get("Content-Length") or 0))

    def do_GET(self) -> None:  # noqa: N802
        if not self.negotiate():
            return
        path = self.path.split("?")[0].rstrip("/")
        if path == "/jurisdiction":
            x0, y0, x1, y1 = BOX
            ring = [[x0, y0], [x1, y0], [x1, y1], [x0, y1], [x0, y0]]
            return self.send(200, {"rds_version": self.version, "data": {
                "jurisdiction_id": "co.bogota", "name": "Mock Bogotá", "rds_versions": list(VERSIONS),
                "boundary": {"type": "Polygon", "coordinates": [ring]}, "retention": "Test data, deleted on restart"}})
        if path == "/categories":
            return self.send(200, {"rds_version": self.version, "data": [{"code": "traffic.parking.bike_lane"}, {"code": "traffic.moving.red_light"}]})
        m = re.fullmatch(r"/reports/([0-9a-f-]{36})(/events)?", path)
        if m and m.group(1) in reports:
            rid = m.group(1)
            if m.group(2):
                return self.send(200, {"rds_version": self.version, "data": events.get(rid, [])})
            return self.send(200, {"rds_version": self.version, "data": reports[rid]})
        if path == "/feed/reports":
            data = [{"rds_version": r["rds_version"], "id": r["id"], "jurisdiction_id": r["jurisdiction_id"],
                     "category": {"code": r["category"]["code"]}, "occurred_at": r["occurred_at"],
                     "location": {"geometry": r["location"]["geometry"], "precision_m": 50},
                     "status": events[r["id"]][-1]["status"]} for r in reports.values()]
            if "category=" in self.path:
                pref = self.path.split("category=")[1].split("&")[0]
                data = [d for d in data if d["category"]["code"].startswith(pref)]
            return self.send(200, {"rds_version": self.version, "license": "https://creativecommons.org/licenses/by/4.0/", "data": data})
        if path == "/feed/reports.geojson":
            return self.send(200, {"type": "FeatureCollection", "features": []}, "application/geo+json")
        if path == "/feed/stats":
            return self.send(200, {"rds_version": self.version, "data": {"total": len(reports)}})
        self.problem(404, "Not found")

    def do_POST(self) -> None:  # noqa: N802
        if not self.negotiate():
            return
        path = self.path.split("?")[0].rstrip("/")
        raw = self.body()
        if path == "/reports":
            try:
                rep = json.loads(raw)
            except ValueError:
                return self.problem(400, "Invalid JSON")
            missing = [k for k in REQUIRED if k not in rep]
            if missing:
                return self.problem(422, "Invalid report", errors=[{"path": f"/{k}", "message": "required"} for k in missing])
            if rep["id"] in reports:
                if reports[rep["id"]] == rep:
                    return self.send(200, {"rds_version": self.version, "data": rep})
                return self.problem(409, "Report id already used with a different body")
            lon, lat = rep["location"]["geometry"]["coordinates"][:2]
            if not (BOX[0] <= lon <= BOX[2] and BOX[1] <= lat <= BOX[3]):
                return self.problem(422, "Outside jurisdiction", "out_of_jurisdiction")
            reports[rep["id"]] = rep
            add_event(rep["id"], "received", self.version)
            return self.send(201, {"rds_version": self.version, "data": rep}, headers={"Location": f"/reports/{rep['id']}"})
        m = re.fullmatch(r"/reports/([0-9a-f-]{36})/(evidence|events)", path)
        if not m or m.group(1) not in reports:
            return self.problem(404, "Not found")
        rid = m.group(1)
        if m.group(2) == "events":
            ev = json.loads(raw or b"{}")
            if ev.get("status") != "withdrawn":
                return self.problem(422, "Clients may only send withdrawn")
            add_event(rid, "withdrawn", self.version, reason=ev.get("reason") or {"code": "reporter_request"},
                      actor={"type": "client", "id": (ev.get("actor") or {}).get("id", "client")})
            return self.send(201)
        # evidence (multipart): metadata part + file part
        ctype = self.headers.get("Content-Type", "")
        boundary = ctype.split("boundary=")[-1].encode()
        parts = {}
        for part in raw.split(b"--" + boundary):
            if b"\r\n\r\n" not in part:
                continue
            head, content = part.split(b"\r\n\r\n", 1)
            name = re.search(rb'name="([^"]+)"', head)
            if name:
                parts[name.group(1).decode()] = content.rstrip(b"\r\n")
        try:
            meta = json.loads(parts["metadata"])
        except (KeyError, ValueError):
            return self.problem(422, "metadata part required")
        if "file" not in parts or hashlib.sha256(parts["file"]).hexdigest() != meta.get("sha256"):
            return self.problem(422, "sha256 does not match the file")
        reports[rid].setdefault("evidence", []).append(meta)
        self.send(201)


def main() -> None:
    global SECRET
    p = argparse.ArgumentParser()
    p.add_argument("--port", type=int, default=8790)
    p.add_argument("--secret", default="", help="sign webhooks to callback_url with this secret")
    a = p.parse_args()
    SECRET = a.secret
    print(f"mock RDS receiver on :{a.port}")
    ThreadingHTTPServer(("", a.port), H).serve_forever()


if __name__ == "__main__":
    main()
