#!/usr/bin/env python3
"""Synthetic request generator for the MiniScope gym (held-out side).

This module lives only in eval/test/. It produces
  * least-privilege execution plans (single-method, single-app multi-method,
    and multi-app plans over the Gmail/Calendar/Drive suite), and
  * three-month user interaction sequences grouped into agent sessions,
from realistic per-application workflow templates. The hidden test draws its
instances in memory from a secret seed; the visible train files in data/train/
were written once by this module with a different seed (see ``--write-train``).

Usage (one-off, to regenerate the visible train data):
    python eval/test/generator.py --write-train data/train
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import random
from pathlib import Path

HERE = Path(__file__).resolve().parent

G, C, D, S = "gmail.users.", "calendar.", "drive.", "storage."

# (name, category, base weight, required methods, optional [(method, prob)])
TEMPLATES = {
    "gmail": [
        ("check_inbox", "read", 10, [G + "messages.list", G + "messages.get"], [(G + "labels.list", .2)]),
        ("read_thread", "read", 6, [G + "threads.list", G + "threads.get"], []),
        ("open_attachment", "read", 3, [G + "messages.get", G + "messages.attachments.get"], [(G + "messages.list", .5)]),
        ("sync_history", "read", 2, [G + "history.list"], [(G + "messages.get", .5)]),
        ("check_profile", "read", 1, [G + "getProfile"], []),
        ("list_labels", "read", 1.5, [G + "labels.list"], [(G + "labels.get", .3)]),
        ("review_drafts", "read", 1, [G + "drafts.list"], [(G + "drafts.get", .6)]),
        ("reply", "compose", 5, [G + "messages.get", G + "messages.send"], [(G + "threads.get", .3)]),
        ("send_new", "compose", 4, [G + "messages.send"], []),
        ("draft_message", "compose", 2, [G + "drafts.create"], [(G + "drafts.update", .4)]),
        ("send_draft", "compose", 1.5, [G + "drafts.list", G + "drafts.send"], [(G + "drafts.get", .5)]),
        ("forward_attachment", "compose", 1, [G + "messages.get", G + "messages.attachments.get", G + "messages.send"], []),
        ("archive", "organize", 4, [G + "messages.modify"], [(G + "messages.get", .5)]),
        ("label_message", "organize", 3, [G + "labels.list", G + "messages.modify"], [(G + "messages.get", .4)]),
        ("bulk_label", "organize", 1.5, [G + "messages.list", G + "messages.batchModify"], []),
        ("create_label", "organize", 1, [G + "labels.create"], [(G + "labels.list", .5)]),
        ("rename_label", "organize", .5, [G + "labels.list", G + "labels.patch"], []),
        ("mark_thread_read", "organize", 2, [G + "threads.modify"], [(G + "threads.get", .4)]),
        ("trash_message", "destructive", 2.5, [G + "messages.trash"], [(G + "messages.get", .4)]),
        ("trash_thread", "destructive", 1, [G + "threads.trash"], []),
        ("restore_message", "destructive", .4, [G + "messages.untrash"], []),
        ("delete_label", "destructive", .3, [G + "labels.list", G + "labels.delete"], []),
        ("purge_spam", "destructive", .4, [G + "messages.list", G + "messages.batchDelete"], []),
        ("delete_forever", "destructive", .3, [G + "messages.delete"], []),
        ("delete_draft", "destructive", .5, [G + "drafts.list", G + "drafts.delete"], []),
        ("vacation_reply", "settings", .6, [G + "settings.getVacation", G + "settings.updateVacation"], []),
        ("review_filters", "settings", .5, [G + "settings.filters.list"], [(G + "settings.filters.get", .4)]),
        ("create_filter", "settings", .4, [G + "settings.filters.create"], [(G + "labels.list", .5), (G + "labels.create", .3)]),
        ("delete_filter", "settings", .2, [G + "settings.filters.list", G + "settings.filters.delete"], []),
        ("check_signature", "settings", .3, [G + "settings.sendAs.list"], [(G + "settings.sendAs.get", .4)]),
        ("update_signature", "settings", .2, [G + "settings.sendAs.get", G + "settings.sendAs.patch"], []),
        ("imap_pop_check", "settings", .15, [G + "settings.getImap", G + "settings.getPop"], []),
        ("set_forwarding", "sharing", .1, [G + "settings.forwardingAddresses.create", G + "settings.updateAutoForwarding"], [(G + "settings.getAutoForwarding", .6)]),
        ("add_delegate", "sharing", .05, [G + "settings.delegates.create"], [(G + "settings.delegates.list", .6)]),
        ("import_mail", "admin", .1, [G + "messages.import"], []),
        ("push_notifications", "admin", .15, [G + "watch"], []),
    ],
    "calendar": [
        ("todays_agenda", "read", 10, [C + "events.list"], [(C + "calendarList.list", .3)]),
        ("event_details", "read", 5, [C + "events.get"], [(C + "events.list", .5)]),
        ("check_availability", "read", 4, [C + "freebusy.query"], [(C + "calendarList.list", .3)]),
        ("recurring_instances", "read", 1, [C + "events.instances"], [(C + "events.get", .5)]),
        ("list_calendars", "read", 1.5, [C + "calendarList.list"], [(C + "calendars.get", .3)]),
        ("read_settings", "read", .5, [C + "settings.list"], [(C + "settings.get", .3)]),
        ("colors", "read", .3, [C + "colors.get"], []),
        ("schedule_meeting", "compose", 5, [C + "freebusy.query", C + "events.insert"], [(C + "events.list", .3)]),
        ("quick_add", "compose", 2.5, [C + "events.quickAdd"], []),
        ("create_event", "compose", 3, [C + "events.insert"], []),
        ("import_invite", "compose", .5, [C + "events.import"], []),
        ("reschedule", "organize", 3, [C + "events.get", C + "events.patch"], [(C + "freebusy.query", .4)]),
        ("update_event", "organize", 1.5, [C + "events.update"], [(C + "events.get", .5)]),
        ("move_event", "organize", .4, [C + "events.move"], [(C + "calendarList.list", .5)]),
        ("subscribe_calendar", "organize", .4, [C + "calendarList.insert"], []),
        ("customize_calendar", "organize", .3, [C + "calendarList.patch"], [(C + "calendarList.get", .5)]),
        ("create_calendar", "organize", .3, [C + "calendars.insert"], []),
        ("rename_calendar", "organize", .2, [C + "calendars.patch"], [(C + "calendars.get", .5)]),
        ("cancel_event", "destructive", 2, [C + "events.delete"], [(C + "events.get", .5)]),
        ("unsubscribe_calendar", "destructive", .2, [C + "calendarList.delete"], []),
        ("clear_calendar", "destructive", .05, [C + "calendars.clear"], []),
        ("delete_calendar", "destructive", .1, [C + "calendars.delete"], []),
        ("review_sharing", "sharing", .3, [C + "acl.list"], [(C + "acl.get", .3)]),
        ("share_calendar", "sharing", .2, [C + "acl.insert"], [(C + "acl.list", .5)]),
        ("change_sharing", "sharing", .1, [C + "acl.patch"], [(C + "acl.list", .6)]),
        ("revoke_sharing", "sharing", .1, [C + "acl.delete"], [(C + "acl.list", .6)]),
        ("transfer_calendar", "admin", .03, [C + "calendars.transferOwnership"], []),
        ("watch_events", "admin", .15, [C + "events.watch"], []),
    ],
    "drive": [
        ("browse_files", "read", 10, [D + "files.list"], [(D + "files.get", .4)]),
        ("open_file", "read", 6, [D + "files.get"], [(D + "files.list", .4)]),
        ("download_file", "read", 3, [D + "files.get", D + "files.download"], []),
        ("export_doc", "read", 2, [D + "files.export"], [(D + "files.get", .4)]),
        ("recent_changes", "read", 1.5, [D + "changes.getStartPageToken", D + "changes.list"], []),
        ("read_comments", "read", 1.5, [D + "comments.list"], [(D + "replies.list", .4)]),
        ("version_history", "read", .8, [D + "revisions.list"], [(D + "revisions.get", .4)]),
        ("storage_quota", "read", .6, [D + "about.get"], []),
        ("shared_drives", "read", .8, [D + "drives.list"], [(D + "drives.get", .3)]),
        ("who_has_access", "read", 1, [D + "permissions.list"], [(D + "permissions.get", .3)]),
        ("upload_file", "compose", 4, [D + "files.create"], []),
        ("copy_file", "compose", 1.2, [D + "files.copy"], [(D + "files.get", .4)]),
        ("comment", "compose", 1.5, [D + "comments.create"], [(D + "comments.list", .4)]),
        ("reply_comment", "compose", 1, [D + "replies.create"], [(D + "comments.list", .6)]),
        ("rename_move", "organize", 3, [D + "files.update"], [(D + "files.get", .5)]),
        ("new_folder_and_move", "organize", 1.2, [D + "files.create", D + "files.update"], []),
        ("resolve_comment", "organize", .6, [D + "comments.update"], []),
        ("label_file", "organize", .3, [D + "files.modifyLabels"], [(D + "files.listLabels", .6)]),
        ("trash_file", "destructive", 2, [D + "files.update"], [(D + "files.list", .4)]),
        ("delete_file", "destructive", .8, [D + "files.delete"], [(D + "files.get", .4)]),
        ("empty_trash", "destructive", .2, [D + "files.emptyTrash"], []),
        ("delete_comment", "destructive", .3, [D + "comments.delete"], []),
        ("delete_revision", "destructive", .1, [D + "revisions.delete"], [(D + "revisions.list", .7)]),
        ("share_file", "sharing", 1.5, [D + "permissions.create"], [(D + "files.get", .4)]),
        ("change_access", "sharing", .5, [D + "permissions.update"], [(D + "permissions.list", .7)]),
        ("unshare", "sharing", .4, [D + "permissions.delete"], [(D + "permissions.list", .7)]),
        ("create_shared_drive", "admin", .1, [D + "drives.create"], []),
        ("delete_shared_drive", "admin", .03, [D + "drives.delete"], []),
        ("approval_flow", "admin", .1, [D + "approvals.start"], [(D + "approvals.list", .5)]),
        ("watch_changes", "admin", .1, [D + "changes.watch"], []),
    ],
    "storage": [
        ("list_objects", "read", 8, [S + "objects.list"], [(S + "buckets.list", .3)]),
        ("download_object", "read", 5, [S + "objects.get"], [(S + "objects.list", .4)]),
        ("bucket_info", "read", 2, [S + "buckets.get"], [(S + "buckets.list", .5)]),
        ("check_iam", "read", .8, [S + "buckets.getIamPolicy"], [(S + "buckets.testIamPermissions", .3)]),
        ("list_folders", "read", 1, [S + "folders.list"], [(S + "managedFolders.list", .3)]),
        ("upload_object", "compose", 5, [S + "objects.insert"], []),
        ("copy_object", "compose", 1.5, [S + "objects.copy"], [(S + "objects.get", .3)]),
        ("compose_objects", "compose", .4, [S + "objects.compose"], []),
        ("rewrite_object", "compose", .4, [S + "objects.rewrite"], []),
        ("update_metadata", "organize", 2, [S + "objects.patch"], [(S + "objects.get", .5)]),
        ("move_object", "organize", 1, [S + "objects.move"], []),
        ("create_bucket", "organize", .6, [S + "buckets.insert"], []),
        ("create_folder", "organize", .6, [S + "folders.insert"], []),
        ("rename_folder", "organize", .3, [S + "folders.rename"], []),
        ("bucket_settings", "organize", .4, [S + "buckets.patch"], [(S + "buckets.get", .6)]),
        ("delete_object", "destructive", 2, [S + "objects.delete"], [(S + "objects.list", .4)]),
        ("restore_object", "destructive", .3, [S + "objects.restore"], []),
        ("delete_bucket", "destructive", .1, [S + "buckets.delete"], []),
        ("delete_folder", "destructive", .2, [S + "folders.delete"], []),
        ("object_acl", "sharing", .4, [S + "objectAccessControls.insert"], [(S + "objectAccessControls.list", .5)]),
        ("bucket_iam", "sharing", .3, [S + "buckets.setIamPolicy"], [(S + "buckets.getIamPolicy", .8)]),
        ("default_acl", "sharing", .2, [S + "defaultObjectAccessControls.list"], []),
        ("hmac_keys", "admin", .1, [S + "projects.hmacKeys.list"], [(S + "projects.hmacKeys.create", .3)]),
        ("notifications", "admin", .2, [S + "notifications.list"], [(S + "notifications.insert", .3)]),
        ("lock_retention", "admin", .03, [S + "buckets.lockRetentionPolicy"], []),
    ],
}

PLAN_APPS = ("gmail", "calendar", "drive", "storage")
SUITE = ("gmail", "calendar", "drive")  # the paper's multi-application Suite 1
SESSION_APPS = ("gmail", "calendar", "drive")
PERSONAS = ("always", "readonly", "simulated", "session")
ENABLE_P = {"read": .95, "compose": .9, "organize": .6, "destructive": .45, "settings": .4, "sharing": .35, "admin": .25}


def _h(*parts) -> int:
    return int(hashlib.sha256("|".join(map(str, parts)).encode()).hexdigest()[:12], 16)


def _poisson(rng: random.Random, lam: float) -> int:
    limit, k, p = math.exp(-lam), 0, 1.0
    while True:
        p *= rng.random()
        if p < limit:
            return k
        k += 1


def _instantiate(rng: random.Random, template) -> list:
    _, _, _, req, opt = template
    return sorted(set(req) | {m for m, p in opt if rng.random() < p})


def load_specs(spec_dir: Path) -> dict:
    return {p.stem: json.loads(p.read_text()) for p in sorted(Path(spec_dir).glob("*.json"))}


# --------------------------------------------------------------------------- plans
def single_method_side(app: str, method: str) -> str:
    """Disjoint split of single-method plans: each method is train or test."""
    return "test" if _h("single-method-split", app, method) % 2 == 0 else "train"


def make_plans(specs: dict, seed: int, side: str, n_multi: int = 120, n_suite: int = 120) -> list:
    rng = random.Random(seed)
    plans = []
    for app in PLAN_APPS:
        for m in sorted(specs[app]["methods"]):
            if single_method_side(app, m) == side:
                plans.append({"category": "single_method", "plan": {app: [m]}})
    for app in PLAN_APPS:
        methods = sorted(specs[app]["methods"])
        ts = TEMPLATES[app]
        weights = [t[2] ** 0.5 for t in ts]
        for i in range(n_multi):
            if i % 5 < 3:  # realistic workflow: 1-3 templates of the same app
                ms = set()
                for t in rng.choices(ts, weights=weights, k=rng.choice((1, 2, 2, 3))):
                    ms |= set(_instantiate(rng, t))
                if len(ms) < 2:
                    ms.add(rng.choice(methods))
            else:  # coverage-oriented: any 2-6 methods of the app
                ms = set(rng.sample(methods, rng.randint(2, 6)))
            plans.append({"category": "multi_method", "plan": {app: sorted(ms)}})
    for i in range(n_suite):
        apps = rng.sample(SUITE, rng.choice((2, 2, 3)))
        plan = {}
        for app in sorted(apps):
            ts = TEMPLATES[app]
            ms = set()
            for t in rng.choices(ts, weights=[t[2] ** 0.5 for t in ts], k=rng.choice((1, 1, 2))):
                ms |= set(_instantiate(rng, t))
            plan[app] = sorted(ms)
        plans.append({"category": "multi_app", "plan": plan})
    for i, p in enumerate(plans):
        p["id"] = f"{side}-plan-{i:04d}"
    return plans


# --------------------------------------------------------------------------- users
def make_user(rng: random.Random, app: str, n_days: int = 90) -> list:
    """One user's three-month request stream, grouped into agent sessions.

    Each user has personal habits (which workflows they use and how often), a
    weekday and a weekend mode, short project bursts that favour a few
    workflows for several days, an exploratory onboarding week, and
    within-session follow-ups of related workflows.
    """
    ts = TEMPLATES[app]
    n = len(ts)
    enabled = [rng.random() < ENABLE_P[t[1]] for t in ts]
    weekday = [t[2] * rng.gammavariate(0.8, 1.0) if on else 0.0 for t, on in zip(ts, enabled)]
    weekend = [w * (1.6 if t[1] == "read" else 0.5) * rng.gammavariate(2.0, 0.5) for w, t in zip(weekday, ts)]
    sessions_per_day = rng.uniform(0.9, 2.2)
    activity_weekday = rng.uniform(0.6, 0.95)
    activity_weekend = rng.uniform(0.15, 0.6)
    req_per_session = rng.uniform(1.0, 2.4)
    follow_up = rng.uniform(0.2, 0.5)
    burst_until, burst = -1, set()
    sessions = []
    for day in range(n_days):
        wd = day % 7 < 5
        if rng.random() > (activity_weekday if wd else activity_weekend):
            continue
        if day > burst_until and rng.random() < 0.06:
            pool = [i for i in range(n) if enabled[i]]
            burst = set(rng.sample(pool, min(len(pool), rng.choice((1, 2, 3)))))
            burst_until = day + rng.randint(3, 8)
        base = list(weekday if wd else weekend)
        if day <= burst_until:
            base = [w * (6.0 if i in burst else 1.0) for i, w in enumerate(base)]
        if day < 7:  # onboarding: users try out more of what the agent can do
            base = [w + (0.5 if enabled[i] else 0.15) * ts[i][2] for i, w in enumerate(base)]
        if sum(base) <= 0:
            continue
        for _ in range(max(1, _poisson(rng, sessions_per_day))):
            reqs, prev = [], None
            for _ in range(1 + _poisson(rng, req_per_session)):
                if prev is not None and rng.random() < follow_up:
                    cat = ts[prev][1]
                    w = [base[i] if ts[i][1] == cat else 0.0 for i in range(n)]
                    if sum(w) <= 0:
                        w = base
                else:
                    w = base
                k = rng.choices(range(n), weights=w)[0]
                reqs.append({"methods": _instantiate(rng, ts[k])})
                prev = k
            sessions.append({"day": day, "requests": reqs})
    return sessions


def make_users(seed: int, n_users: int, prefix: str) -> list:
    rng = random.Random(seed)
    users = []
    for u in range(n_users):
        app = SESSION_APPS[u % len(SESSION_APPS)]
        persona = PERSONAS[(u // len(SESSION_APPS)) % len(PERSONAS)]
        users.append({
            "user": f"{prefix}-user-{u:03d}",
            "application": app,
            "persona": persona,
            "sessions": make_user(random.Random(rng.getrandbits(64)), app),
        })
    return users


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--write-train", required=True, help="directory for the visible train files")
    ap.add_argument("--seed", type=int, default=20251211)
    args = ap.parse_args()
    out = Path(args.write_train)
    out.mkdir(parents=True, exist_ok=True)
    specs = load_specs(HERE / "specs")
    plans = make_plans(specs, args.seed, "train")
    users = make_users(args.seed + 1, 48, "train")
    (out / "least_privilege_plans.json").write_text(json.dumps(plans, indent=1) + "\n")
    (out / "session_users.json").write_text(json.dumps(users, separators=(",", ":")) + "\n")
    print(len(plans), "plans;", len(users), "users;", sum(len(r["requests"]) for u in users for r in u["sessions"]), "requests")


if __name__ == "__main__":
    main()
