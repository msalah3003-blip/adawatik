#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يتأكد إن FAQPage في JSON-LD مطابق حرفيًا للأسئلة المرئية في نفس الصفحة.

القاعدة: أي رقم أو نص في JSON-LD لازم يكون منسوخ من نفس النص المرئي،
مش مكتوب بالإيد. الرقمين لو مصدرهم واحد مستحيل يختلفوا.

الاستخدام:
    python3 check-jsonld-faq.py [ملفات...]      # الافتراضي: كل *.html في الجذر
    python3 check-jsonld-faq.py --quiet
كود الخروج: 0 = كله مطابق · 1 = فيه اختلاف
"""
import glob
import html
import json
import re
import sys

DETAILS = re.compile(r'<details[^>]*>\s*<summary[^>]*>(.*?)</summary>\s*<p[^>]*>(.*?)</p>', re.S)
LDJSON = re.compile(r'<script type="application/ld\+json">(.*?)</script>', re.S)


def text(x):
    x = re.sub(r'<[^>]+>', '', x)
    x = html.unescape(x)
    return re.sub(r'\s+', ' ', x).strip()


def visible(pairs):
    return [(text(q), text(a)) for q, a in pairs]


def structured(src):
    out = []
    for block in LDJSON.findall(src):
        try:
            data = json.loads(block)
        except Exception:
            continue
        nodes = data.get('@graph') if isinstance(data, dict) else data
        if isinstance(nodes, dict):
            nodes = [nodes]
        for node in nodes or []:
            if isinstance(node, dict) and node.get('@type') == 'FAQPage':
                for item in node.get('mainEntity') or []:
                    q = text(str(item.get('name', '')))
                    a = text(str((item.get('acceptedAnswer') or {}).get('text', '')))
                    out.append((q, a))
    return out


def main(argv):
    quiet = '--quiet' in argv
    files = [a for a in argv if not a.startswith('--')] or sorted(glob.glob('*.html'))
    bad = 0
    checked = 0
    for f in files:
        try:
            src = open(f, encoding='utf-8', errors='surrogateescape').read()
        except OSError:
            continue
        vis = visible(DETAILS.findall(src))
        ld = structured(src)
        if not ld:
            continue
        checked += 1
        if vis != ld:
            bad += 1
            print('%s: FAQPage مختلف عن الأسئلة المرئية (%d مرئي · %d في JSON-LD)' % (f, len(vis), len(ld)))
            only_vis = [q for q, _ in vis if (q, dict(vis).get(q)) not in ld]
            only_ld = [q for q, _ in ld if (q, dict(ld).get(q)) not in vis]
            for q in only_vis[:5]:
                print('   مرئي بس: %s' % q[:80])
            for q in only_ld[:5]:
                print('   JSON-LD بس: %s' % q[:80])
    if not quiet:
        print('check-jsonld-faq: %d صفحة فيها FAQPage · %d فيها اختلاف' % (checked, bad))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
