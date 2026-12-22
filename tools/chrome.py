#!/usr/bin/env python3
"""Add findability chrome to the adawatik index: icons, a table of contents, and a filter.

Chrome only. No sentence is added to the page and no tool description changes: the icons are
inline SVG, the contents list links to the sections that are already there, and the filter
narrows the cards that already exist by their own titles.

    python3 tools/chrome.py            # rewrite index.html
    python3 tools/chrome.py --check
"""
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
PAGE = ROOT / "index.html"
MARK_A = "<!-- chrome:start -->"
MARK_B = "<!-- chrome:end -->"

# One icon per kind of tool, chosen from the tool's own title. Inline SVG, no network.
ICONS = {
    "pdf": '<path d="M6 2h8l4 4v14a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2zm8 1.5V7h3.5"/>',
    "calc": '<rect x="5" y="3" width="14" height="18" rx="2"/><path d="M8 7h8M8 11h2m3 0h3M8 15h2m3 0h3M8 19h2m3 0h3"/>',
    "money": '<circle cx="12" cy="12" r="8"/><path d="M12 8v8M9.5 10h5M9.5 14h5"/>',
    "loan": '<path d="M3 10 12 4l9 6M5 10v9h14v-9M9 19v-5h6v5"/>',
    "convert": '<path d="M4 8h13l-3-3m6 11H7l3 3"/>',
    "date": '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M8 3v4m8-4v4M3 11h18"/>',
    "weight": '<path d="M4 8h16l-2 12H6L4 8zm8-4a2 2 0 1 1 0 4 2 2 0 0 1 0-4z"/>',
    "shape": '<path d="M3 21 12 4l9 17H3z"/>',
    "time": '<circle cx="12" cy="12" r="8"/><path d="M12 7v5l4 2"/>',
    "text": '<path d="M5 5h14M5 10h14M5 15h9M5 20h6"/>',
}

RULES = [
    ("pdf", ("PDF", "ملفات", "ضم", "تقسيم")),
    ("convert", ("تحويل", "محول", "وحدات", "عملات", "نسبة")),
    ("date", ("تاريخ", "عمر", "أيام", "مدة")),
    ("loan", ("قرض", "تمويل", "سداد", "عقاري", "سيارة")),
    ("money", ("زكاة", "راتب", "ضريبة", "فاتورة", "بقشيش", "ادخار", "مكافأة", "خصم", "سعر", "تكلفة")),
    ("weight", ("وزن", "كتلة", "دهون", "BMI", "سعرات", "ماكروز", "بروتين")),
    ("shape", ("مساحة", "حجم", "مثلث", "دائرة", "هندسة")),
    ("time", ("وقت", "ساعة", "دقيقة", "معدل")),
    ("text", ("نص", "كلمات", "حروف", "عدّ")),
]


def icon_for(title):
    for name, words in RULES:
        if any(w in title for w in words):
            return name
    return "calc"


def svg(name):
    return ('<svg class="tool-ico" viewBox="0 0 24 24" width="28" height="28" fill="none" '
            'stroke="currentColor" stroke-width="1.6" stroke-linecap="round" '
            'stroke-linejoin="round" aria-hidden="true">%s</svg>' % ICONS[name])


CSS = """
<style>
/* findability chrome: icons, contents, filter. Chrome only, no new copy. */
.tool-card .tool-ico{display:block;margin:0 0 10px;color:#0b6b52;opacity:1;width:28px;height:28px}
.ow-chrome{max-width:1100px;margin:0 auto 22px;padding:0 18px;font-family:Cairo,system-ui,sans-serif}
.ow-toc{border:1px solid rgba(0,0,0,.12);border-radius:14px;padding:12px 16px;background:#f7faf9}
.ow-toc b{display:block;font-size:14px;margin:0 0 8px;color:#0b6b52}
.ow-toc ul{list-style:none;margin:0;padding:0;display:flex;flex-wrap:wrap;gap:6px 18px;font-size:15px}
.ow-toc a{text-decoration:none;color:#134e4a}
.ow-toc a:hover{text-decoration:underline}
.ow-filter{display:flex;gap:10px;align-items:center;margin:12px 0 0;flex-wrap:wrap}
.ow-filter input{flex:1 1 260px;min-width:200px;padding:11px 14px;border:1px solid rgba(0,0,0,.18);border-radius:12px;font:16px/1.4 Cairo,system-ui,sans-serif}
.ow-filter .n{font-size:14px;color:#555}
.tool-card[hidden]{display:none}
</style>
"""

SCRIPT = """
<script>
(function () {
  var box = document.getElementById('ow-q');
  if (!box) return;
  var cards = [].slice.call(document.querySelectorAll('.tool-card'));
  var out = document.getElementById('ow-n');
  function run() {
    var q = (box.value || '').trim();
    var shown = 0;
    cards.forEach(function (c) {
      var hit = !q || (c.textContent || '').indexOf(q) > -1;
      if (hit) { c.removeAttribute('hidden'); shown += 1; } else { c.setAttribute('hidden', ''); }
    });
    if (out) out.textContent = shown + ' / ' + cards.length;
  }
  box.addEventListener('input', run);
  run();
})();
</script>
"""


def build(text):
    # 1. a contents list built from the headings that are already there, and an id on each grid.
    # The headings are read from the untouched text first: editing the text while walking the
    # matches shifts every later offset, which is what put a grid tag inside another one once.
    grid_matches = list(re.finditer(r'<div class="tools-grid"(?: id="(g\d+)")?>', text))
    toc_items = []
    for n, m in enumerate(grid_matches, 1):
        head = None
        for h in re.finditer(r'<h2[^>]*>(.*?)</h2>', text[:m.start()], re.S):
            head = re.sub(r'<[^>]+>', '', h.group(1)).strip()
        gid = m.group(1) or "g%d" % n
        if head:
            toc_items.append('<li><a href="#%s">%s</a></li>' % (gid, head))
    counter = {"n": 0}

    def _id(m):
        counter["n"] += 1
        return '<div class="tools-grid" id="%s">' % (m.group(1) or "g%d" % counter["n"])

    text = re.sub(r'<div class="tools-grid"(?: id="(g\d+)")?>', _id, text)
    toc = ('<nav class="ow-toc" aria-label="محتويات الصفحة"><b>محتويات الصفحة</b><ul>%s</ul></nav>'
           % "".join(toc_items))
    filt = ('<div class="ow-filter"><input id="ow-q" type="search" placeholder="ابحث في الأدوات" '
            'aria-label="ابحث في الأدوات" autocomplete="off"><span class="n" id="ow-n"></span></div>')

    # 2. the chrome block goes right after the page's opening paragraph
    block = MARK_A + CSS + '<div class="ow-chrome">' + toc + filt + '</div>' + MARK_B
    if MARK_A in text:
        text = re.sub(re.escape(MARK_A) + r".*?" + re.escape(MARK_B), block, text, flags=re.S)
    else:
        m = re.search(r'(<p class="lead">.*?</p>)', text, re.S)
        if not m:
            raise SystemExit("could not find the opening paragraph")
        text = text[:m.end()] + "\n" + block + text[m.end():]

    # 3. an icon on every card, from the card's own title
    def add_icon(m):
        card = m.group(0)
        if 'tool-ico' in card:
            return card
        h = re.search(r'<h2[^>]*>(.*?)</h2>', card, re.S)
        if h:
            title = re.sub(r'<[^>]+>', '', h.group(1))
            return card.replace('<h2', svg(icon_for(title)) + '<h2', 1)
        # a card with no heading of its own: the icon goes straight after the opening tag
        m2 = re.match(r'<a class="tool-card"[^>]*>', card)
        title = re.sub(r'<[^>]+>', ' ', card)
        return m2.group(0) + svg(icon_for(title)) + card[m2.end():]

    text = re.sub(r'<a class="tool-card".*?</a>', add_icon, text, flags=re.S)

    # 4. the filter script, once
    if 'ow-q' in text and 'id="ow-q"' in text and 'function run()' not in text:
        text = text.replace('</body>', SCRIPT + '</body>', 1)
    return text


def main():
    check = "--check" in sys.argv
    text = PAGE.read_text(encoding="utf-8")
    out = build(text)
    if check:
        if out != text:
            print("index.html chrome is out of date")
            return 1
        print("index.html chrome is current")
        return 0
    PAGE.write_text(out, encoding="utf-8")
    print("index.html: %d cards with icons, %d contents entries" % (
        out.count('class="tool-ico"'), out.count('<li><a href="#g')))
    return 0


if __name__ == "__main__":
    sys.exit(main())
