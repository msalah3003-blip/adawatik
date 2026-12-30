/* أدواتك — حركة وعدّاد أرقام: يشتغل لوحده على أي صفحة فيها data-count */
(function () {
  'use strict';
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* عدّاد: يحوّل النص الرقمي من قيمته القديمة للجديدة (بيفهم الفواصل والعلامة والنسبة) */
  function parseNum(txt) {
    var t = String(txt).replace(/[٠-٩]/g, function (d) { return '٠١٢٣٤٥٦٧٨٩'.indexOf(d); });
    var m = t.replace(/[^0-9.\-]/g, '');
    if (!m || m === '-' || m === '.') return null;
    var v = parseFloat(m);
    return isFinite(v) ? v : null;
  }
  function formatLike(sample, value) {
    var decimals = 0, dot = sample.indexOf('.');
    if (dot >= 0) {
      var tail = sample.slice(dot + 1).replace(/[^0-9]/g, '');
      decimals = Math.min(2, tail.length);
    }
    var out = value.toFixed(decimals);
    if (sample.indexOf(',') >= 0) {
      var p = out.split('.');
      p[0] = p[0].replace(/\B(?=(\d{3})+(?!\d))/g, ',');
      out = p.join('.');
    }
    return out;
  }
  function countUp(node, to) {
    var from = parseFloat(node.getAttribute('data-pro-from'));
    if (!isFinite(from)) from = 0;
    var finalText = node.textContent;
    var dur = 520, t0 = null;
    function step(ts) {
      if (t0 === null) t0 = ts;
      var p = Math.min(1, (ts - t0) / dur);
      var eased = 1 - Math.pow(1 - p, 3);
      var v = from + (to - from) * eased;
      node.textContent = finalText.replace(/-?[\d٠-٩][\d٠-٩,\.]*/, formatLike(finalText, v));
      if (p < 1) window.requestAnimationFrame(step);
      else { node.textContent = finalText; node.setAttribute('data-pro-from', String(to)); node.removeAttribute('data-pro-anim'); }
    }
    window.requestAnimationFrame(step);
    window.setTimeout(function () {
      node.textContent = finalText;
      node.setAttribute('data-pro-from', String(to));
      node.removeAttribute('data-pro-anim');
    }, dur + 120);
  }
  var lastVals = new WeakMap();
  function handle(node, from) {
    if (node.getAttribute('data-pro-anim') === '1') return;
    var v = parseNum(node.textContent);
    if (v === null) return;
    if (reduce) return;
    if (node.getAttribute('data-pro-from') === String(v)) { node.removeAttribute('data-pro-anim'); return; }
    node.setAttribute('data-pro-from', String(isFinite(from) ? from : 0));
    node.setAttribute('data-pro-anim', '1');
    countUp(node, v);
  }
  function scan(scope) {
    var nodes = (scope || document).querySelectorAll('[data-count]');
    var groups = new Map();
    for (var i = 0; i < nodes.length; i++) {
      var par = nodes[i].parentElement;
      if (!par) continue;
      if (!groups.has(par)) groups.set(par, []);
      groups.get(par).push(nodes[i]);
    }
    groups.forEach(function (list, par) {
      var prev = lastVals.get(par) || [];
      for (var j = 0; j < list.length; j++) handle(list[j], prev[j]);
      lastVals.set(par, list.map(function (n) { return parseNum(n.textContent); }));
    });
  }

  /* مراقبة تغيّر النصوص داخل [data-count] عشان العدّاد يشتغل مع أي تحديث */
  /* الحالة الفاضية: النتايج مستخبية لحد أول تفاعل، واللوحة المصممة ظاهرة */
  function emptyState() {
    var box = document.querySelector('.empty-state');
    var res = document.querySelectorAll('[data-pro-result]');
    if (!box || !res.length) return;
    function showEmpty(on) {
      box.classList.toggle('pro-hide', !on);
      for (var i = 0; i < res.length; i++) res[i].classList.toggle('pro-hide', on);
    }
    showEmpty(true);
    var tool = document.getElementById('ow-tool') || document.body;
    function first() {
      showEmpty(false);
      tool.removeEventListener('input', first, true);
      tool.removeEventListener('change', first, true);
      tool.removeEventListener('click', first, true);
    }
    tool.addEventListener('input', first, true);
    tool.addEventListener('change', first, true);
    tool.addEventListener('click', first, true);
  }


  /* ===== نتيجة قابلة للمشاركة + سطر «حاسبة تانية» ===== */
  function inputsOf(tool) {
    return Array.prototype.slice.call(tool.querySelectorAll('input,select,textarea')).filter(function (i) {
      return i.id && i.type !== 'button' && i.type !== 'submit';
    });
  }
  function buildHash(tool) {
    var params = [];
    inputsOf(tool).forEach(function (i) {
      if (i.value !== '' && i.value !== undefined) params.push(encodeURIComponent(i.id) + '=' + encodeURIComponent(i.value));
    });
    return params.join('&');
  }
  function shareLink(tool) {
    var h = buildHash(tool);
    return location.origin + location.pathname + (h ? '#' + h : '');
  }
  function resultText(tool) {
    var blocks = tool.querySelectorAll('[data-pro-result]:not(.pro-share)');
    var parts = [];
    for (var i = 0; i < blocks.length && parts.length < 4; i++) {
      var t = (blocks[i].textContent || '').replace(/\s+/g, ' ').trim();
      if (t) parts.push(t);
    }
    var title = (document.querySelector('h1') || {}).textContent || document.title;
    return title.trim() + '\n' + parts.join(' — ') + '\n' + shareLink(tool);
  }
  function copy(txt, btn) {
    function done() { if (btn) { var o = btn.textContent; btn.textContent = 'اتنسخ ✓'; setTimeout(function () { btn.textContent = o; }, 1400); } }
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(txt).then(done, function () { fallback(txt, done); });
    } else fallback(txt, done);
  }
  function fallback(txt, done) {
    var ta = document.createElement('textarea');
    ta.value = txt; ta.style.position = 'fixed'; ta.style.opacity = '0';
    document.body.appendChild(ta); ta.select();
    try { document.execCommand('copy'); done(); } catch (e) {}
    document.body.removeChild(ta);
  }
  function shareBlock(tool) {
    if (tool.querySelector('.pro-share')) return;
    var marks = tool.querySelectorAll('[data-pro-result]');
    if (!marks.length) return;
    var last = marks[marks.length - 1];
    var box = document.createElement('div');
    box.className = 'pro-share';
    box.setAttribute('data-pro-result', '');
    box.innerHTML = '<button type="button" class="pro-share-text">شارك النتيجة</button>'
      + '<button type="button" class="ghost pro-share-link">انسخ لينك النتيجة</button>';
    last.parentNode.insertBefore(box, last.nextSibling);
    box.querySelector('.pro-share-text').addEventListener('click', function () { copy(resultText(tool), this); });
    box.querySelector('.pro-share-link').addEventListener('click', function () { copy(shareLink(tool), this); });

    /* زرار المشاركة جزء من النتيجة: يختفي معاها لحد أول تفاعل */
    var hiddenAtLoad = !!tool.querySelector('[data-pro-result].pro-hide');
    if (hiddenAtLoad) {
      box.classList.add('pro-hide');
      var reveal = function () {
        box.classList.remove('pro-hide');
        var moreEl = tool.parentNode && tool.parentNode.querySelector('.pro-more');
        if (moreEl) moreEl.classList.remove('pro-hide');
        tool.removeEventListener('input', reveal, true);
        tool.removeEventListener('change', reveal, true);
        tool.removeEventListener('click', reveal, true);
      };
      tool.addEventListener('input', reveal, true);
      tool.addEventListener('change', reveal, true);
      tool.addEventListener('click', reveal, true);
    }

    var rel = document.querySelectorAll('.related a');
    if (rel.length) {
      var more = document.createElement('div');
      more.className = 'pro-more';
      var links = [];
      for (var i = 0; i < rel.length && links.length < 3; i++) {
        links.push('<a href="' + rel[i].getAttribute('href') + '">' + rel[i].textContent.trim() + '</a>');
      }
      more.innerHTML = '<b>حاسبة تانية:</b> ' + links.join(' · ');
      if (hiddenAtLoad) more.classList.add('pro-hide');
      box.parentNode.insertBefore(more, box.nextSibling);
    }
  }
  function restoreFromHash(tool) {
    if (!location.hash || location.hash.length < 3) return false;
    var raw = location.hash.slice(1);
    var any = false;
    raw.split('&').forEach(function (pair) {
      var kv = pair.split('=');
      if (kv.length !== 2) return;
      var node = document.getElementById(decodeURIComponent(kv[0]));
      if (!node) return;
      node.value = decodeURIComponent(kv[1]);
      node.dispatchEvent(new Event('input', {bubbles: true}));
      node.dispatchEvent(new Event('change', {bubbles: true}));
      any = true;
    });
    return any;
  }
  function wireShare() {
    var tool = document.getElementById('ow-tool');
    if (!tool) return;
    shareBlock(tool);
    var restored = restoreFromHash(tool);
    if (restored) {
      var empty = document.querySelector('.empty-state');
      if (empty) empty.classList.add('pro-hide');
      Array.prototype.forEach.call(tool.querySelectorAll('[data-pro-result]'), function (n) { n.classList.remove('pro-hide'); });
    }
    var t = null;
    tool.addEventListener('input', function () {
      clearTimeout(t);
      t = setTimeout(function () { history.replaceState(null, '', '#' + buildHash(tool)); }, 350);
    });
  }

  function boot() {
    scan(document);
    emptyState();
    wireShare();
    if (reduce || !window.MutationObserver) return;
    var mo = new MutationObserver(function (muts) {
      for (var i = 0; i < muts.length; i++) {
        var t = muts[i].target;
        var host = t.nodeType === 1 ? t.closest('[data-count]') : (t.parentNode && t.parentNode.closest ? t.parentNode.closest('[data-count]') : null);
        if (host) { if (host.getAttribute('data-pro-anim') !== '1') handle(host); }
        else if (muts[i].addedNodes && muts[i].addedNodes.length) scan(muts[i].target);
      }
    });
    mo.observe(document.body, {childList: true, subtree: true, characterData: true});
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot);
  else boot();
})();
