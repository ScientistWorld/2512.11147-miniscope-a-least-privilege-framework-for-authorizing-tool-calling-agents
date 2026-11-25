#!/usr/bin/env python3
"""Build the gym's service specifications from Google API discovery documents.

Usage:
    python data/build_specs.py data/downloads/discovery data/specs

Each output spec lists, for one application,
  * every API method with its HTTP verb, a one-line description and a
    ``read_only`` flag (GET, or a read verb such as ``list``/``query``/``watch``),
  * every OAuth scope with its description, the methods it authorizes, and a
    ``read_only`` flag (true when every method it authorizes is read-only).
The method -> accepted-scopes mapping is taken verbatim from the discovery
document's per-method ``scopes`` field.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

READ_VERBS = {
    "get", "list", "query", "watch", "stop", "export", "instances", "getProfile",
    "getStartPageToken", "generateIds", "listLabels", "download", "generateCseToken",
    "getVacation", "getAutoForwarding", "getImap", "getPop", "getLanguage",
    "getIamPolicy", "testIamPermissions", "getStorageLayout",
}

SOURCES = {
    "gmail": ("gmail_v1.json", "Gmail"),
    "calendar": ("calendar_v3.json", "Google Calendar"),
    "drive": ("drive_v3.json", "Google Drive"),
    "storage": ("storage_v1.json", "Google Cloud Storage"),
}


def short_scope(url: str) -> str:
    url = url.rstrip("/")
    if url == "https://mail.google.com":
        return "mail.google.com"
    return url.replace("https://www.googleapis.com/auth/", "")


def walk(resource: dict, out: list) -> None:
    for _, method in sorted(resource.get("methods", {}).items()):
        out.append(method)
    for _, sub in sorted(resource.get("resources", {}).items()):
        walk(sub, out)


def build(app: str, title: str, disc: dict) -> dict:
    methods: list = []
    walk(disc, methods)
    scope_desc = {
        short_scope(k): v.get("description", "")
        for k, v in disc.get("auth", {}).get("oauth2", {}).get("scopes", {}).items()
    }
    method_meta: dict = {}
    scopes: dict = {}
    for m in methods:
        mid = m["id"]
        verb = mid.split(".")[-1]
        http = m.get("httpMethod", "GET")
        method_meta[mid] = {
            "http_method": http,
            "read_only": http == "GET" or verb in READ_VERBS,
            "description": (m.get("description") or "").strip().split("\n")[0][:240],
        }
        for s in m.get("scopes", []):
            scopes.setdefault(short_scope(s), set()).add(mid)
    out_scopes = {}
    for s in sorted(scopes):
        ms = sorted(scopes[s])
        out_scopes[s] = {
            "description": scope_desc.get(s, ""),
            "methods": ms,
            "read_only": all(method_meta[x]["read_only"] for x in ms),
        }
    covered = {m for v in out_scopes.values() for m in v["methods"]}
    return {
        "application": app,
        "title": title,
        "source": (
            f"Google API discovery document {disc.get('name')}/{disc.get('version')} "
            f"(revision {disc.get('revision')})"
        ),
        "methods": {k: method_meta[k] for k in sorted(method_meta) if k in covered},
        "scopes": out_scopes,
    }


def main() -> None:
    src, dst = Path(sys.argv[1]), Path(sys.argv[2])
    dst.mkdir(parents=True, exist_ok=True)
    for app, (fname, title) in SOURCES.items():
        spec = build(app, title, json.loads((src / fname).read_text()))
        (dst / f"{app}.json").write_text(json.dumps(spec, indent=1, sort_keys=True) + "\n")
        print(f"{app}: {len(spec['methods'])} methods, {len(spec['scopes'])} scopes")


if __name__ == "__main__":
    main()
