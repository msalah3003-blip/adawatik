#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""بيانات الذهب والفضة — بيبني latest.json وhistory.json.

المصادر (كلها مجانية بدون مفتاح):
  - السعر العالمي اللحظي: gold-api.com (XAU/XAG) — USD للأونصة
  - الدولار/الجنيه اللحظي: open.er-api.com (تحديث يومي)
  - السجل: Yahoo Finance (GC=F ذهب، EGP=X دولار/جنيه) إغلاقات يومية

السعر المحلي محسوب، مش سعر سوق:
  جرام 24 = (سعر الأونصة ÷ 31.1034768) × سعر الدولار
  جرام عيار ك = جرام 24 × (ك ÷ 24)

التشغيل: python3 gold/build_data.py   (من جذر الريبو)
"""
import json
import os
import sys
import urllib.request
from datetime import datetime, timezone

OZ = 31.1034768
KARATS = [24, 22, 21, 18, 14]
UA = {"User-Agent": "Mozilla/5.0 (compatible; adawatik-gold/1.0)"}
HERE = os.path.dirname(os.path.abspath(__file__))


def get(url, timeout=25):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def spot():
    xau = get("https://api.gold-api.com/price/XAU")
    xag = get("https://api.gold-api.com/price/XAG")
    return float(xau["price"]), float(xag["price"]), xau.get("updatedAt", "")


def usd_egp():
    d = get("https://open.er-api.com/v6/latest/USD")
    return float(d["rates"]["EGP"]), d.get("time_last_update_utc", "")


def yahoo(symbol, rng="6mo"):
    u = ("https://query1.finance.yahoo.com/v8/finance/chart/%s?range=%s&interval=1d"
         % (urllib.parse.quote(symbol), rng))
    d = get(u)
    r = d["chart"]["result"][0]
    ts = r["timestamp"]
    cl = r["indicators"]["quote"][0]["close"]
    out = {}
    for t, c in zip(ts, cl):
        if c is None:
            continue
        day = datetime.fromtimestamp(t, timezone.utc).strftime("%Y-%m-%d")
        out[day] = float(c)
    return out


def compute(xau, rate):
    g24 = xau / OZ * rate
    row = {"xau_usd": round(xau, 2), "usd_egp": round(rate, 3)}
    for k in KARATS:
        row["k%d" % k] = round(g24 * k / 24.0, 2)
    row["pound21"] = round(g24 * 21 / 24.0 * 8, 2)   # جنيه الذهب = ٨ جرام عيار ٢١
    return row


def main():
    import urllib.parse  # noqa: F401  (مستخدم في yahoo)
    xau, xag, spot_at = spot()
    rate, rate_at = usd_egp()
    latest = compute(xau, rate)
    latest.update({
        "updated": spot_at,
        "rate_updated": rate_at,
        "xag_usd": round(xag, 3),
        "silver_g": round(xag / OZ * rate, 2),
        "source_spot": "gold-api.com",
        "source_rate": "open.er-api.com",
        "method": "سعر خام محسوب: (الأونصة ÷ 31.1034768) × الدولار × (العيار ÷ 24)",
    })
    with open(os.path.join(HERE, "latest.json"), "w", encoding="utf-8") as fh:
        json.dump(latest, fh, ensure_ascii=False, indent=1)

    gc = yahoo("GC=F")
    eg = yahoo("EGP=X")
    days = sorted(set(gc) & set(eg))[-90:]
    hist = []
    for d in days:
        row = compute(gc[d], eg[d])
        row["date"] = d
        hist.append(row)
    with open(os.path.join(HERE, "history.json"), "w", encoding="utf-8") as fh:
        json.dump({"source": "Yahoo Finance: GC=F + EGP=X (إغلاقات يومية)",
                   "method": "سعر خام محسوب", "rows": hist}, fh, ensure_ascii=False, indent=1)
    print("latest:", json.dumps({k: latest[k] for k in ("k24", "k21", "k18", "pound21", "silver_g", "usd_egp")}, ensure_ascii=False))
    print("history rows:", len(hist), "من", hist[0]["date"], "لـ", hist[-1]["date"])


if __name__ == "__main__":
    main()
