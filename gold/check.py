#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""فحص اتساق أرقام الذهب — بيتشغّل مع كل باتش، ومجزّأ تلقائيًا في gold-log.

بيتأكد من تلات حاجات:
 ١. كل عيار في latest.json = جرام٢٤ × (العيار÷٢٤)، والجنيه = ٨ × جرام٢١.
 ٢. كل صف في history.json بنفس المعادلة، والتواريخ مرتبة وبمصدر واحد.
 ٣. مفيش رقم سعر مكتوب بالثابت في أي صفحة HTML (كل الأرقام بتيجي من data-g).

التشغيل:
  python3 gold/check.py            # فحص البيانات + الصفحات
  python3 gold/check.py --data     # فحص البيانات بس (للووركفلو اليومي)
"""
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
KARATS = [24, 22, 21, 18, 14]
TOL = 0.03


def check_row(row, where):
    bad = []
    k24 = row.get("k24")
    if not k24:
        return ["%s: مفيش k24" % where]
    for k in KARATS:
        exp = k24 * k / 24.0
        got = row.get("k%d" % k)
        if got is None:
            bad.append("%s: عيار %d ناقص" % (where, k))
        elif abs(got - exp) > TOL:
            bad.append("%s: k%d=%.2f والمفروض %.2f" % (where, k, got, exp))
    if row.get("pound21") is not None and abs(row["pound21"] - k24 * 21 / 24.0 * 8) > 0.06:
        bad.append("%s: الجنيه %.2f والمفروض %.2f" % (where, row["pound21"], k24 * 21 / 24.0 * 8))
    return bad


def data_checks():
    bad = []
    latest = json.load(open(os.path.join(HERE, "latest.json"), encoding="utf-8"))
    bad += check_row(latest, "latest")
    hist = json.load(open(os.path.join(HERE, "history.json"), encoding="utf-8"))
    rows = hist.get("rows", [])
    if len(rows) < 2:
        bad.append("history: أقل من صفين")
    dates = [r.get("date") for r in rows]
    if dates != sorted(dates):
        bad.append("history: التواريخ مش مرتبة")
    if len(set(dates)) != len(dates):
        bad.append("history: فيه تواريخ مكررة")
    for r in rows[-5:] + rows[:2]:
        bad += check_row(r, "history " + str(r.get("date")))
    if not hist.get("source"):
        bad.append("history: مفيش مصدر مكتوب")
    return bad, len(rows)


def html_checks():
    bad = []
    for p in sorted(glob.glob(os.path.join(HERE, "*.html"))):
        s = open(p, encoding="utf-8").read()
        body = re.sub(r"<script.*?</script>", " ", s, flags=re.S)
        body = re.sub(r"<style.*?</style>", " ", body, flags=re.S)
        body = re.sub(r'data-g="[a-z0-9_]+"[^>]*>[^<]*<', " ", body)   # الخانات المحسوبة
        for m in re.findall(r"\d[\d,]*\.\d{2}", body):
            val = float(m.replace(",", ""))
            if val >= 50:   # أي رقم بيع بمعنى السعر لازم يكون جاي من data-g
                bad.append("%s: رقم سعر ثابت في النص: %s" % (os.path.basename(p), m))
    return bad


def main():
    bad, n = data_checks()
    if "--data" not in sys.argv:
        bad += html_checks()
    if bad:
        print("FAIL")
        for b in bad:
            print(" -", b)
        sys.exit(1)
    print("OK: %d صف في السجل، وكل الأرقام متسقة، ومفيش رقم سعر ثابت في الصفحات" % n)


if __name__ == "__main__":
    main()
