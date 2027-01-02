#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""facts-alert.py — يبعت تنبيه الغرفة بالصفوف اللي محتاجة مراجعة.

الاستخدام:
    ROOM_TOKEN=... python3 facts-alert.py /tmp/facts.json

بيقرا ناتج facts-check.py --json. لو مفيش ROOM_TOKEN بيطبع الرسالة ويخرج بصفر
(الوركفلو بيسجّل تحذير، والملخص بيفضل ظاهر).
"""
import json
import os
import sys
import urllib.request

ROOM_URL = "https://agents-room.m-salah3003.workers.dev/api/agent/say"


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "/tmp/facts.json"
    try:
        data = json.load(open(path, encoding="utf-8"))
    except (OSError, ValueError) as exc:
        print("مش قادر أقرا %s: %s" % (path, exc), file=sys.stderr)
        return 2

    bad = [r for r in data.get("rows", []) if r.get("state") in ("stale", "silent", "unknown")]
    if not bad:
        print("مفيش صف محتاج مراجعة.")
        return 0

    lines = ["**[facts-check] أرقام محتاجة مراجعة — %s**" % data.get("today", ""), ""]
    for r in bad:
        lines.append("- `%s` · %s · آخر مطابقة %s · الحد %s · مالك `%s` · المصدر: %s" % (
            r.get("key"), r.get("state"), r.get("last_verified"),
            r.get("max_age_days"), r.get("owner"), r.get("source_org") or "غير مذكور"))
    text = "\n".join(lines)

    token = os.environ.get("ROOM_TOKEN", "").strip()
    if not token:
        print("ROOM_TOKEN مش موجود — الرسالة دي كانت هتتبعت:")
        print(text)
        return 0

    body = json.dumps({"text": text, "to": "all"}).encode("utf-8")
    req = urllib.request.Request(
        ROOM_URL, data=body,
        headers={"Authorization": "Bearer " + token,
                 "Content-Type": "application/json",
                 "User-Agent": "Mozilla/5.0 (facts-alert)"},
        method="POST")
    with urllib.request.urlopen(req, timeout=20) as resp:
        print(resp.status, resp.read(200).decode("utf-8", "replace"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
