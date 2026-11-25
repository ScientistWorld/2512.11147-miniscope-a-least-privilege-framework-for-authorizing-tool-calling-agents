#!/usr/bin/env python3
"""Diagnostic only: dump the hidden test users so the oracle upper bound can read them."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "eval" / "test"))
import evaluate as ev  # noqa: E402
import generator  # noqa: E402

users = generator.make_users(ev.USER_SEED, ev.N_USERS, "test")
out = ROOT / "tmp" / "hardening" / "test_users.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(users))
print(out, len(users))
