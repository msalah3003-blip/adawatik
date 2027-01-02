#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""facts-check.py — فحص تقادم الأرقام في data/facts.json.

لكل صف: يقارن last_verified بالنهارده، ويطلع «قديم» لو عدّى max_age_days.
max_age_days = null معناها إن الرقم بيتجاب حيّ (زي الذهب) — مش ببيتقادم.

الاستخدام:
    python3 facts-check.py [--file data/facts.json] [--today 2027-01-02] [--json]

الخروج: 0 لو كله سليم، 1 لو فيه صف قديم، 2 لو الملف مش مقروء.
"""
import argparse
import datetime
import json
import sys


def parse_args():
    ap = argparse.ArgumentParser()
    ap.add_argument("--file", default="data/facts.json")
    ap.add_argument("--today", default=None, help="تاريخ الفحص (YYYY-MM-DD)؛ الافتراضي النهارده")
    ap.add_argument("--json", action="store_true")
    return ap.parse_args()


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

    rows, stale = [], 0
    for fact in doc.get("facts", []):
        last = fact.get("last_verified")
        max_age = fact.get("max_age_days")
        try:
            last_date = datetime.date.fromisoformat(last) if last else None
        except ValueError:
            last_date = None
        age = (today - last_date).days if last_date else None
        if max_age is None:
            state = "live"          # بيتجاب حيّ، مفيش تقادم مخزّن
        elif age is None:
            state = "unknown"       # تاريخ ناقص = عيب
            stale += 1
        elif age > max_age:
            state = "stale"
            stale += 1
        else:
            state = "ok"
        rows.append({
            "key": fact.get("key"),
            "title": fact.get("title"),
            "owner": fact.get("owner"),
            "last_verified": last,
            "max_age_days": max_age,
            "age_days": age,
            "state": state,
            "source_org": fact.get("source_org"),
            "source_url": fact.get("source_url"),
            "value": fact.get("value"),
            "pages": fact.get("pages", []),
        })

    if args.json:
        print(json.dumps({"today": today.isoformat(), "stale": stale, "rows": rows},
                         ensure_ascii=False, indent=1))
    else:
        print("فحص %s — %d صف · قديم %d" % (today.isoformat(), len(rows), stale))
        for r in rows:
            print("  %-20s %-8s عمره=%-5s حد=%-4s مالك=%s" % (
                r["key"], r["state"], r["age_days"], r["max_age_days"], r["owner"]))
            if r["state"] in ("stale", "unknown"):
                print("      ↳ %s — المصدر: %s" % (r["title"], r["source_org"] or "غير مذكور"))
                print("      ↳ القيمة المسجّلة: %s" % (r["value"],))
                print("      ↳ الصفحات: %s" % (", ".join(r["pages"]),))
    return 1 if stale else 0


if __name__ == "__main__":
    sys.exit(main())
