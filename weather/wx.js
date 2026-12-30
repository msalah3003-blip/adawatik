/* الطقس — قراءة Open-Meteo وعرضها. بدون مكتبات. */
(function () {
  'use strict';
  var API = 'https://api.open-meteo.com/v1/forecast';
  var CACHE_KEY = 'wx:v1:';
  var TTL = 15 * 60 * 1000;
  var DAYS = ['الأحد', 'الاثنين', 'الثلاثاء', 'الأربعاء', 'الخميس', 'الجمعة', 'السبت'];
  var DIRS = ['شمال', 'شمال شرق', 'شرق', 'جنوب شرق', 'جنوب', 'جنوب غرب', 'غرب', 'شمال غرب'];

  var ICONS = {
    sun: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"><circle cx="12" cy="12" r="4.2"/><path d="M12 2.8v2.3M12 18.9v2.3M2.8 12h2.3M18.9 12h2.3M5.5 5.5l1.6 1.6M16.9 16.9l1.6 1.6M18.5 5.5l-1.6 1.6M7.1 16.9l-1.6 1.6"/></svg>',
    suncloud: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"><circle cx="8.5" cy="8.5" r="3"/><path d="M8.5 3.2v1.3M3.2 8.5h1.3M4.6 4.6l.9.9M12.4 4.6l-.9.9"/><path d="M9 19h8.2a3.1 3.1 0 0 0 .2-6.2 4.2 4.2 0 0 0-8-1A3.6 3.6 0 0 0 9 19z"/></svg>',
    cloud: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"><path d="M7.5 18h9a3.3 3.3 0 0 0 .2-6.6 4.6 4.6 0 0 0-8.8-1.1A3.9 3.9 0 0 0 7.5 18z"/></svg>',
    fog: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"><path d="M7.5 15h9a3.3 3.3 0 0 0 .2-6.6 4.6 4.6 0 0 0-8.8-1.1A3.9 3.9 0 0 0 7.5 15z"/><path d="M5 18.5h14M7 21h10"/></svg>',
    drizzle: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"><path d="M7.5 14h9a3.3 3.3 0 0 0 .2-6.6 4.6 4.6 0 0 0-8.8-1.1A3.9 3.9 0 0 0 7.5 14z"/><path d="M9 17v2M13 17v2M17 17v2"/></svg>',
    rain: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"><path d="M7.5 14h9a3.3 3.3 0 0 0 .2-6.6 4.6 4.6 0 0 0-8.8-1.1A3.9 3.9 0 0 0 7.5 14z"/><path d="M8.5 16.5l-1 3M12 16.5l-1 3M15.5 16.5l-1 3"/></svg>',
    moon: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"><path d="M20 14.5A8.2 8.2 0 0 1 9.5 4a8.5 8.5 0 1 0 10.5 10.5z"/></svg>',
    mooncloud: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"><path d="M17 11.2A5.6 5.6 0 0 1 10.4 4a5.8 5.8 0 1 0 6.6 7.2z"/><path d="M8 20h8.6a2.9 2.9 0 0 0 .2-5.8 4 4 0 0 0-7.6-1A3.4 3.4 0 0 0 8 20z"/></svg>',
    storm: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"><path d="M7.5 13.5h9a3.3 3.3 0 0 0 .2-6.6 4.6 4.6 0 0 0-8.8-1.1A3.9 3.9 0 0 0 7.5 13.5z"/><path d="M12.6 16l-2.2 3.4h2.7l-1.4 3"/></svg>'
  };

  function codeInfo(c) {
    if (c === 0) return { t: 'صافي', i: 'sun' };
    if (c === 1) return { t: 'صافي غالبًا', i: 'sun' };
    if (c === 2) return { t: 'بعض السحب', i: 'suncloud' };
    if (c === 3) return { t: 'غائم', i: 'cloud' };
    if (c === 45 || c === 48) return { t: 'شبورة', i: 'fog' };
    if (c >= 51 && c <= 57) return { t: 'رذاذ', i: 'drizzle' };
    if (c >= 61 && c <= 67) return { t: 'مطر', i: 'rain' };
    if (c >= 71 && c <= 77) return { t: 'ثلج', i: 'rain' };
    if (c >= 80 && c <= 82) return { t: 'زخات مطر', i: 'rain' };
    if (c >= 85 && c <= 86) return { t: 'زخات ثلج', i: 'rain' };
    if (c >= 95) return { t: 'رعد وبرق', i: 'storm' };
    return { t: '—', i: 'cloud' };
  }
  function ic(name) { return ICONS[name] || ICONS.cloud; }
  function nightIcon(name, isDay) {
    if (isDay) return name;
    if (name === 'sun') return 'moon';
    if (name === 'suncloud') return 'mooncloud';
    return name;
  }
  function n0(x) { return (x === null || x === undefined || isNaN(x)) ? '—' : Math.round(x); }
  function n1(x) { return (x === null || x === undefined || isNaN(x)) ? '—' : (Math.round(x * 10) / 10); }
  function hhmm(iso) { return iso && iso.length >= 16 ? iso.slice(11, 16) : '—'; }
  function dayName(dateStr) { var d = new Date(dateStr + 'T00:00:00Z'); return DAYS[d.getUTCDay()]; }
  function dirName(deg) { return DIRS[Math.round(((deg || 0) % 360) / 45) % 8]; }
  function daylight(a, b) {
    if (!a || !b) return '—';
    var m1 = (+a.slice(11, 13)) * 60 + (+a.slice(14, 16)), m2 = (+b.slice(11, 13)) * 60 + (+b.slice(14, 16));
    var d = m2 - m1; if (d < 0) d += 1440;
    return Math.floor(d / 60) + 'س ' + (d % 60) + 'د';
  }
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }

  function cacheGet(key) {
    try {
      var raw = localStorage.getItem(CACHE_KEY + key);
      if (!raw) return null;
      var o = JSON.parse(raw);
      if (!o || !o.at || (Date.now() - o.at) > TTL) return null;
      return o.data;
    } catch (e) { return null; }
  }
  function cacheSet(key, data) {
    try { localStorage.setItem(CACHE_KEY + key, JSON.stringify({ at: Date.now(), data: data })); } catch (e) { }
  }

  function url(lat, lon) {
    return API + '?latitude=' + lat + '&longitude=' + lon +
      '&current=temperature_2m,relative_humidity_2m,apparent_temperature,is_day,precipitation,weather_code,wind_speed_10m,wind_direction_10m' +
      '&hourly=temperature_2m,precipitation_probability,weather_code,is_day' +
      '&daily=weather_code,temperature_2m_max,temperature_2m_min,sunrise,sunset,precipitation_probability_max,wind_speed_10m_max,uv_index_max' +
      '&timezone=Africa%2FCairo&forecast_days=7';
  }

  function getJSON(u) {
    return fetch(u, { mode: 'cors', cache: 'no-store' }).then(function (r) {
      if (!r.ok) throw new Error('HTTP ' + r.status);
      return r.json();
    });
  }

  /* ---------- صفحة محافظة ---------- */
  function renderCity(d) {
    var c = d.current, dy = d.daily, hr = d.hourly;
    var info = codeInfo(c.weather_code);
    var startIdx = 0, i;
    for (i = 0; i < hr.time.length; i++) { if (hr.time[i].slice(0, 13) === c.time.slice(0, 13)) { startIdx = i; break; } }

    var maxRain = 0;
    for (i = startIdx; i < Math.min(startIdx + 24, hr.time.length); i++) {
      if ((hr.precipitation_probability[i] || 0) > maxRain) maxRain = hr.precipitation_probability[i];
    }
    var rainCls = maxRain >= 30 ? 'wx-rain' : 'wx-rain dry';
    var rainTxt = maxRain >= 60 ? 'متوقع مطر النهاردة، فرصة الأمطار توصل ' + maxRain + '٪. خد معاك حاجة.'
      : maxRain >= 30 ? 'فيه فرصة أمطار (' + maxRain + '٪) في الساعات الجاية.'
        : maxRain > 0 ? 'فرصة الأمطار ضعيفة (' + maxRain + '٪).'
          : 'مفيش فرصة أمطار في الـ٢٤ ساعة الجاية.';

    var h = '';
    h += '<div class="wx-card"><div class="wx-now">';
    h += '<span class="wx-ico">' + ic(nightIcon(info.i, c.is_day)) + '</span>';
    h += '<div><div class="wx-big">' + n0(c.temperature_2m) + '°</div>';
    h += '<div class="wx-cond">' + esc(info.t) + ' · حاسس بـ' + n0(c.apparent_temperature) + '°</div>';
    h += '<div class="wx-hl">النهاردة: عظمى ' + n0(dy.temperature_2m_max[0]) + '° · صغرى ' + n0(dy.temperature_2m_min[0]) + '°</div></div></div>';
    h += '<div class="wx-meta">';
    h += '<div>الرطوبة<b>' + n0(c.relative_humidity_2m) + '٪</b></div>';
    h += '<div>الريح<b>' + n1(c.wind_speed_10m) + ' كم/س</b><span style="font-size:13px">' + dirName(c.wind_direction_10m) + '</span></div>';
    h += '<div>أعلى فرصة مطر<b>' + maxRain + '٪</b></div>';
    h += '<div>أشعة فوق بنفسجية<b>' + n1(dy.uv_index_max[0]) + '</b></div>';
    h += '<div>الشروق<b>' + hhmm(dy.sunrise[0]) + '</b></div>';
    h += '<div>الغروب<b>' + hhmm(dy.sunset[0]) + '</b></div>';
    h += '<div>طول النهار<b>' + daylight(dy.sunrise[0], dy.sunset[0]) + '</b></div>';
    h += '</div><div class="' + rainCls + '">' + rainTxt + '</div></div>';

    /* الساعات الجاية */
    h += '<h2>الساعات الجاية</h2><div class="wx-hour">';
    for (i = startIdx; i < Math.min(startIdx + 12, hr.time.length); i++) {
      var hi = codeInfo(hr.weather_code[i]);
      h += '<div><span>' + (i === startIdx ? 'دلوقتي' : hhmm(hr.time[i])) + '</span><b>' + n0(hr.temperature_2m[i]) + '°</b>' +
        ic(nightIcon(hi.i, hr.is_day ? hr.is_day[i] : 1)) + '<i>' + n0(hr.precipitation_probability[i]) + '٪</i></div>';
    }
    h += '</div>';

    /* ٧ أيام */
    h += '<h2>٧ أيام</h2><div class="wx-scroll"><table class="wx-days"><thead><tr><th>اليوم</th><th>الحالة</th><th>العظمى</th><th>الصغرى</th><th>مطر</th></tr></thead><tbody>';
    for (i = 0; i < dy.time.length; i++) {
      var di = codeInfo(dy.weather_code[i]);
      h += '<tr><td class="wx-d">' + (i === 0 ? 'النهاردة' : i === 1 ? 'بكرة' : dayName(dy.time[i])) + '</td>' +
        '<td>' + ic(di.i) + ' ' + esc(di.t) + '</td>' +
        '<td>' + n0(dy.temperature_2m_max[i]) + '°</td>' +
        '<td>' + n0(dy.temperature_2m_min[i]) + '°</td>' +
        '<td class="wx-r">' + n0(dy.precipitation_probability_max[i]) + '٪</td></tr>';
    }
    h += '</tbody></table></div>';

    h += '<div class="wx-src">المصدر: <a href="https://open-meteo.com/" target="_blank" rel="noopener">Open-Meteo</a> (نموذج التوقعات، إحداثيات ' +
      d.latitude + ' · ' + d.longitude + ') · وقت القراءة عند المصدر: <strong>' + hhmm(c.time) + '</strong> بتوقيت القاهرة · الصفحة بتقرا أحدث نسخة كل ما تفتحها، ومش بتحتفظ بأي بيانات عنك.';
    h += '</div>';
    return h;
  }

  /* ---------- الفهرس ---------- */
  function renderHub(list, data) {
    var h = '', i;
    for (i = 0; i < list.length; i++) {
      var g = list[i], d = data[i];
      var t = '—', cl = 'بنحمّل…', ico = 'cloud';
      if (d && d.current) { t = n0(d.current.temperature_2m) + '°'; var ci = codeInfo(d.current.weather_code); cl = ci.t; ico = ci.i; }
      h += '<a class="wx-gov" href="' + g.slug + '.html"><b>' + esc(g.ar) + '</b><span class="t">' + t + '</span><span class="c">' + ic(ico) + ' ' + esc(cl) + '</span></a>';
    }
    return h;
  }

  function fail(el, msg) {
    el.innerHTML = '<div class="wx-card wx-err"><strong>مش قادرين نجيب بيانات الطقس دلوقتي.</strong><br>' +
      esc(msg) + '<br>جرّب تحديث الصفحة، أو افتح <a href="https://open-meteo.com/" target="_blank" rel="noopener">المصدر</a> مباشرة.';
  }

  /* ---------- التشغيل ---------- */
  var cityEl = document.getElementById('wx');
  var hubEl = document.getElementById('wx-hub');

  if (cityEl) {
    var lat = cityEl.getAttribute('data-lat'), lon = cityEl.getAttribute('data-lon'), slug = cityEl.getAttribute('data-slug');
    var cached = cacheGet(slug);
    if (cached) { cityEl.innerHTML = renderCity(cached); }
    getJSON(url(lat, lon)).then(function (d) {
      cacheSet(slug, d);
      cityEl.innerHTML = renderCity(d);
    }).catch(function (e) {
      if (!cached) fail(cityEl, e && e.message ? e.message : 'خطأ في الاتصال');
    });
  }

  if (hubEl) {
    getJSON('cities.json').then(function (list) {
      var la = list.map(function (g) { return g.lat; }).join(','),
        lo = list.map(function (g) { return g.lon; }).join(',');
      var u = API + '?latitude=' + la + '&longitude=' + lo + '&current=temperature_2m,weather_code&timezone=Africa%2FCairo';
      return getJSON(u).then(function (data) {
        hubEl.innerHTML = renderHub(list, data);
      });
    }).catch(function (e) { fail(hubEl, e && e.message ? e.message : 'خطأ في الاتصال'); });
  }
})();
