/* facts-banner.js — بانر تقادم الأرقام، مبني على data/facts.json مش على نص مكتوب بإيد.
   القاعدة: كل رقم خارجي ليه تاريخ مطابقة وحد أقصى لعمره. لما يعدي الحد، البانر يظهر
   ويفضل ظاهر لحد ما last_verified يتحدّث بمصدر. مفيش زر إغلاق. */
(function () {
  var SRC = '/adawatik/data/facts.json';
  var BANNER_ID = 'facts-stale-banner';

  function norm(p) {
    if (!p) return '/';
    p = p.split('?')[0].split('#')[0];
    if (p.length > 1 && p.charAt(p.length - 1) === '/') p = p.slice(0, -1);
    return p;
  }

  // العمر بيتحسب بتوقيت القاهرة (توقيت الجمهور المستهدف)، مش UTC — عشان اليوم
  // ما يتقدّمش/يتأخر جزء من اليوم لمستخدم في توقيت مختلف.
  function cairoDate(offsetDays) {
    var d = new Date(Date.now() + (offsetDays || 0) * 86400000);
    try {
      return new Intl.DateTimeFormat('en-CA', { timeZone: 'Africa/Cairo' }).format(d);
    } catch (e) {
      return d.toISOString().slice(0, 10);
    }
  }

  function daysSince(iso) {
    if (!iso) return null;
    var then = Date.parse(iso + 'T00:00:00Z');
    if (isNaN(then)) return null;
    var now = Date.parse(cairoDate(0) + 'T00:00:00Z');
    if (isNaN(now)) return null;
    return Math.floor((now - then) / 86400000);
  }

  function render(fact, age) {
    if (document.getElementById(BANNER_ID)) return;
    var host = document.querySelector('main') || document.body;
    if (!host) return;
    var box = document.createElement('div');
    box.id = BANNER_ID;
    box.setAttribute('role', 'note');
    box.style.cssText = 'margin:0 0 18px;padding:12px 14px;border:1px solid #f0b429;' +
      'border-radius:10px;background:#fffbeb;color:#7c4a03;font-size:14px;line-height:1.8;direction:rtl;text-align:right';
    var parts = [];
    parts.push('<b>الرقم في الصفحة دي محتاج مراجعة.</b>');
    parts.push('آخر مطابقة مسجّلة: <b>' + fact.last_verified + '</b> — عدّى ' + age + ' يوم (الحد ' + fact.max_age_days + ').');
    if (fact.source_org) parts.push('المصدر: ' + fact.source_org + '.');
    parts.push('البانر بيفضل ظاهر لحد ما التاريخ يتحدّث من المصدر.');
    box.innerHTML = parts.join(' ');
    host.insertBefore(box, host.firstChild);
  }

  function run(data) {
    if (!data || !data.facts) return;
    var here = norm(location.pathname);
    for (var i = 0; i < data.facts.length; i++) {
      var f = data.facts[i];
      if (f.max_age_days === null || f.max_age_days === undefined) continue;
      var pages = f.pages || [];
      var hit = false;
      for (var j = 0; j < pages.length; j++) {
        if (norm(pages[j]) === here) { hit = true; break; }
      }
      if (!hit) continue;
      var age = daysSince(f.last_verified);
      if (age === null) continue;
      if (age > f.max_age_days) { render(f, age); return; }
      // مطابقة وحديثة: نكمّل نشوف لو فيه حقيقة تانية على نفس الصفحة متقادمة.
      continue;
    }
  }

  function boot() {
    if (typeof fetch !== 'function') return;
    fetch(SRC, { cache: 'no-cache' })
      .then(function (r) { return r.ok ? r.json() : null; })
      .then(run)
      .catch(function () { /* لو الملف مش متاح، منعملش حاجة — الفحص اليومي هو اللي بيمسك */ });
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', boot);
  } else {
    boot();
  }
})();
