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

  function boot() {
    scan(document);
    emptyState();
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
