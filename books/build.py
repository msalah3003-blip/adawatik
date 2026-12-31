#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""مولّد صفحات دلائل الكتب. كل صفحة: خطة استخدام + أسئلة تدريب من إعدادنا.
ممنوع نسخ أي كتاب أو رفع PDF. ممنوع نسب وحدات لمنهج غير متحقق."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
BASE = "https://msalah3003-blip.github.io/adawatik/books/"
UPD = "31 ديسمبر 2026"

BOOKS = {
 "moasser-eng-bac2": dict(
   name="المعاصر", subject="إنجليزي", grade="تانية بكالوريا", slug="moasser-eng-bac2",
   lead="إزاي تستخدم كتاب المعاصر في الإنجليزي صح، و٤ تدريبات على القواعد والمفردات بحلولها.",
   plan=["اقرا القطعة من الكتاب المدرسي الأول، وبعدها حلّ أسئلة الكتاب الخارجي.",
         "المفردات: اكتب كل كلمة جديدة في جملة من عندك، مش تعريفها بس.",
         "القواعد: حل ٥ جمل على القاعدة في نفس اليوم، و٥ تانيين بعد ٣ أيام.",
         "الكتابة: خُد موضوع من الكتاب واكتب ١٢٠ كلمة بنفسك قبل ما تبص على أي نموذج."],
   qs=[("Choose: If I ___ more time, I would have finished the project.",
        "had had", "Third conditional: if + past perfect, would have + past participle. «had had» هي الصيغة الصح."),
       ("Choose: The report ___ by the manager yesterday.",
        "was written", "مبني للمجهول في الماضي: was/were + past participle."),
       ("Give the noun form of «decide».",
        "decision", "الاسم من decide هو decision، والفعل بيتحول بـ-sion."),
       ("Choose: She is used to ___ early.",
        "getting up", "بعد «be used to» بييجي اسم أو gerund (v-ing)، لأن to هنا حرف جر مش مصدر.")]),
 "gem-eng-bac2": dict(
   name="جيم (GEM)", subject="إنجليزي", grade="تانية بكالوريا", slug="gem-eng-bac2",
   lead="دليل استخدام كتاب جيم في الإنجليزي، مع ٤ تدريبات على الاشتقاق والتراكيب بحلولها.",
   plan=["ابدأ بالاستماع أو القراءة قبل التمارين، عشان الكلمات تبقى في سياق.",
         "ركّز على الاشتقاق (word formation) لأنه بيتكرر في الامتحان بصيغة أو بأخرى.",
         "اكتب الأخطاء في دفتر واحد، وراجعه قبل أي امتحان تجريبي.",
         "حلّ قطعة فهم واحدة كاملة في ١٥ دقيقة، ووقّت لنفسك."],
   qs=[("Give the adjective form of «success».",
        "successful", "الاسم success → الصفة successful → الظرف successfully."),
       ("Choose: He denied ___ the window.",
        "breaking", "بعد deny بييجي gerund: deny + v-ing."),
       ("Rewrite using «too»: The box was so heavy that I couldn't carry it.",
        "The box was too heavy (for me) to carry.", "too + adjective + to + infinitive."),
       ("Choose: Neither the teacher nor the students ___ ready.",
        "were", "مع neither…nor الفعل بيطابق الاسم الأقرب (students) → were.")]),
 "emtehan-physics-bac3": dict(
   name="الامتحان", subject="فيزياء", grade="تالتة بكالوريا", slug="emtehan-physics-bac3",
   lead="دليل استخدام كتاب الامتحان في الفيزياء، مع ٤ مسائل بحلولها وخطوات الحل.",
   plan=["اكتب القوانين في ورقة واحدة قبل ما تحل، من غير ما تبص للكتاب.",
         "كل مسألة: اكتب المعطيات، المطلوب، القانون، وبعدها عوّض. الترتيب ده بيمنع أغلب الأخطاء.",
         "وحّد الوحدات قبل التعويض (سم→م، جم→كجم).",
         "راجع المسائل اللي غلطت فيها بعد أسبوع، مش في نفس اليوم."],
   qs=[("جسم كتلته ٢ كجم يتحرك بسرعة ٣ م/ث. احسب طاقة حركته.",
        "٩ جول", "KE = ½mv² = ½ × 2 × 9 = 9 J."),
       ("شدة التيار ٢ أمبير في مقاومة ٥ أوم. احسب فرق الجهد.",
        "١٠ فولت", "V = IR = 2 × 5 = 10 V."),
       ("قوة ١٠ نيوتن أزاحت جسمًا ٣ متر في اتجاه القوة. احسب الشغل.",
        "٣٠ جول", "W = F × d = 10 × 3 = 30 J."),
       ("لماذا تُقاس المقاومة بالأوم؟",
        "لأنها نسبة فرق الجهد إلى شدة التيار", "من قانون أوم: R = V/I، ووحدة الفولت/أمبير اسمها أوم.")]),
}

def esc(s): return s.replace('&','&amp;').replace('<','&lt;').replace('>','&gt;')

def page(b):
    qs = "".join(
      '<div class="bk-q"><b>%d) %s</b><p class="bk-a">%s</p><p>%s</p></div>' % (i+1, esc(q), esc(a), esc(w))
      for i,(q,a,w) in enumerate(b["qs"]))
    plan = "".join("<li>%s</li>" % esc(x) for x in b["plan"])
    url = BASE + b["slug"] + ".html"
    ld = json.dumps({"@context":"https://schema.org","@graph":[
      {"@type":"Article","headline":"كتاب %s %s — %s: خطة مذاكرة وتدريب" % (b["name"], b["subject"], b["grade"]),
       "inLanguage":"ar","datePublished":"2026-12-31","dateModified":"2026-12-31",
       "author":{"@type":"Organization","name":"أدواتك"},"publisher":{"@type":"Organization","name":"أدواتك"},
       "description":b["lead"],"isPartOf":{"@type":"WebSite","name":"أدواتك","url":"https://msalah3003-blip.github.io/adawatik/"}},
      {"@type":"BreadcrumbList","itemListElement":[
        {"@type":"ListItem","position":1,"name":"أدواتك","item":"https://msalah3003-blip.github.io/adawatik/"},
        {"@type":"ListItem","position":2,"name":"دلائل الكتب","item":BASE},
        {"@type":"ListItem","position":3,"name":"%s %s" % (b["name"], b["subject"]),"item":url}]}]}, ensure_ascii=False)
    return """<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>كتاب %(name)s %(subject)s — %(grade)s: خطة مذاكرة وتدريب من إعدادنا · أدواتك</title>
<meta name="description" content="دليل استخدام كتاب %(name)s في %(subject)s لـ%(grade)s: خطة مذاكرة، و%(n)d تدريبات بحلولها وشرحها من إعدادنا. إحنا مش ناشرين الكتاب ولا بنبيع حلوله.">
<meta name="theme-color" content="#0f766e">
<link rel="canonical" href="%(url)s">
<link rel="stylesheet" href="/adawatik/style.css">
<link rel="stylesheet" href="/adawatik/pdf-print.css">
<script type="application/ld+json">%(ld)s</script>
<style>.bk-note{background:#fdf3e3;border:1px solid #f0dcbb;border-radius:12px;padding:12px 14px;font-size:15.5px;color:#6b4410;margin:14px 0}
.bk-q{background:#fff;border:1px solid var(--line);border-radius:12px;padding:14px 16px;margin:0 0 12px}
.bk-q b{display:block;font-size:16px;margin-bottom:6px}.bk-a{font-size:15.5px;color:#0b4f49;font-weight:700}
.bk-q p{margin:6px 0 0;font-size:15px}</style>
</head>
<body>
<header class="top"><div class="wrap wide"><a class="brand" href="/adawatik/">أدوات<span>ك</span></a>
<nav class="main"><a href="/adawatik/services.html">كل الخدمات</a><a href="/adawatik/books/">دلائل الكتب</a><a href="/adawatik/">الرئيسية</a></nav></div></header>
<main><div class="wrap">
<p class="crumbs"><a href="/adawatik/">أدواتك</a> / <a href="/adawatik/books/">دلائل الكتب</a> / %(name)s %(subject)s</p>
<h1>كتاب %(name)s %(subject)s — %(grade)s: خطة مذاكرة وتدريب</h1>
<p class="lead">%(lead)s</p>
<div class="bk-note"><b>قبل أي حاجة:</b> الصفحة دي <b>دليل استخدام وتدريب من إعدادنا</b>، مش حل كتاب. إحنا مش ناشرين %(name)s ولا بنبيع حلوله ولا بنرفع نسخة منه. التدريبات تحت <b>مكتوبة عندنا</b>.</div>
<h2>خطة استخدام الكتاب</h2><ol>%(plan)s</ol>
<h2>%(n)d تدريبات — بالحل</h2>
%(qs)s
<div class="related"><b>كمان:</b><ul><li><a href="/adawatik/books/">كل دلائل الكتب</a></li><li><a href="/adawatik/services.html">كل خدمات أدواتك (١٤٢ خدمة)</a></li></ul></div>
<div class="note" style="margin-top:16px;font-size:14.5px">آخر تحديث: %(upd)s · المحتوى من إعدادنا · مفيش نسخ من الكتاب ولا من إجاباته.</div>
</div></main>
<footer class="site"><div class="wrap wide"><span>أدواتك — خدمات عربية مجانية.</span><a href="/adawatik/">الرئيسية</a><a href="/adawatik/services.html">كل الخدمات</a></div></footer>
</body></html>
""" % dict(name=b["name"], subject=b["subject"], grade=b["grade"], lead=b["lead"], url=url,
           ld=ld, plan=plan, qs=qs, n=len(b["qs"]), upd=UPD)

for k,b in BOOKS.items():
    open(os.path.join(HERE, b["slug"] + ".html"), "w", encoding="utf-8").write(page(b))
print("كتبت", len(BOOKS), "صفحة")
