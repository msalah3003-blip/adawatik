#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""مولّد صفحات الذهب والفضة.

كل رقم في الصفحة بيتحسب في المتصفح من latest.json/history.json (اللي بيجيبهم
build_data.py) + سعر الأونصة اللحظي من gold-api. الصفحة نفسها مفيهاش رقم ثابت،
عشان مفيش رقم قديم بيتعرض على حد.

التشغيل: python3 gold/build.py
"""
import json
import os

HOST = "https://msalah3003-blip.github.io/adawatik"
BASE = HOST + "/gold/"
BUILT = "30 ديسمبر 2026"

KARATS = [
    ("24", "٢٤", "الذهب الخالص، ونسبة الذهب فيه 999.9"),
    ("22", "٢٢", "نسبة الذهب 916.6، شائع في الخليج"),
    ("21", "٢١", "الأكثر تداولًا في مصر، ونسبة الذهب ٨٧٥"),
    ("18", "١٨", "نسبة الذهب ٧٥٠، شائع في المشغولات الإيطالي"),
    ("14", "١٤", "نسبة الذهب ٥٨٣، الأرخص والأنشف في الاستعمال"),
]

FAQ_SHARED = [
    ("السعر ده سعر السوق؟",
     "لأ. الرقم اللي فوق اسمه «سعر خام محسوب»: بيتحسب من سعر أونصة الذهب العالمي ومن سعر الدولار مقابل الجنيه، وبعدها بيتقسم على 31.1034768 (عدد جرامات الأونصة) ويتضرب في نسبة العيار. سعر المحل بيزيد عليه مصنعية ودمغة وهامش التاجر، وبيختلف من محل لتاني."),
    ("السعر بيتحدّث إمتى؟",
     "سعر الأونصة العالمي بيتحدّث كل ما تفتح الصفحة من gold-api، وسعر الدولار بيتحدّث مرة في اليوم من open.er-api. وقت آخر قراءة مكتوب تحت الرقم مباشرة، ولو النت قطع بيفضل آخر رقم متحسوب مع وقته."),
]

HEAD = """<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="theme-color" content="#0f766e">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Crect width='64' height='64' rx='14' fill='%230f766e'/%3E%3Ctext x='32' y='44' font-size='34' text-anchor='middle' fill='%23fff' font-family='sans-serif'%3E%D8%A3%3C/text%3E%3C/svg%3E">
<link rel="canonical" href="{url}">
<link rel="stylesheet" href="/adawatik/gold/gd.css">
<script type="application/ld+json">{ld}</script>
</head>
<body>
<header class="top"><div class="wrap">
  <a class="brand" href="/adawatik/">أدوات<span>ك</span></a>
  <nav class="main">
    <a href="/adawatik/gold/">الذهب</a>
    <a href="/adawatik/weather/">الطقس</a>
    <a href="/adawatik/">كل الأدوات</a>
    <a href="/adawatik/about.html">عن الموقع</a>
  </nav>
</div></header>
"""

FOOT = """<footer class="site"><div class="wrap">
  <span>أدواتك — خدمات عربية مجانية.</span>
  <a href="/adawatik/gold/">الذهب والفضة</a>
  <a href="/adawatik/gold/history.html">السجل</a>
  <a href="/adawatik/">كل الأدوات</a>
  <a href="/adawatik/privacy.html">الخصوصية</a>
</div></footer>
<script src="/adawatik/gold/gd.js" defer></script>
</body>
</html>
"""


def ld_page(name, url, desc, faq):
    return json.dumps({"@context": "https://schema.org", "@graph": [
        {"@type": "WebApplication", "name": name, "url": url,
         "applicationCategory": "FinanceApplication", "operatingSystem": "Any",
         "inLanguage": "ar", "dateModified": "2026-12-30",
         "offers": {"@type": "Offer", "price": "0", "priceCurrency": "EGP"},
         "description": desc,
         "isPartOf": {"@type": "WebSite", "name": "أدواتك", "url": HOST + "/"}},
        {"@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "أدواتك", "item": HOST + "/"},
            {"@type": "ListItem", "position": 2, "name": "الذهب والفضة", "item": BASE},
            {"@type": "ListItem", "position": 3, "name": name, "item": url}]},
    ]}, ensure_ascii=False)


def faq_html(items):
    return "".join("<details><summary>%s</summary><p>%s</p></details>" % (q, a) for q, a in items)


def karat_links(active):
    out = ['<a href="%s"%s>عيار ٢٤</a>' % ("index.html", ""),
           ]
    links = [("index.html", "كل العيارات"), ("24.html", "عيار ٢٤"), ("22.html", "عيار ٢٢"),
             ("21.html", "عيار ٢١"), ("18.html", "عيار ١٨"), ("14.html", "عيار ١٤"),
             ("pound.html", "الجنيه الذهب"), ("silver.html", "الفضة"), ("history.html", "السجل")]
    return '<div class="karat-links">' + "".join(
        '<a href="%s"%s>%s</a>' % (h, ' class="on"' if h == active else "", t) for h, t in links) + "</div>"


def hero(big_key, unit, extra_grid=True):
    g = ''
    if extra_grid:
        g = ('<div class="gd-sub-h">العيارات (ج.م للجرام)</div><div class="gd-grid">'
             '<div>عيار ٢٤<b><span data-g="k24">—</span></b></div>'
             '<div>عيار ٢١<b><span data-g="k21">—</span></b></div>'
             '<div>عيار ١٨<b><span data-g="k18">—</span></b></div>'
             '</div>'
             '<div class="gd-sub-h">بيانات السوق</div><div class="gd-grid">'
             '<div>الجنيه الذهب (٨ جم عيار ٢١)<b><span data-g="pound21">—</span> ج.م</b></div>'
             '<div>الأونصة عالميًا<b><span data-g="xau_usd">—</span> $</b></div>'
             '<div>الدولار<b><span data-g="usd_egp">—</span> ج.م</b></div>'
             '</div>')
    return ('<div class="gd-hero"><div class="gd-big"><span data-g="%s">—</span> <small>%s</small></div>'
            '<div class="gd-sub"><b style="color:#8a6d1f">سعر خام محسوب — مش سعر محل</b> · آخر قراءة: <span data-stamp dir="ltr">—</span></div>'
            '<div data-diff="%s" class="gd-chg flat">—</div>%s</div>' % (big_key, unit, big_key, g))


METHOD = ('<div class="gd-note"><b>الرقم ده سعر خام محسوب، مش سعر سوق.</b> '
          'طريقة الحساب: (سعر أونصة الذهب بالدولار ÷ 31.1034768) × سعر الدولار مقابل الجنيه × (العيار ÷ ٢٤). '
          'المصنعية والدمغة وهامش التاجر مش داخلين في الرقم، وبيتضافوا في المحل وبيختلفوا من تاجر لتاني. '
          'الأرقام التاريخية من إغلاقات يومية (Yahoo: GC=F و EGP=X) وبتتحسب بنفس الطريقة.</div>')


def calc_box(karat):
    return ('<div class="gd-calc" id="gd-calc" data-k="%s"><b>احسب مصنعية الذهب</b>'
            '<p style="font-size:14.5px;color:#5d6672;margin:6px 0 12px">اكتب نسبة المصنعية اللي التاجر قالها، أو مبلغ ثابت لكل جرام، وهتشوف الإجمالي للجرام الواحد فوق السعر الخام.</p>'
            '<div class="row"><div><label for="gd-pct">المصنعية ٪ من الخام</label><input id="gd-pct" type="number" min="0" max="100" step="0.5" placeholder="مثلاً 8"></div>'
            '<div><label for="gd-eg">أو مبلغ ثابت للجرام (ج.م)</label><input id="gd-eg" type="number" min="0" step="5" placeholder="مثلاً 150"></div></div>'
            '<div class="gd-out" id="gd-out">بنحمّل السعر…</div></div>' % karat)


def page(slug, title, desc, name, body, faq):
    url = BASE + (slug if slug != "index" else "")
    ld = ld_page(name, url, desc, faq)
    return (HEAD.format(title=title, desc=desc, url=url, ld=ld)
            + '<main><div class="wrap">' + body + faq_html(faq)
            + '<div class="gd-src">المصادر: سعر الأونصة والفضة اللحظي من <a href="https://gold-api.com/" target="_blank" rel="noopener">gold-api.com</a> · '
              'سعر الدولار من <a href="https://open.er-api.com/" target="_blank" rel="noopener">open.er-api.com</a> (تحديث يومي) · '
              'السجل اليومي من <a href="https://finance.yahoo.com/quote/GC=F/" target="_blank" rel="noopener">Yahoo Finance</a>. '
              '· الصفحة اتبنت: ' + BUILT + ' · مفيش رقم متخزن عندنا ومفيش تسجيل.</div>'
            + '<div class="related"><b>كمان:</b><ul>'
              '<li><a href="/adawatik/gold/">سعر كل العيارات والفضة</a></li>'
              '<li><a href="/adawatik/gold/history.html">سجل الأسعار اليومية</a></li>'
              '<li><a href="/adawatik/gold.html">حاسبة سعر الذهب بالجرام</a> (الحاسبة القديمة)</li>'
              '<li><a href="/adawatik/currency.html">محوّل العملات</a></li></ul></div>'
            + '</div></main>' + FOOT)


def index_page():
    body = """<p class="crumbs"><a href="/adawatik/">أدواتك</a> / الذهب والفضة</p>
<h1>سعر الذهب والفضة النهاردة في مصر</h1>
<p class="lead">سعر الجرام لكل عيار، والجنيه الذهب، والأونصة عالميًا، والدولار مقابل الجنيه. كل رقم اسمه «سعر خام محسوب» وطريقته مكتوبة، والمصنعية بتتضاف في المحل.</p>
<div class="gd-hero"><div class="gd-big"><span data-g="k21">—</span> <small>ج.م · جرام عيار ٢١</small></div>
<div class="gd-sub"><b style="color:#8a6d1f">سعر خام محسوب — مش سعر محل</b> · آخر قراءة: <span data-stamp dir="ltr">—</span></div>
<div data-diff="k21" class="gd-chg flat">—</div>
<div class="gd-sub-h">العيارات (ج.م للجرام) — كل رقم ليه صفحة</div>
<div class="gd-grid">
<div>عيار ٢١ (زي الرقم الكبير فوق)<b><span data-g="k21">—</span></b></div>
<div>عيار ٢٤<b><span data-g="k24">—</span></b></div>
<div>عيار ٢٢<b><span data-g="k22">—</span></b></div>
<div>عيار ١٨<b><span data-g="k18">—</span></b></div>
<div>عيار ١٤<b><span data-g="k14">—</span></b></div>
</div>
<div class="gd-sub-h">بيانات السوق</div>
<div class="gd-grid">
<div>الجنيه الذهب (٨ جم عيار ٢١)<b><span data-g="pound21">—</span> ج.م</b></div>
<div>الأونصة عالمياً<b><span data-g="xau_usd">—</span> $</b></div>
<div>أونصة الفضة<b><span data-g="xag_usd">—</span> $</b></div>
<div>جرام الفضة<b><span data-g="silver_g">—</span> ج.م</b></div>
<div>الدولار<b><span data-g="usd_egp">—</span> ج.م</b></div>
</div></div>
""" + METHOD + karat_links("index.html") + """
<h2>سعر كل عيار في صفحة</h2>
<ul>
<li><a href="24.html">سعر جرام الذهب عيار ٢٤</a> — الذهب الخالص</li>
<li><a href="22.html">سعر جرام الذهب عيار ٢٢</a></li>
<li><a href="21.html">سعر جرام الذهب عيار ٢١</a> — الأكثر تداولًا في مصر</li>
<li><a href="18.html">سعر جرام الذهب عيار ١٨</a></li>
<li><a href="14.html">سعر جرام الذهب عيار ١٤</a></li>
<li><a href="pound.html">سعر الجنيه الذهب</a> — ٨ جرام عيار ٢١</li>
<li><a href="silver.html">سعر الفضة</a></li>
<li><a href="history.html">سجل الأسعار اليومية</a></li>
</ul>
<h2>أسئلة شائعة</h2>
"""
    faq = [
        ("إزاي بنحسب سعر الجرام؟",
         "سعر الجرام = (سعر أونصة الذهب بالدولار ÷ 31.1034768) × سعر الدولار مقابل الجنيه × (العيار ÷ ٢٤). الأونصة فيها 31.1034768 جرام، والقسمة على ٢٤ بتطلع سعر الجرام الخالص، والضرب في نسبة العيار بيدي سعر جرام العيار اللي انت عايزه."),
        ("ليه سعر عيار ٢١ مش تلات أرباع سعر عيار ٢٤ بالظبط؟",
         "سعر الخام بيتحسب بالنسبة بالظبط: ٢١ ÷ ٢٤ = 0.875. لكن اللي بتلاقيه في المحل مش بيتحسب بالنسبة بس، لأن المصنعية والدمغة بتتضاف مبلغ أو نسبة على الجرام، وده بيفرق أكتر في العيارات الأقل. عشان كده بنعرض الخام لوحده."),
        ("أشتري عيار ٢١ ولا ٢٤ للاستثمار؟",
         "عيار ٢٤ أقرب لسعر الخام، فالفارق بين سعر الشراء وسعر البيع بيكون أقل. عيار ٢١ أنشف وأصلح للاستعمال اليومي، لكن المصنعية اللي بتدفعها مش بترجع في البيع. القرار بيعتمد على انت بتشتري للاستعمال ولا للاحتفاظ."),
    ]
    return page("index", "سعر الذهب والفضة النهاردة في مصر — كل العيارات · أدواتك",
                "سعر جرام الذهب النهاردة في مصر لكل عيار (٢٤ و٢٢ و٢١ و١٨ و١٤)، والجنيه الذهب، والأونصة عالميًا، والفضة، والدولار. سعر خام محسوب بطريقته المكتوبة، مع سجل يومي.",
                "سعر الذهب والفضة النهاردة", body, faq)


def karat_page(code, code_ar, note):
    title = "سعر جرام الذهب عيار %s النهاردة في مصر · أدواتك" % code_ar
    desc = ("سعر جرام الذهب عيار %s النهاردة في مصر: سعر خام محسوب من سعر الأونصة العالمي وسعر الدولار، "
            "مع طريقة الحساب وحاسبة مصنعية وسجل يومي. مش سعر محل." % code_ar)
    body = ('<p class="crumbs"><a href="/adawatik/">أدواتك</a> / <a href="/adawatik/gold/">الذهب</a> / عيار %s</p>'
            '<h1>سعر جرام الذهب عيار %s النهاردة</h1>'
            '<p class="lead">عيار %s: %s. الرقم تحت سعر خام محسوب، والمصنعية بتتضاف في المحل.</p>'
            % (code_ar, code_ar, code_ar, note))
    body += hero("k" + code, "ج.م · جرام عيار " + code_ar)
    body += METHOD
    body += karat_links(code + ".html")
    body += calc_box(code)
    faq = [
        ("إزاي أحسب مصنعية الذهب؟",
         "المصنعية بتتحسب بطريقتين: نسبة من سعر الجرام الخام (مثلاً ٨٪) أو مبلغ ثابت لكل جرام. الحاسبة فوق بتجمع الاتنين على السعر الخام وتقولك الإجمالي للجرام وللقطعة لما تعرف وزنها. "
         "خد بالك إن المصنعية مش بترجع كلها في البيع، لأن التاجر بيشتري منك بسعر الخام أو أقل."),
        ("سعر عيار %s بيتحسب إزاي؟" % code_ar,
         "بنحسب جرام ٢٤ الأول: (سعر الأونصة ÷ 31.1034768) × سعر الدولار. وبعدها بنضرب في %s ÷ ٢٤. الناتج هو الرقم اللي فوق، "
         "وبيتحدّث مع كل فتحة للصفحة من سعر الأونصة اللحظي." % code_ar),
    ] + FAQ_SHARED
    return page(code + ".html", title, desc, "سعر جرام الذهب عيار " + code_ar, body, faq)


def pound_page():
    body = ('<p class="crumbs"><a href="/adawatik/">أدواتك</a> / <a href="/adawatik/gold/">الذهب</a> / الجنيه الذهب</p>'
            '<h1>سعر الجنيه الذهب النهاردة</h1>'
            '<p class="lead">الجنيه الذهب في مصر وزنه ٨ جرام من عيار ٢١. الرقم تحت سعر خام محسوب للوزن ده، من غير مصنعية.</p>')
    body += hero("pound21", "ج.م · الجنيه الذهب (٨ جم عيار ٢١)")
    body += METHOD + karat_links("pound.html")
    faq = [
        ("الجنيه الذهب كام جرام وعيار كام؟",
         "الجنيه الذهب المصري وزنه ٨ جرام من عيار ٢١، يعني فيه ٧ جرام ذهب خالص تقريبًا. النص جنيه ٤ جرام، والربع جنيه ٢ جرام، وكلهم بنفس العيار."),
        ("ليه سعر الجنيه مش ٨ × سعر الجرام بالظبط؟",
         "لأن المصنعية والدمغة بتتضاف على الجنيه كقطعة، مش على الجرام. سعر الخام اللي فوق هو ٨ × سعر جرام ٢١، واللي بتدفعه في المحل بيزيد عليه مصنعية الجنيه، وبتختلف من تاجر لتاني ومن حالة القطعة (جديد أو مستعمل)."),
    ] + FAQ_SHARED
    return page("pound.html", "سعر الجنيه الذهب النهاردة في مصر (٨ جرام عيار ٢١) · أدواتك",
                "سعر الجنيه الذهب النهاردة في مصر: ٨ جرام عيار ٢١ بسعر خام محسوب من الأونصة العالمية والدولار، مع طريقة الحساب والمصنعية.",
                "سعر الجنيه الذهب", body, faq)


def silver_page():
    body = ('<p class="crumbs"><a href="/adawatik/">أدواتك</a> / <a href="/adawatik/gold/">الذهب</a> / الفضة</p>'
            '<h1>سعر الفضة النهاردة في مصر</h1>'
            '<p class="lead">سعر جرام الفضة الخام محسوب من أونصة الفضة العالمية وسعر الدولار. المصنعية بتتضاف في المحل.</p>'
            '<div class="gd-hero"><div class="gd-big"><span data-g="silver_g">—</span> <small>ج.م · جرام فضة خام</small></div>'
            '<div class="gd-sub"><b style="color:#8a6d1f">سعر خام محسوب — مش سعر محل</b> · آخر قراءة: <span data-stamp dir="ltr">—</span></div>'
            '<div class="gd-grid"><div>أونصة الفضة عالميًا<b><span data-g="xag_usd">—</span> $</b></div>'
            '<div>الدولار<b><span data-g="usd_egp">—</span> ج.م</b></div>'
            '<div>جرام الذهب عيار ٢١<b><span data-g="k21">—</span> ج.م</b></div></div></div>')
    body += METHOD + karat_links("silver.html")
    faq = [
        ("الفضة عيار ٩٢٥ معناها إيه؟",
         "معناها إن القطعة فيها 92.5٪ فضة و٧٫٥٪ نحاس أو معدن تاني بيزوّد صلابتها. عيار ٩٩٩ فضة خالصة وأنعم، وعيار ٩٢٥ هو الأكثر استخدامًا في المشغولات اليومية."),
        ("ليه سعر الفضة أرخص من الذهب بالشكل ده؟",
         "لأن الفضة معدن صناعي أكتر من الذهب، وسعرها بيتأثر بالطلب الصناعي والتخزين، وبيعتها بالسوق أكبر. الفرق في السعر مش معناه فرق في القيمة النسبية، بس الفضة بتتحرك أسرع وأعنف من الذهب في الاتجاهين."),
    ] + FAQ_SHARED
    return page("silver.html", "سعر الفضة النهاردة في مصر — الجرام والأونصة · أدواتك",
                "سعر جرام الفضة النهاردة في مصر وأونصة الفضة عالميًا، محسوب من السعر العالمي وسعر الدولار، مع شرح العيارات والمصنعية.",
                "سعر الفضة", body, faq)


def history_page():
    body = ('<p class="crumbs"><a href="/adawatik/">أدواتك</a> / <a href="/adawatik/gold/">الذهب</a> / السجل</p>'
            '<h1>سجل أسعار الذهب اليومية</h1>'
            '<p class="lead">إغلاق كل يوم من آخر ٩٠ يوم: سعر جرام ٢٤ و٢١ و١٨، والجنيه الذهب، والدولار. كل رقم محسوب بنفس طريقة الصفحة الرئيسية، والمصدر إغلاقات يومية من Yahoo Finance.</p>'
            '<div id="gd-hist" data-limit="30"><p class="gd-load">بنحمّل السجل…</p></div>'
            '<button type="button" class="karat-links" id="gd-more" style="background:none;border:0;padding:0;cursor:pointer"><span style="background:#fff;border:1px solid #e3e5df;border-radius:10px;padding:7px 12px;font-weight:700;display:inline-block">اعرض الـ٩٠ يوم كلهم</span></button>')
    body += METHOD + karat_links("history.html")
    faq = [
        ("الأرقام التاريخية دي من فين؟",
         "من إغلاقات يومية لسعر أونصة الذهب (GC=F) وسعر الدولار مقابل الجنيه (EGP=X) على Yahoo Finance، وبنحسبها بنفس معادلة الصفحة: (الأونصة ÷ 31.1034768) × الدولار × (العيار ÷ ٢٤). مفيش رقم في السجل مكتوب بإيدنا."),
        ("ليه فيه أيام ناقصة في السجل؟",
         "السجل بياخد أيام التداول اللي فيها إغلاق للاثنين مع بعض. لما السوق بيقفل أو مفيش إغلاق للدولار، اليوم ما بيتسجلش، وبنفضّل نسيب خانة فاضية على ما نحط رقم مش من مصدره."),
    ]
    return page("history.html", "سجل أسعار الذهب اليومية في مصر — ٩٠ يوم · أدواتك",
                "سجل يومي لسعر جرام الذهب في مصر (٢٤ و٢١ و١٨) والجنيه الذهب والدولار، ٩٠ يوم، محسوب من إغلاقات عالمية بمصدرها.",
                "سجل أسعار الذهب", body, faq)


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    pages = {"index.html": index_page(), "pound.html": pound_page(),
             "silver.html": silver_page(), "history.html": history_page()}
    for code, code_ar, note in KARATS:
        pages[code + ".html"] = karat_page(code, code_ar, note)
    for name, html in pages.items():
        with open(os.path.join(here, name), "w", encoding="utf-8") as fh:
            fh.write(html)
    print("كتبت %d صفحة" % len(pages))


if __name__ == "__main__":
    main()
