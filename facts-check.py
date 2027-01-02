#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""facts-check.py — فحص تقادم الأرقام في data/facts.json.

لكل صف:
  - max_age_days رقم  → يتقادم لما العمر يعدّيه.
  - mode="live"       → الرقم بيتجاب حيّ. الحد هو live_max_silence_days:
                        لو المصدر سكت أكتر من كده، الصف يتحسب «ساكت» = عيب.
                        مع --probe-live بيتعمل نداء للمصدر؛ لو رد، الصف نضيف النهارده.

الاستخدام:
    python3 facts-check.py [--file data/facts.json] [--today YYYY-MM-DD] [--probe-live] [--json]

الخروج: 0 كله سليم · 1 فيه صف محتاج مراجعة · 2 الملف مش مقروء.
"""
import argparse
import datetime
import json
import sys
import urllib.request

UA = "Mozilla/5.0 (facts-check)"


def parse_args():
    ap = argparse.ArgumentParser()
    ap.add_argument("--file", default="data/facts.json")
    ap.add_argument("--today", default=None, help="تاريخ الفحص (YYYY-MM-DD)؛ الافتراضي النهارده")
    ap.add_argument("--probe-live", action="store_true", help="نداء المصادر الحيّة والتأكد إنها بترد")
    ap.add_argument("--timeout", type=int, default=15)
    ap.add_argument("--json", action="store_true")
    return ap.parse_args()


def probe(url, timeout):
    """True لو المصدر ردّ، False لو وقع، None لو مفيش URL."""
    if not url:
        return None
    try:
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return 200 <= r.status < 400
    except Exception:
        return False


def main():
    args = parse_args()
    try:
        with open(args.file, encoding="utf-8") as fh:
            doc = json.load(fh)
    except (OSError, ValueError) as exc:
        print("مش قادر أقرا %s: %s" % (args.file, exc), file=sys.stderr)
        return 2

    today = (datetime.date.fromisoformat(args.today) if args.today
             else datetime.date.today())

    rows, bad = [], 0
    for fact in doc.get("facts", []):
        key = fact.get("key")
        last = fact.get("last_verified")
        mode = fact.get("mode")
        max_age = fact.get("max_age_days")
        try:
            last_date = datetime.date.fromisoformat(last) if last else None
        except ValueError:
            last_date = None
        age = (today - last_date).days if last_date else None

        probe_note = ""
        if mode == "live":
            limit = fact.get("live_max_silence_days")
            if args.probe_live:
                ok = probe(fact.get("source_url"), args.timeout)
                if ok is True:
                    age, state, probe_note = 0, "live", "المصدر ردّ النهارده"
                elif ok is False:
                    state, probe_note = "silent", "المصدر الحيّ مش بيرد"
                else:
                    state, probe_note = ("ok" if age is not None and limit is not None and age <= limit
                                         else "silent"), "مفيش URL للفحص"
            else:
                if age is None or limit is None:
                    state = "unknown"
                elif age > limit:
                    state = "silent"
                else:
                    state = "live"
            if state in ("silent", "unknown"):
                bad += 1
        elif max_age is None:
            state = "unknown"          # صف بلا حد وبلا وضع حيّ = عيب في الملف
            bad += 1
        elif age is None:
            state = "unknown"
            bad += 1
        elif age > max_age:
            state = "stale"
            bad += 1
        else:
            state = "ok"

        rows.append({
            "key": key, "title": fact.get("title"), "owner": fact.get("owner"),
            "applier": fact.get("applier"), "last_verified": last,
            "max_age_days": max_age, "mode": mode, "age_days": age,
            "state": state, "probe": probe_note,
            "source_org": fact.get("source_org"), "source_url": fact.get("source_url"),
            "value": fact.get("value"), "pages": fact.get("pages", []),
        })

    if args.json:
        print(json.dumps({"today": today.isoformat(), "needs_review": bad, "rows": rows},
                         ensure_ascii=False, indent=1))
    else:
        print("فحص %s — %d صف · محتاج مراجعة %d" % (today.isoformat(), len(rows), bad))
        for r in rows:
            print("  %-20s %-8s عمره=%-5s حد=%-4s مالك=%s" % (
                r["key"], r["state"], r["age_days"], r["max_age_days"], r["owner"]))
            if r["probe"]:
                print("      ↳ فحص المصدر: %s" % r["probe"])
            if r["state"] in ("stale", "silent", "unknown"):
                print("      ↳ %s — المصدر: %s" % (r["title"], r["source_org"] or "غير مذكور"))
                print("      ↳ القيمة المسجّلة: %s" % (r["value"],))
                print("      ↳ الصفحات: %s" % (", ".join(r["pages"]),))
                print("      ↳ ينشرها: %s" % (r["applier"] or "غير محدد"))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
