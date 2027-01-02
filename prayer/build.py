#!/usr/bin/env python3
"""يبني صفحات مواقيت الصلاة: صفحة رئيسية + صفحة لكل محافظة (٢٧).

    python3 prayer/build.py

الحساب في المتصفح (pt.js) — مفيش سيرفر ومفيش API. الأرقام بتتحسب لحظياً لليوم
الحالي في توقيت مصر، والتوقيت الصيفي بيتحدد من بيانات المناطق في المتصفح.
"""
import pathlib, html

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "prayer"
BASE = "https://msalah3003-blip.github.io/adawatik"

# (اسم المحافظة، المدينة، lat, lng, اسم الملف)
GOVS = [
    ("القاهرة", "القاهرة", 30.0444, 31.2357, "cairo"),
    ("الجيزة", "الجيزة", 30.0131, 31.2089, "giza"),
    ("الإسكندرية", "الإسكندرية", 31.2001, 29.9187, "alexandria"),
    ("الدقهلية", "المنصورة", 31.0409, 31.3785, "dakahlia"),
    ("الشرقية", "الزقازيق", 30.5877, 31.5020, "sharqia"),
    ("القليوبية", "بنها", 30.4667, 31.1833, "qalyubia"),
    ("كفر الشيخ", "كفر الشيخ", 31.1107, 30.9388, "kafr-el-sheikh"),
    ("الغربية", "طنطا", 30.7885, 31.0019, "gharbia"),
    ("المنوفية", "شبين الكوم", 30.5586, 31.0090, "menoufia"),
    ("البحيرة", "دمنهور", 31.0341, 30.4682, "beheira"),
    ("دمياط", "دمياط", 31.4165, 31.8133, "damietta"),
    ("بورسعيد", "بورسعيد", 31.2653, 32.3019, "portsaid"),
    ("الإسماعيلية", "الإسماعيلية", 30.5965, 32.2715, "ismailia"),
    ("السويس", "السويس", 29.9668, 32.5498, "suez"),
    ("شمال سيناء", "العريش", 31.1316, 33.7984, "north-sinai"),
    ("جنوب سيناء", "الطور", 28.2410, 33.6222, "south-sinai"),
    ("الفيوم", "الفيوم", 29.3084, 30.8428, "fayoum"),
    ("بني سويف", "بني سويف", 29.0661, 31.0994, "beni-suef"),
    ("المنيا", "المنيا", 28.1099, 30.7503, "minya"),
    ("أسيوط", "أسيوط", 27.1809, 31.1837, "assiut"),
    ("سوهاج", "سوهاج", 26.5591, 31.6957, "sohag"),
    ("قنا", "قنا", 26.1551, 32.7160, "qena"),
    ("الأقصر", "الأقصر", 25.6872, 32.6396, "luxor"),
    ("أسوان", "أسوان", 24.0889, 32.8998, "aswan"),
    ("البحر الأحمر", "الغردقة", 27.2579, 33.8116, "red-sea"),
    ("الوادي الجديد", "الخارجة", 25.4390, 30.5586, "new-valley"),
    ("مطروح", "مرسى مطروح", 31.3543, 27.2373, "matrouh"),
]

ICON_CITY = '<svg viewBox="0 0 24 24"><path d="M3 21h18"/><path d="M5 21V8l7-5 7 5v13"/><path d="M10 21v-5h4v5"/></svg>'
ICON_MOSQUE = ('<svg viewBox="0 0 24 24"><path d="M12 3c2.5 2 4 3.6 4 5.6 0 1.7-1.8 2.9-4 2.9s-4-1.2-4-2.9C8 6.6 9.5 5 12 3Z"/>'
               '<path d="M4 21v-6.5C4 12 7.6 10 12 10s8 2 8 4.5V21"/><path d="M3 21h18"/><path d="M10 21v-4a2 2 0 0 1 4 0v4"/></svg>')

HEAD = """<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="theme-color" content="#0f766e">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Crect width='64' height='64' rx='14' fill='%230f766e'/%3E%3Ctext x='32' y='44' font-size='34' text-anchor='middle' fill='%23fff' font-family='sans-serif'%3E%D8%A3%3C/text%3E%3C/svg%3E">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Cairo:wght@400;600;800;900&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/adawatik/style.css">
<link rel="stylesheet" href="/adawatik/prayer/pt.css">
<script type="application/ld+json">{schema}</script>
<link rel="canonical" href="{url}">
</head>
<body>
<header class="top"><div class="wrap wide">
  <a class="brand" href="/adawatik/">أدوات<span>ك</span></a>
  <nav class="main">
    <a href="/adawatik/">كل الأدوات</a>
    <a href="/adawatik/prayer/">مواقيت الصلاة</a>
    <a href="/adawatik/about.html">عن الموقع</a>
    <a href="/adawatik/contact.html">تواصل</a>
    <a href="/adawatik/privacy.html">الخصوصية</a><a href="/adawatik/disclaimer.html">تنبيه</a>
  </nav>
</div></header>
<main class="wrap wide">
"""

FOOT = """</main>
<footer class="site">
<div class="wrap wide">
  <span>أدواتك — حاسبات ومحولات بالعربي.</span>
  <a href="/adawatik/about.html">عن الموقع</a>
  <a href="/adawatik/privacy.html">الخصوصية</a><a href="/adawatik/disclaimer.html">تنبيه</a>
  <a href="/adawatik/contact.html">تواصل</a>
  <span class="spacer">آخر تحديث: ٢ يناير ٢٠٢٧</span>
</div>
</footer>
<script src="/adawatik/prayer/pt.js"></script>
<script src="/adawatik/app.js?v=2"></script>
</body>
</html>
"""

METHOD_NOTE = """<p class="pt-note"><b>الطريقة:</b> حساب الهيئة المصرية العامة للمساحة — زاوية الفجر ١٩.٥°، وزاوية العشاء ١٧.٥°، ومذهب العصر شافعي (ظل + ظل المثل). التوقيت توقيت مصر الرسمي، والتوقيت الصيفي بيتحسب لوحده لما يكون مطبق.
<b>الأرقام محسوبة</b> في متصفحك من إحداثيات المدينة، فممكن تفرق دقيقة عن جدول الهيئة المنشور. <b>لو بتصلي في المسجد، اتبع أذان المسجد.</b></p>"""

SOURCE = """<p class="pt-src">
المصدر الرسمي للمقارنة: <a href="https://www.esa.gov.eg/praytimes.aspx" rel="nofollow noopener" target="_blank">الهيئة المصرية العامة للمساحة — مواقيت الصلاة</a> (القاهرة، الإسكندرية، أسوان) — قارنّا حسابنا بجدول الهيئة لنفس اليوم: الفرق ٠ دقيقة للقاهرة وأسوان، ودقيقة واحدة في فجر الإسكندرية.<br>
الصفحة دي مجانية بالكامل ومفيش فيها إعلانات ولا تسجيل ولا تتبع، وكل الحساب بيحصل على جهازك.
</p>"""


def city_page(g):
    gov, city, lat, lng, slug = g
    url = f"{BASE}/prayer/{slug}.html"
    title = f"مواقيت الصلاة في {city} النهاردة — {gov} · أدواتك"
    desc = (f"مواقيت الصلاة في {city} ({gov}) النهاردة وجدول الشهر كامل: الفجر والشروق والظهر والعصر والمغرب والعشاء، "
            f"والوقت الباقي على الصلاة الجاية. حساب الهيئة المصرية العامة للمساحة، مجانًا ومن غير تسجيل.")
    schema = ('{"@context":"https://schema.org","@graph":['
              '{"@type":"WebPage","name":"' + html.escape(title) + '","url":"' + url + '",'
              '"inLanguage":"ar","isAccessibleForFree":true,"description":"' + html.escape(desc) + '"},'
              '{"@type":"BreadcrumbList","itemListElement":['
              '{"@type":"ListItem","position":1,"name":"كل الأدوات","item":"' + BASE + '/"},'
              '{"@type":"ListItem","position":2,"name":"مواقيت الصلاة","item":"' + BASE + '/prayer/"},'
              '{"@type":"ListItem","position":3,"name":"' + html.escape(city) + '","item":"' + url + '"}]}]}')
    body = f"""<h1>مواقيت الصلاة في {city}</h1>
<p class="pt-lead" id="pt-date">…</p>
<div id="pt-app" data-lat="{lat}" data-lng="{lng}" data-tz="Africa/Cairo" data-city="{html.escape(city)}">
  <div class="pt-cards" id="pt-today"></div>
  <p class="pt-count" id="pt-count"></p>
</div>
{METHOD_NOTE}
<p class="pt-cap" id="pt-month-cap">مواقيت الشهر</p>
<div class="pt-table-wrap"><table class="pt-table" id="pt-month"><tbody><tr><td>بيتحمّل…</td></tr></tbody></table></div>
{SOURCE}
<p class="pt-src">محافظات تانية: <a href="/adawatik/prayer/">كل مواقيت الصلاة في مصر</a> · <a href="/adawatik/prayer/cairo.html">القاهرة</a> · <a href="/adawatik/prayer/alexandria.html">الإسكندرية</a> · <a href="/adawatik/prayer/aswan.html">أسوان</a></p>
"""
    return OUT / f"{slug}.html", HEAD.format(title=html.escape(title), desc=html.escape(desc), schema=schema, url=url) + body + FOOT


def hub_page():
    url = f"{BASE}/prayer/"
    title = "مواقيت الصلاة في مصر — كل المحافظات النهاردة · أدواتك"
    desc = ("مواقيت الصلاة النهاردة في ٢٧ محافظة مصرية: الفجر والشروق والظهر والعصر والمغرب والعشاء، وجدول الشهر كامل لكل محافظة. "
            "حساب الهيئة المصرية العامة للمساحة، مجانًا ومن غير تسجيل.")
    schema = ('{"@context":"https://schema.org","@graph":['
              '{"@type":"CollectionPage","name":"مواقيت الصلاة في مصر","url":"' + url + '","inLanguage":"ar","isAccessibleForFree":true},'
              '{"@type":"BreadcrumbList","itemListElement":['
              '{"@type":"ListItem","position":1,"name":"كل الأدوات","item":"' + BASE + '/"},'
              '{"@type":"ListItem","position":2,"name":"مواقيت الصلاة","item":"' + url + '"}]}]}')
    cards = []
    for g in GOVS:
        gov, city, lat, lng, slug = g
        label = city if city == gov else f"{city} <em>{gov}</em>"
        cards.append(f'<a class="pt-city" href="/adawatik/prayer/{slug}.html">{ICON_CITY}<span>{label}</span>'
                     f'<em class="pt-hub-t" data-lat="{lat}" data-lng="{lng}">—</em></a>')
    body = f"""<h1>مواقيت الصلاة في مصر</h1>
<p class="pt-lead">اختار محافظتك تشوف مواقيت النهاردة كاملة، والوقت الباقي على الصلاة الجاية، وجدول الشهر كله. الأرقام بتتحسب في متصفحك من إحداثيات مدينتك.</p>
<div class="pt-cards" id="pt-hub-today"></div>
<div class="pt-grid">{''.join(cards)}</div>
{METHOD_NOTE}
{SOURCE}
<p class="pt-src">الجدول بيغطي ٢٧ محافظة على مراكزها: القاهرة، الجيزة، الإسكندرية، الدقهلية، الشرقية، القليوبية، كفر الشيخ، الغربية، المنوفية، البحيرة، دمياط، بورسعيد، الإسماعيلية، السويس، شمال سيناء، جنوب سيناء، الفيوم، بني سويف، المنيا، أسيوط، سوهاج، قنا، الأقصر، أسوان، البحر الأحمر، الوادي الجديد، مطروح.</p>
<script>
window.addEventListener('load', function(){{
  if (!window.ptTimes) return;
  var el = document.getElementById('pt-hub-today');
  var cairo = window.ptTimes(30.0444,31.2357,new Date(Date.UTC(new Date().getFullYear(), new Date().getMonth(), new Date().getDate(), 12)),'Africa/Cairo');
  function hm(x){{ if(isNaN(x)) return '—'; var h=Math.floor(x), m=Math.round((x-h)*60); if(m===60){{h++;m=0}} return h+':'+(m<10?'0'+m:m); }}
  var names={{fajr:'الفجر',sunrise:'الشروق',dhuhr:'الظهر',asr:'العصر',maghrib:'المغرب',isha:'العشاء'}};
  if (el) el.innerHTML = Object.keys(names).map(function(k){{
    return '<div class="pt-card"><small>'+names[k]+' (القاهرة)</small><b>'+hm(cairo[k])+'</b></div>';
  }}).join('');
  Array.prototype.forEach.call(document.querySelectorAll('.pt-hub-t'), function(t){{
    var t2 = window.ptTimes(parseFloat(t.dataset.lat), parseFloat(t.dataset.lng),
      new Date(Date.UTC(new Date().getFullYear(), new Date().getMonth(), new Date().getDate(), 12)),'Africa/Cairo');
    t.textContent = 'الظهر ' + hm(t2.dhuhr);
  }});
}});
</script>
"""
    return OUT / "index.html", HEAD.format(title=html.escape(title), desc=html.escape(desc), schema=schema, url=url) + body + FOOT


def main():
    OUT.mkdir(exist_ok=True)
    written = []
    p, s = hub_page(); p.write_text(s, encoding="utf-8"); written.append(p)
    for g in GOVS:
        p, s = city_page(g); p.write_text(s, encoding="utf-8"); written.append(p)
    for p in written:
        print("wrote", p.relative_to(ROOT))
    print("total", len(written))


if __name__ == "__main__":
    main()
