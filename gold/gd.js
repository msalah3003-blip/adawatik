/* الذهب والفضة — قراءة الأرقام المحسوبة وعرضها. بدون مكتبات. */
(function () {
  'use strict';
  var OZ = 31.1034768;
  var KARATS = [24, 22, 21, 18, 14];
  var state = { latest: null, hist: null, live: null };

  function fmt(x, d) {
    if (x === null || x === undefined || isNaN(x)) return '—';
    var n = Number(x), dec = (d === undefined ? 2 : d);
    return n.toLocaleString('en-US', { minimumFractionDigits: dec, maximumFractionDigits: dec });
  }
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function j(u) { return fetch(u, { cache: 'no-store' }).then(function (r) { if (!r.ok) throw new Error('HTTP ' + r.status); return r.json(); }); }

  function compute(xau, rate) {
    var g24 = xau / OZ * rate, o = { xau_usd: xau, usd_egp: rate };
    for (var i = 0; i < KARATS.length; i++) { o['k' + KARATS[i]] = g24 * KARATS[i] / 24; }
    o.pound21 = g24 * 21 / 24 * 8;
    return o;
  }

  function fill(vals) {
    var els = document.querySelectorAll('[data-g]'), i, k;
    for (i = 0; i < els.length; i++) {
      k = els[i].getAttribute('data-g');
      if (vals[k] === undefined) continue;
      var dec = (k === 'usd_egp' || k === 'xau_usd' || k === 'xag_usd') ? 2 : 2;
      els[i].textContent = fmt(vals[k], dec);
    }
  }

  function fillDiff() {
    if (!state.hist || !state.hist.rows || state.hist.rows.length < 2) return;
    var rows = state.hist.rows, today = rows[rows.length - 1], prev = rows[rows.length - 2];
    var els = document.querySelectorAll('[data-diff]'), i;
    for (i = 0; i < els.length; i++) {
      var k = els[i].getAttribute('data-diff');
      if (today[k] === undefined || prev[k] === undefined) continue;
      var d = today[k] - prev[k], pct = prev[k] ? (d / prev[k] * 100) : 0;
      var cls = d > 0.009 ? 'up' : d < -0.009 ? 'down' : 'flat';
      var arrow = d > 0.009 ? '▲' : d < -0.009 ? '▼' : '•';
      els[i].className = 'gd-chg ' + cls;
      els[i].textContent = arrow + ' ' + fmt(Math.abs(d)) + ' ج.م (' + fmt(Math.abs(pct), 2) + '٪) عن آخر إغلاق';
    }
  }

  function stamp(iso) {
    var els = document.querySelectorAll('[data-stamp]'), i, txt = '—';
    if (iso) {
      var m = String(iso).match(/^(\d{4})-(\d{2})-(\d{2})T(\d{2}):(\d{2})/);
      txt = m ? (m[1] + '-' + m[2] + '-' + m[3] + ' · ' + m[4] + ':' + m[5] + ' UTC') : String(iso);
    }
    for (i = 0; i < els.length; i++) { els[i].textContent = txt; }
  }

  function renderHist() {
    var box = document.getElementById('gd-hist');
    if (!box || !state.hist) return;
    var rows = state.hist.rows.slice().reverse(), lim = box.getAttribute('data-limit') || '30';
    var n = (lim === 'all') ? rows.length : Math.min(parseInt(lim, 10) || 30, rows.length);
    var h = '<div class="gd-scroll"><table><thead><tr><th>اليوم</th><th>جرام ٢٤</th><th>جرام ٢١</th><th>جرام ١٨</th><th>الجنيه الذهب</th><th>الدولار</th></tr></thead><tbody>';
    for (var i = 0; i < n; i++) {
      var r = rows[i];
      h += '<tr><td>' + esc(r.date) + '</td><td>' + fmt(r.k24) + '</td><td>' + fmt(r.k21) + '</td><td>' + fmt(r.k18) + '</td><td>' + fmt(r.pound21) + '</td><td>' + fmt(r.usd_egp) + '</td></tr>';
    }
    h += '</tbody></table></div>';
    box.innerHTML = h;
    var btn = document.getElementById('gd-more');
    if (btn) {
      if (n >= rows.length) { btn.style.display = 'none'; }
      else {
        btn.addEventListener('click', function () { box.setAttribute('data-limit', 'all'); renderHist(); });
      }
    }
  }

  function calc() {
    var box = document.getElementById('gd-calc');
    if (!box) return;
    var k = box.getAttribute('data-k') || '21';
    var pct = document.getElementById('gd-pct'), eg = document.getElementById('gd-eg'), out = document.getElementById('gd-out');
    function run() {
      var base = state.live ? state.live['k' + k] : (state.latest ? state.latest['k' + k] : null);
      if (base === null) { out.textContent = 'بنحمّل السعر…'; return; }
      var add = (parseFloat(pct.value || '0') || 0) / 100 * base + (parseFloat(eg.value || '0') || 0);
      var total = base + add;
      out.innerHTML = 'سعر الجرام الخام: <b>' + fmt(base) + ' ج.م</b> · المصنعية: <b>' + fmt(add) + ' ج.م</b> · الإجمالي للجرام: <b>' + fmt(total) + ' ج.م</b>' +
        (add > 0 ? '<br><span style="font-weight:400;font-size:14px;color:#5d6672">النسبة اللي دفعت مصنعية = ' + fmt(add / base * 100, 1) + '٪ من سعر الخام</span>' : '');
    }
    if (pct) pct.addEventListener('input', run);
    if (eg) eg.addEventListener('input', run);
    box._run = run;
  }

  function go() {
    calc();
    j('latest.json').then(function (d) {
      state.latest = d; fill(d); stamp(d.updated);
      if (document.getElementById('gd-calc') && document.getElementById('gd-calc')._run) document.getElementById('gd-calc')._run();
    }).catch(function () { });

    j('history.json').then(function (h) { state.hist = h; fillDiff(); renderHist(); }).catch(function () { });

    /* تحديث لحظي من gold-api (CORS مفتوح) — بيعيد حساب كل الأرقام بنفس المعادلة */
    Promise.all([j('https://api.gold-api.com/price/XAU'), j('https://api.gold-api.com/price/XAG')]).then(function (a) {
      var rate = state.latest ? state.latest.usd_egp : null;
      if (!rate) return;
      var v = compute(parseFloat(a[0].price), rate);
      v.xag_usd = parseFloat(a[1].price);
      v.silver_g = v.xag_usd / OZ * rate;
      state.live = v;
      fill(v); stamp(a[0].updatedAt);
      var live = document.querySelectorAll('[data-live-note]');
      for (var i = 0; i < live.length; i++) { live[i].textContent = 'سعر الأونصة العالمي محدّث الآن من gold-api.com'; }
      var c = document.getElementById('gd-calc');
      if (c && c._run) c._run();
    }).catch(function () { });
  }

  if (document.readyState === 'loading') { document.addEventListener('DOMContentLoaded', go); } else { go(); }
})();
