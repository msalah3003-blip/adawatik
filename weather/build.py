#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""مولّد صفحات الطقس — بيبني cities.json وindex.html وصفحة لكل محافظة.

بيانات الإحداثيات من Open-Meteo Geocoding API (بحث بالاسم الإنجليزي، أول نتيجة
PPLA في مصر)، ما عدا الخارجة وأسيوط اللي الـgeocoding رجّع لهم مطار/قناطر بس،
فالإحداثيات مكتوبة يدوي لمركز المدينة.

التشغيل: python3 weather/build.py   (من جذر الريبو)
"""
import json
import os

HOST = "https://msalah3003-blip.github.io/adawatik"
BASE = HOST + "/weather/"
BUILT = "30 ديسمبر 2026"
SRC = "Open-Meteo"

# slug, الاسم, المحافظة, lat, lon, نوع المنطقة
CITIES = [
    ("cairo", "القاهرة", "القاهرة", 30.0626, 31.2497, "delta"),
    ("giza", "الجيزة", "الجيزة", 30.0094, 31.2086, "delta"),
    ("alexandria", "الإسكندرية", "الإسكندرية", 31.2018, 29.9158, "coastal"),
    ("mansoura", "المنصورة", "الدقهلية", 31.0364, 31.3807, "delta"),
    ("hurghada", "الغردقة", "البحر الأحمر", 27.2574, 33.8129, "desert"),
    ("damanhur", "دمنهور", "البحيرة", 31.0341, 30.4682, "delta"),
    ("fayoum", "الفيوم", "الفيوم", 29.3100, 30.8418, "upper"),
    ("tanta", "طنطا", "الغربية", 30.7885, 31.0019, "delta"),
    ("ismailia", "الإسماعيلية", "الإسماعيلية", 30.6043, 32.2722, "delta"),
    ("shebin-el-kom", "شبين الكوم", "المنوفية", 30.5526, 31.0090, "delta"),
    ("minya", "المنيا", "المنيا", 28.0919, 30.7581, "upper"),
    ("banha", "بنها", "القليوبية", 30.4598, 31.1842, "delta"),
    ("kharga", "الخارجة", "الوادي الجديد", 25.4390, 30.5586, "desert"),
    ("zagazig", "الزقازيق", "الشرقية", 30.5877, 31.5020, "delta"),
    ("sohag", "سوهاج", "سوهاج", 26.5570, 31.6948, "upper"),
    ("sharm-el-sheikh", "شرم الشيخ", "جنوب سيناء", 27.9158, 34.3299, "desert"),
    ("kafr-el-sheikh", "كفر الشيخ", "كفر الشيخ", 31.1117, 30.9399, "coastal"),
    ("marsa-matruh", "مرسى مطروح", "مطروح", 31.3529, 27.2372, "coastal"),
    ("luxor", "الأقصر", "الأقصر", 25.6989, 32.6421, "upper"),
    ("qena", "قنا", "قنا", 26.1642, 32.7267, "upper"),
    ("arish", "العريش", "شمال سيناء", 31.1316, 33.7984, "coastal"),
    ("port-said", "بورسعيد", "بورسعيد", 31.2653, 32.3019, "coastal"),
    ("suez", "السويس", "السويس", 29.9737, 32.5263, "coastal"),
    ("aswan", "أسوان", "أسوان", 24.0908, 32.8994, "upper"),
    ("damietta", "دمياط", "دمياط", 31.4165, 31.8133, "coastal"),
    ("asyut", "أسيوط", "أسيوط", 27.1809, 31.1837, "upper"),
    ("beni-suef", "بني سويف", "بني سويف", 29.0744, 31.0979, "upper"),
]

# سطر وصف جغرافي قصير لكل مدينة (مش أرقام، وصف موقع بس)
NOTES = {
    "cairo": "القاهرة جوّه الدلتا وقريبة من نهاية الوادي، فالجو فيها جاف معظم السنة والغبار بيزيد لما الريح تنشط من الصحرا.",
    "giza": "الجيزة على الضفة الغربية للنيل وبتمتد ناحية الصحرا، فالجو فيها أقرب للجو الصحراوي من القاهرة نفسها في الشهور الجافة.",
    "alexandria": "الإسكندرية على ساحل البحر المتوسط، والنسيم البحري هو اللي بيحكم جوها: رطوبة أعلى وصيف أقل حرارة من الداخل.",
    "mansoura": "المنصورة في قلب الدلتا على فرع دمياط، والجو فيها بين الدلتا الزراعي والساحل: رطوبة معتدلة ورياح شمالية أغلب السنة.",
    "hurghada": "الغردقة على البحر الأحمر وفي نفس الوقت على حافة الصحرا الشرقية، فالجو جاف وصافي والريح أغلبها من الصحرا.",
    "damanhur": "دمنهور في غرب الدلتا قريب من البحيرات والساحل، فالجو فيها رطب نسبيًا والبخار بيقلل فرق الحرارة بين النهار والليل.",
    "fayoum": "الفيوم منخفض جوه الصحرا الغربية وبيتغذى من بحيرة قارون، فالجو جاف والنهار حر والصيف أطول من الدلتا.",
    "tanta": "طنطا في وسط الدلتا، والجو فيها معتدل ورطب نسبيًا في الشتا، والرياح الشمالية بتوصلها أقل حرارة من الصعيد.",
    "ismailia": "الإسماعيلية على قناة السويس بين الدلتا والصحرا، فالجو فيها بين الاتنين: رطوبة أعلى من الصعيد وهوا أدفى من الساحل.",
    "shebin-el-kom": "شبين الكوم في وسط الدلتا الزراعية، والجو فيها معتدل مع رطوبة ملحوظة في الصيف ورياح شمالية أغلب السنة.",
    "minya": "المنيا في شمال الصعيد، والجو فيها جاف والسماء صافية أكتر من الدلتا، ففرق الحرارة بين النهار والليل أكبر.",
    "banha": "بنها عند مدخل الدلتا على النيل، والجو فيها قريب من جو القاهرة مع رطوبة أعلى شوية لقربها من الأراضي الزراعية.",
    "kharga": "الخارجة في قلب الصحرا الغربية: أمطار شبه معدومة ورطوبة منخفضة وفرق كبير بين النهار والليل، والغبار وارد لما الريح تنشط.",
    "zagazig": "الزقازيق في شرق الدلتا، والجو فيها معتدل ورطب في الصيف، والرياح الشمالية بتخفف الحرارة نهارًا.",
    "sohag": "سوهاج في وسط الصعيد على النيل، والجو جاف وصافي، والصيف فيها طويل وحرارته أعلى من الدلتا.",
    "sharm-el-sheikh": "شرم الشيخ على رأس خليج العقبة، والجو فيها جاف وصافي طول السنة تقريبًا، والبحر بيلطّف الحرارة نهارًا.",
    "kafr-el-sheikh": "كفر الشيخ قريبة من الساحل الشمالي والبحيرات، فالجو فيها رطب والنسيم البحري بيوصلها في الصيف.",
    "marsa-matruh": "مرسى مطروح على الساحل الشمالي الغربي، والنسيم البحري هو العامل الأساسي في جوها: رطوبة عالية وصيف معتدل.",
    "luxor": "الأقصر في جنوب الصعيد، وأشد المحافظات حرارة في الصيف، والجو جاف جدًا والفرق بين النهار والليل كبير.",
    "qena": "قنا في جنوب الصعيد على النيل، والجو جاف وصافي، والحرارة بتزيد كل ما نزلنا ناحية الجنوب.",
    "arish": "العريش على ساحل شمال سيناء، والجو فيها بين البحر والصحرا: رطوبة ساحلية وهوا صحراوي في نفس الوقت.",
    "port-said": "بورسعيد على مدخل قناة السويس، والجو فيها ساحلي رطب والنسيم البحري بيخفف حرارة الصيف.",
    "suez": "السويس على رأس الخليج، والجو فيها بين البحر والصحرا، والرطوبة بتزيد في الصيف مع رياح الخليج.",
    "aswan": "أسوان في أقصى الجنوب، وأجف وأحر محافظات مصر، والأمطار فيها نادرة جدًا والنهار مشمس طول السنة تقريبًا.",
    "damietta": "دمياط على مصب فرع النيل في البحر المتوسط، فالجو ساحلي رطب والصيف معتدل مقارنة بالداخل.",
    "asyut": "أسيوط في وسط الصعيد، والجو جاف وصافي والفرق بين حرارة النهار والليل واضح، والصيف طويل.",
    "beni-suef": "بني سويف على حدود الصعيد مع الدلتا، فالجو فيها بين الاتنين: أقل رطوبة من الدلتا وأقل حرارة من الجنوب.",
}

FAQ = {
    "coastal": [
        ("ليه الرطوبة في {ar} أعلى من المدن الداخلية؟",
         "{ar} على البحر، والهوا اللي بييجي من ناحية البحر محمّل ببخار ميه، فبتطلع نسبة الرطوبة أعلى من مدن الداخل. البخار ده بيخلي الإحساس بالحرارة أعلى في الصيف وأقل في الشتا، وعشان كده بنعرض جنب الحرارة رقم «حاسس بـ» اللي بيحسب الرطوبة والريح مع بعض."),
        ("إيه أفضل وقت تخرج فيه من البيت في {ar} في الصيف؟",
         "الفترة من بعد الفجر لحد قبل الظهر، وبعد المغرب. في الساحل الرطوبة بتزيد بعد العصر والنسيم بيضعف، فالإحساس بيبقى أثقل، والفرق بين النهار والليل مش كبير زي الصعيد."),
    ],
    "delta": [
        ("ليه فرق الحرارة بين النهار والليل في {ar} أقل من الصعيد؟",
         "الدلتا قريبة من البحر ومن مساحات زراعية بيرشح منها بخار ميه، والبخار ده بيقلل سرعة فقدان الحرارة بعد الغروب، فالليل بيبقى أدفى من الصعيد. الصعيد هواه جاف وسماه صافية أكتر، فالحرارة بتتسرب منه أسرع."),
        ("إمتى توقعات {ar} بتتحدّث؟",
         "كل ما تفتح الصفحة بتقرا أحدث نسخة من {src}، والتحديث عند المصدر كل ١٥ دقيقة للحالة الحالية وكل ساعة للتوقعات. الأرقام اللي بتشوفها بتوقيت القاهرة، ووقت القراءة عند المصدر مكتوب تحت الجدول."),
    ],
    "upper": [
        ("ليه الليل في {ar} بيبرد بسرعة بعد الغروب؟",
         "الهوا في الصعيد جاف والسماء صافية، والحرارة بتتسرب للأعلى بسرعة بعد الغروب بدل ما تتحبس في بخار الميه، فبتحس بفرق كبير بين النهار والليل. نفس السبب بيخلي الصيف أشد: الشمس بتسخّن الأرض الجافة بسرعة."),
        ("إمتى توقعات {ar} بتتحدّث؟",
         "كل ما تفتح الصفحة بتقرا أحدث نسخة من {src}، والتحديث عند المصدر كل ١٥ دقيقة للحالة الحالية وكل ساعة للتوقعات. الأرقام اللي بتشوفها بتوقيت القاهرة، ووقت القراءة عند المصدر مكتوب تحت الجدول."),
    ],
    "desert": [
        ("ليه الجو في {ar} جاف مع إنها على البحر؟",
         "الريح في المنطقة دي بتيجي من الصحرا في معظم شهور السنة، والهوا الجاف ده بيخلي الرطوبة منخفضة والسماء صافية، فالشمس قوية والفرق بين النهار والليل كبير. البحر بيلطّف الحرارة على الشريط الساحلي الضيق بس."),
        ("إمتى توقعات {ar} بتتحدّث؟",
         "كل ما تفتح الصفحة بتقرا أحدث نسخة من {src}، والتحديث عند المصدر كل ١٥ دقيقة للحالة الحالية وكل ساعة للتوقعات. الأرقام اللي بتشوفها بتوقيت القاهرة، ووقت القراءة عند المصدر مكتوب تحت الجدول."),
    ],
}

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
<link rel="stylesheet" href="/adawatik/weather/wx.css">
<script type="application/ld+json">{ld}</script>
</head>
<body>
<header class="top"><div class="wrap">
  <a class="brand" href="/adawatik/">أدوات<span>ك</span></a>
  <nav class="main">
    <a href="/adawatik/weather/">الطقس</a>
    <a href="/adawatik/">كل الأدوات</a>
    <a href="https://msalah3003-blip.github.io/prayer-times/">مواقيت الصلاة</a>
    <a href="/adawatik/about.html">عن الموقع</a>
  </nav>
</div></header>
"""

FOOT = """<footer class="site"><div class="wrap">
  <span>أدواتك — خدمات عربية مجانية.</span>
  <a href="/adawatik/">كل الأدوات</a>
  <a href="/adawatik/weather/">الطقس</a>
  <a href="https://msalah3003-blip.github.io/prayer-times/">مواقيت الصلاة</a>
  <a href="/adawatik/privacy.html">الخصوصية</a>
</div></footer>
<script src="/adawatik/weather/wx.js" defer></script>
</body>
</html>
"""


def ld_webapp(name, url, desc):
    return json.dumps({
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "WebApplication", "name": name, "url": url,
             "applicationCategory": "UtilitiesApplication", "operatingSystem": "Any",
             "inLanguage": "ar", "dateModified": "2026-12-30",
             "offers": {"@type": "Offer", "price": "0", "priceCurrency": "EGP"},
             "description": desc,
             "isPartOf": {"@type": "WebSite", "name": "أدواتك", "url": HOST + "/"}},
            {"@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "أدواتك", "item": HOST + "/"},
                {"@type": "ListItem", "position": 2, "name": "الطقس", "item": BASE},
                {"@type": "ListItem", "position": 3, "name": name, "item": url},
            ]},
        ]
    }, ensure_ascii=False)


def ld_faq(items):
    return {"@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
        for q, a in items]}


def city_page(slug, ar, gov, lat, lon, region):
    url = BASE + slug + ".html"
    title = "الطقس في %s النهاردة و٧ أيام — حرارة وأمطار · أدواتك" % ar
    desc = ("حالة الطقس في %s دلوقتي: الحرارة والإحساس والرطوبة والريح وفرصة الأمطار، والساعات الجاية، "
            "وتوقعات ٧ أيام. الأرقام من %s وبتتحدّث كل ما تفتح الصفحة." % (ar, SRC))
    faq = [(q.format(ar=ar, src=SRC), a.format(ar=ar, src=SRC)) for q, a in FAQ[region]]
    ld = ld_webapp("الطقس في " + ar, url, desc)
    # نحط الـFAQ جوّه نفس الـgraph
    ld_obj = json.loads(ld)
    ld_obj["@graph"].append(ld_faq(faq))
    ld = json.dumps(ld_obj, ensure_ascii=False)

    faq_html = "".join(
        "<details><summary>%s</summary><p>%s</p></details>" % (q, a) for q, a in faq)

    body = """<main><div class="wrap">
<p class="crumbs"><a href="/adawatik/">أدواتك</a> / <a href="/adawatik/weather/">الطقس</a> / {ar}</p>
<h1>الطقس في {ar} النهاردة و٧ أيام</h1>
<p class="lead">حالة الجو في {ar} دلوقتي، والساعات الجاية، وتوقعات الأسبوع. {note}</p>

<div id="wx" data-lat="{lat}" data-lon="{lon}" data-slug="{slug}">
  <div class="wx-card wx-load">بنحمّل أحدث قراءة من {src}…</div>
</div>
<noscript><div class="wx-card">الصفحة بتحتاج JavaScript عشان تقرا التوقعات من {src}. لو المتصفح مقفول، افتح <a href="https://open-meteo.com/">المصدر</a> مباشرة.</div></noscript>

<h2>أسئلة شائعة</h2>
{faq}

<div class="wx-src">
  المصدر: <a href="https://open-meteo.com/" target="_blank" rel="noopener">Open-Meteo</a> — توقعات من نماذج الأرصاد، مش قراءة محطة محلية.
  · إحداثيات {ar}: {lat} · {lon}
  · الصفحة اتبنت: {built}
  · وقت قراءة البيانات بيتحدّث تحت الجدول فوق كل مرة تفتح الصفحة.
</div>

<div class="related">
  <b>كمان:</b>
  <ul>
    <li><a href="/adawatik/weather/">الطقس في كل محافظات مصر</a></li>
    <li><a href="https://msalah3003-blip.github.io/prayer-times/">مواقيت الصلاة في {ar}</a></li>
    <li><a href="/adawatik/units.html">محوّل الوحدات</a> لو حابب تحوّل الحرارة بين مئوي وفهرنهايت</li>
  </ul>
</div>
</div></main>
""".format(ar=ar, note=NOTES[slug], lat=lat, lon=lon, slug=slug, src=SRC, faq=faq_html, built=BUILT)

    html = HEAD.format(title=title, desc=desc, url=url, ld=ld) + body + FOOT
    return html


HUB_FAQ = [
    ("الأرقام دي من فين؟",
     "من Open-Meteo، وهي خدمة توقعات بتجمّع نماذج أرصاد عالمية ومحلية وبتقدّمها مجانًا. إحنا بنقرا منها مباشرة من المتصفح، ومفيش رقم متخزن عندنا ولا تاريخ قديم بيتعرض."),
    ("ليه حرارة القاهرة مختلفة عن الجيزة؟",
     "كل رقم بيتحسب لنقطة جغرافية محددة (إحداثيات المدينة) مش لمنطقة واسعة، والفرق بين مدينتين متجاورتين بيكون صغير غالبًا، وأكبر لما تكون واحدة على البحر والتانية جوّه الصحرا."),
    ("التوقعات بتتحدّث كل قد إيه؟",
     "الحالة الحالية بتتحدّث عند المصدر كل ١٥ دقيقة، والتوقعات كل ساعة. الصفحة بتقرا أحدث نسخة كل ما تفتحها، ووقت القراءة مكتوب تحت الجدول."),
    ("فرصة الأمطار معناها إنها هتنزل؟",
     "لأ، دي نسبة احتمالية على النقطة الجغرافية دي في الساعة دي. ٧٠٪ معناها إن الاحتمال عالي، مش إن المطر أكيد، و٠٪ معناها إن الاحتمال ضعيف مش مستحيل."),
]


def hub_page():
    url = BASE
    title = "الطقس في محافظات مصر النهاردة — ٢٧ محافظة · أدواتك"
    desc = ("حالة الطقس دلوقتي في ٢٧ محافظة مصرية: الحرارة والحالة وفرصة الأمطار لكل محافظة، "
            "مع صفحة تفاصيل لكل محافظة فيها توقعات ٧ أيام. الأرقام من Open-Meteo.")
    ld_obj = json.loads(ld_webapp("الطقس في محافظات مصر", url, desc))
    ld_obj["@graph"].append(ld_faq(HUB_FAQ))
    ld = json.dumps(ld_obj, ensure_ascii=False)
    faq_html = "".join("<details><summary>%s</summary><p>%s</p></details>" % (q, a) for q, a in HUB_FAQ)

    body = """<main><div class="wrap">
<p class="crumbs"><a href="/adawatik/">أدواتك</a> / الطقس</p>
<h1>الطقس في محافظات مصر النهاردة</h1>
<p class="lead">اختار محافظتك وهتشوف الحرارة دلوقتي والإحساس والرطوبة والريح وفرصة الأمطار، والساعات الجاية، وتوقعات ٧ أيام. كل الأرقام من Open-Meteo وبتتقرا لحظة فتح الصفحة.</p>

<div class="wx-grid" id="wx-hub">
  <div class="wx-card wx-load">بنحمّل حرارة المحافظات…</div>
</div>
<noscript><div class="wx-card">الصفحة بتحتاج JavaScript عشان تقرا التوقعات. اختار محافظتك من القايمة تحت وافتح صفحتها.</div></noscript>

<h2>كل المحافظات</h2>
<ul>
{cities}
</ul>

<h2>أسئلة شائعة</h2>
{faq}

<div class="wx-src">
  المصدر: <a href="https://open-meteo.com/" target="_blank" rel="noopener">Open-Meteo</a> — توقعات من نماذج الأرصاد.
  · الصفحة اتبنت: {built} · وقت قراءة البيانات ظاهر في كل صفحة محافظة.
</div>

<div class="related">
  <b>كمان:</b>
  <ul>
    <li><a href="https://msalah3003-blip.github.io/prayer-times/">مواقيت الصلاة في كل المحافظات</a></li>
    <li><a href="/adawatik/units.html">محوّل الوحدات</a></li>
    <li><a href="/adawatik/">كل أدواتك</a></li>
  </ul>
</div>
</div></main>
""".format(cities="\n".join('<li><a href="%s.html">الطقس في %s</a> — محافظة %s</li>' % (s, ar, gov)
                            for s, ar, gov, _, _, _ in CITIES),
           faq=faq_html, built=BUILT)
    return HEAD.format(title=title, desc=desc, url=url, ld=ld) + body + FOOT


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    cities = [{"slug": s, "ar": ar, "gov": gov, "lat": lat, "lon": lon} for s, ar, gov, lat, lon, _ in CITIES]
    with open(os.path.join(here, "cities.json"), "w", encoding="utf-8") as fh:
        json.dump(cities, fh, ensure_ascii=False, indent=1)
    with open(os.path.join(here, "index.html"), "w", encoding="utf-8") as fh:
        fh.write(hub_page())
    for slug, ar, gov, lat, lon, region in CITIES:
        with open(os.path.join(here, slug + ".html"), "w", encoding="utf-8") as fh:
            fh.write(city_page(slug, ar, gov, lat, lon, region))
    print("كتبت %d صفحة محافظة + الفهرس + cities.json" % len(CITIES))


if __name__ == "__main__":
    main()
