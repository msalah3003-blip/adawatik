#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يولّد صفحات أدوات جديدة من قالب discount.html نفسه.
الاستخدام:  python3 make_tool.py <slug>   أو  python3 make_tool.py --all
اختبار الحساب: python3 make_tool.py --test <slug>
"""
import json, os, re, subprocess, sys
from tool_specs import SPECS

HERE = os.path.dirname(os.path.abspath(__file__))
TPL = os.path.join(HERE, 'discount.html')

NF = ("function nf(x,d){ if(!isFinite(x)) return '—'; "
      "var s=Number(x.toFixed(d)).toLocaleString('en-US'); return s; }")


def cut(s, a, b):
    i = s.index(a)
    j = s.index(b, i)
    return i, j


def skeleton():
    s = open(TPL, encoding='utf-8').read()
    B = s.index('<title>')
    D = s.index('<body>')
    G = s.index('<!-- ===== عالم واحد')
    H = s.index('</style>', G) + len('</style>')
    M = s.index('</main>')
    K = s.index('<footer class="site">')
    A2 = s.index('<script src="/adawatik/app.js')
    return {
        'pre': s[:B],
        'body_nav': s[D:s.index('<main><div class="wrap">')],
        'gate': s[G:H],
        'footer': s[K:A2],
    }


def page(sp, sk, fields_html, js):
    slug = sp['slug']
    base = 'https://msalah3003-blip.github.io/adawatik/'
    title = sp['title']
    desc = sp['desc']
    ld = {"@context": "https://schema.org", "@type": "WebApplication",
          "name": title.split(' — ')[0], "url": base + slug + '.html',
          "applicationCategory": "UtilitiesApplication", "operatingSystem": "Any",
          "inLanguage": "ar",
          "offers": {"@type": "Offer", "price": "0", "priceCurrency": "EGP"}}
    head = sk['pre'] + f"""<title>{title}</title>
<meta name="description" content="{desc}">
<meta property="og:title" content="{title.split(' — ')[0]}">
<meta property="og:description" content="{desc}">
<meta property="og:type" content="website">
<meta name="theme-color" content="#0f766e">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Crect width='64' height='64' rx='14' fill='%230f766e'/%3E%3Ctext x='32' y='44' font-size='34' text-anchor='middle' fill='%23fff' font-family='sans-serif'%3E%D8%A3%3C/text%3E%3C/svg%3E">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Cairo:wght@400;600;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/adawatik/style.css">
<script type="application/ld+json">
{json.dumps(ld, ensure_ascii=False)}
</script>
<link rel="canonical" href="{base}{slug}.html">
<link rel="alternate" hreflang="ar" href="{base}{slug}.html">
<link rel="alternate" hreflang="x-default" href="{base}{slug}.html">
</head>
"""
    nav = sk['body_nav']
    body = f"""<main><div class="wrap">
  <p class="crumbs"><a href="/adawatik/">كل الأدوات</a> / {sp['crumb']}</p>
  <h1>{sp['h1']}</h1>
  <p class="lead">{sp['lead']}</p>
{sk['gate']}

<div id="ow-tool" hidden>
  <div class="card calc">
    <div class="grid">
{fields_html}
    </div>
    <div class="actions"><button type="button" id="go">{sp['button']}</button></div>
    <div class="result" id="out" hidden aria-live="polite"></div>
  </div>
</div><!-- /ow-tool -->
{sp['sections']}
{sp.get('related','')}
</main>
"""
    scripts = f"""{sk['footer']}<script src="/adawatik/app.js?v=2"></script>
<script>
{NF}
var IDS=[{', '.join("'%s'" % f[0] for f in sp['fields'])}];
{js}
document.getElementById('go').addEventListener('click',function(){{
  var A=window.Adawatik, OUT=document.getElementById('out'), v={{}}, bad=null;
  IDS.forEach(function(id){{ var e=document.getElementById(id); var x=parseFloat(e.value); if(!isFinite(x)) bad=id; v[id]=x; }});
  if(bad){{ A.showError(OUT,'{sp['empty_msg']}'); return; }}
  var r=compute(v);
  if(r.error){{ A.showError(OUT,r.error); return; }}
  A.showResult(OUT,r.html);
}});
</script>
</body>
</html>
"""
    return head + nav + body + scripts


def page_blocks(sp):
    """A page carried whole in the spec (pre + head + nav + body), not rebuilt from the template."""
    return sp['pre'] + sp['head'] + sp['nav'] + sp['body']


def test_dom(sp):
    """Run the page's own inline script in node behind a tiny DOM shim and check what it prints."""
    m = None
    for cand in re.finditer(r'<script>(.*?)</script>', sp['body'], re.S):
        if "getElementById('kwh')" in cand.group(1):
            m = cand
    if not m:
        return False, 'no inline <script> handling #kwh found in the page body'
    shim = ("var E={};\n"
            "function el(id){ if(!E[id]) E[id]={id:id,value:'',innerHTML:'',hidden:true,"
            "focus:function(){},addEventListener:function(ev,f){this['on'+ev]=f;}}; return E[id]; }\n"
            "global.document={getElementById:el};\n")
    drive = ("el('kwh').value=%s;\n" % json.dumps(str(sp['dom_test']['kwh'])) +
             "E['go'].onclick();\nconsole.log(E['out'].innerHTML);\n")
    p = subprocess.run(['node', '-e', shim + m.group(1) + drive], capture_output=True, text=True)
    if p.returncode != 0:
        return False, 'JS ERROR: ' + p.stderr.strip()[:400]
    txt = p.stdout.strip()
    ok = sp['dom_test']['expect'] in txt
    return ok, re.sub('<[^>]+>', ' ', txt)[:300].replace('  ', ' ')


def build(sp, sk):
    def one(f):
        if len(f) > 3 and isinstance(f[3], dict) and f[3].get('options'):
            opts = ''.join(f'<option value="{v}">{t}</option>' for v, t in f[3]['options'])
            return (f'      <div class="field"><label for="{f[0]}">{f[1]}</label>'
                    f'<select id="{f[0]}">{opts}</select></div>')
        return (f'      <div class="field"><label for="{f[0]}">{f[1]}</label>'
                f'<input type="number" id="{f[0]}" inputmode="decimal" step="any" placeholder="{f[2]}"></div>')
    if sp.get('build') == 'blocks':
        html = page_blocks(sp)
    else:
        fields_html = '\n'.join(one(f) for f in sp['fields'])
        js = "function compute(v){\n" + sp['compute'] + "\n}\n"
        html = page(sp, sk, fields_html, js)
    path = os.path.join(HERE, sp['slug'] + '.html')
    # 2026-12-28 (main): a generator must compare its output with the served page
    # before it writes. The template drifted from the pages (rewritten descriptions,
    # the tool block moved, a subscribe section and a downloads block added after the
    # build), so a blind --all would revert all of that. Refuse, print the first
    # differing lines, and let a human reconcile the template. --force overrides.
    if os.path.exists(path) and '--force' not in sys.argv:
        cur = open(path, encoding='utf-8').read()
        if cur != html:
            import difflib
            d = list(difflib.unified_diff(cur.splitlines(), html.splitlines(),
                                          fromfile=sp['slug'] + '.html (served)',
                                          tofile=sp['slug'] + '.html (generated)', lineterm='', n=0))
            print('REFUSED %s :: %d differing lines, first 6:' % (sp['slug'], len(d)))
            for line in d[:6]:
                print('   ' + line[:160])
            return -1
    open(path, 'w', encoding='utf-8').write(html)
    return len(html)


def test(sp):
    if sp.get('dom_test'):
        return test_dom(sp)
    js = "function nf(x,d){ if(!isFinite(x)) return '—'; return Number(x.toFixed(d)).toLocaleString('en-US'); }\n"
    js += "function compute(v){\n" + sp['compute'] + "\n}\n"
    js += "var out=compute(%s);\n" % json.dumps(sp['test']['in'])
    js += "console.log(JSON.stringify(out));\n"
    p = subprocess.run(['node', '-e', js], capture_output=True, text=True)
    if p.returncode != 0:
        return False, 'JS ERROR: ' + p.stderr.strip()[:400]
    try:
        out = json.loads(p.stdout.strip())
    except Exception:
        return False, 'bad output: ' + p.stdout[:200]
    txt = out.get('html') or out.get('error') or ''
    ok = sp['test']['expect'] in txt
    return ok, txt.replace('<br>', ' | ')[:300]


if __name__ == '__main__':
    sk = skeleton()
    arg = sys.argv[1] if len(sys.argv) > 1 else '--all'
    if arg == '--test':
        ok, msg = test(SPECS[sys.argv[2]])
        print(('PASS ' if ok else 'FAIL ') + sys.argv[2] + ' :: ' + msg)
        sys.exit(0 if ok else 1)
    want = [s for s in SPECS.values() if arg in ('--all', s['slug'])]
    for sp in want:
        ok, msg = test(sp)
        print(('PASS ' if ok else 'FAIL ') + sp['slug'] + ' :: ' + msg)
        if ok:
            print('   wrote', sp['slug'] + '.html', build(sp, sk), 'bytes')
