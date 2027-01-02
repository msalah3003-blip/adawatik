/* مواقيت الصلاة — حساب فلكي في المتصفح.
   الطريقة: الهيئة المصرية العامة للمساحة — زاوية الفجر ١٩.٥°، العشاء ١٧.٥°، عصر شافعي.
   التوقيت: توقيت مصر الرسمي، بيتحدد من قاعدة بيانات المناطق في المتصفح (بالتوقيت الصيفي لما يكون مطبق). */
(function(){
  var D2R = Math.PI/180;
  function dsin(d){ return Math.sin(d*D2R); }
  function dcos(d){ return Math.cos(d*D2R); }
  function dtan(d){ return Math.tan(d*D2R); }
  function asin(x){ return Math.asin(x)/D2R; }
  function acos(x){ return Math.acos(x)/D2R; }
  function atan2(y,x){ return Math.atan2(y,x)/D2R; }
  function fix(a,b){ a = a - b*Math.floor(a/b); return a < 0 ? a + b : a; }
  function fixAngle(a){ return fix(a,360); }

  function julian(y,m,d){
    if (m <= 2){ y -= 1; m += 12; }
    var A = Math.floor(y/100), B = 2 - A + Math.floor(A/4);
    return Math.floor(365.25*(y+4716)) + Math.floor(30.6001*(m+1)) + d + B - 1524.5;
  }
  function sunPos(jd){
    var D = jd - 2451545.0,
        g = fixAngle(357.529 + 0.98560028*D),
        q = fixAngle(280.459 + 0.98564736*D),
        L = fixAngle(q + 1.915*dsin(g) + 0.020*dsin(2*g)),
        e = 23.439 - 0.00000036*D,
        RA = fixAngle(atan2(dcos(e)*dsin(L), dcos(L))/15),
        decl = asin(dsin(e)*dsin(L)),
        EqT = q/15 - RA;
    if (EqT > 12) EqT -= 24;
    if (EqT < -12) EqT += 24;
    return {decl:decl, eqt:EqT};
  }
  function midDay(jd,t){ var sp = sunPos(jd+t); return fix(12 - sp.eqt, 24); }
  function angleTime(jd,lat,angle,t,dir){
    var sp = sunPos(jd+t), noon = midDay(jd,t),
        x = (-dsin(angle) - dsin(sp.decl)*dsin(lat)) / (dcos(sp.decl)*dcos(lat));
    if (x > 1 || x < -1) return NaN;
    var T = acos(x)/15;
    return noon + (dir === 'ccw' ? -T : T);
  }
  function asrTime(jd,lat,t){
    var sp = sunPos(jd+t), angle = -atan2(1, 1 + dtan(Math.abs(lat - sp.decl)));
    return angleTime(jd,lat,angle,t,'cw');
  }

  /* إزاحة توقيت مصر عن UTC لليوم المطلوب — من بيانات المناطق في المتصفح، فالتوقيت الصيفي بيتحسب لوحده */
  function tzOffset(date, tz){
    try {
      var dtf = new Intl.DateTimeFormat('en-US',{timeZone:tz, hour12:false,
        year:'numeric',month:'2-digit',day:'2-digit',hour:'2-digit',minute:'2-digit',second:'2-digit'});
      var p = {};
      dtf.formatToParts(date).forEach(function(x){ p[x.type] = x.value; });
      var h = p.hour === '24' ? 0 : +p.hour;
      var asUTC = Date.UTC(+p.year, +p.month-1, +p.day, h, +p.minute, +p.second);
      return (asUTC - date.getTime() + date.getMilliseconds())/3600000;
    } catch(e){ return 2; }
  }

  function times(lat,lng,date,tz){
    var y = date.getFullYear(), m = date.getMonth()+1, d = date.getDate();
    var jd = julian(y,m,d) - lng/(15*24);
    var t0 = 0.5;
    var noon = midDay(jd,t0);
    var off = tzOffset(new Date(Date.UTC(y,m-1,d,10,0,0)), tz);
    function adj(tv){ return fix(tv + off - lng/15, 24); }
    return {
      fajr:    adj(angleTime(jd,lat,19.5,t0,'ccw')),
      sunrise: adj(angleTime(jd,lat,0.833,t0,'ccw')),
      dhuhr:   adj(noon),
      asr:     adj(asrTime(jd,lat,t0)),
      maghrib: adj(angleTime(jd,lat,0.833,t0,'cw')),
      isha:    adj(angleTime(jd,lat,17.5,t0,'cw'))
    };
  }

  var AR_MONTHS = ['يناير','فبراير','مارس','أبريل','مايو','يونيو','يوليو','أغسطس','سبتمبر','أكتوبر','نوفمبر','ديسمبر'];
  var AR_DAYS = ['الأحد','الاتنين','الثلاثاء','الأربعاء','الخميس','الجمعة','السبت'];
  var KEYS = ['fajr','sunrise','dhuhr','asr','maghrib','isha'];
  var NAMES = {fajr:'الفجر', sunrise:'الشروق', dhuhr:'الظهر', asr:'العصر', maghrib:'المغرب', isha:'العشاء'};

  function hm(x){
    if (isNaN(x)) return '—';
    var h = Math.floor(x), mi = Math.round((x-h)*60);
    if (mi === 60){ h++; mi = 0; }
    if (h >= 24) h -= 24;
    return h + ':' + (mi < 10 ? '0'+mi : mi);
  }
  function arNum(n){ return Number(n).toLocaleString('ar-EG'); }

  function nowInTz(tz){
    var parts = new Intl.DateTimeFormat('en-CA',{timeZone:tz, hour12:false,
      year:'numeric',month:'2-digit',day:'2-digit',hour:'2-digit',minute:'2-digit'}).formatToParts(new Date());
    var p = {}; parts.forEach(function(x){ p[x.type] = x.value; });
    return {y:+p.year, m:+p.month, d:+p.day, h:(p.hour==='24'?0:+p.hour), mi:+p.minute};
  }

  function render(){
    var el = document.getElementById('pt-app');
    if (!el) return;
    var lat = parseFloat(el.dataset.lat), lng = parseFloat(el.dataset.lng),
        tz = el.dataset.tz || 'Africa/Cairo', city = el.dataset.city || '';
    var now = nowInTz(tz);
    var today = new Date(Date.UTC(now.y, now.m-1, now.d, 12));
    var t = times(lat,lng,today,tz);
    var nowMin = now.h*60 + now.mi;

    /* كروت اليوم */
    var cards = document.getElementById('pt-today');
    var nextKey = null, nextMin = null;
    KEYS.forEach(function(k){
      var m = Math.round(t[k]*60);
      if (m > nowMin && nextKey === null){ nextKey = k; nextMin = m; }
    });
    if (cards){
      cards.innerHTML = KEYS.map(function(k){
        var m = Math.round(t[k]*60), cls = (k === nextKey ? ' pt-on' : '');
        var tag = (k === nextKey ? '<em class="pt-next">الصلاة الجاية</em>' : '');
        return '<div class="pt-card'+cls+'"><small>'+NAMES[k]+'</small><b>'+hm(t[k])+'</b>'+tag+'</div>';
      }).join('');
    }

    /* العدّاد */
    var cd = document.getElementById('pt-count');
    if (cd){
      if (nextKey === null){
        var tt = times(lat,lng,new Date(Date.UTC(now.y, now.m-1, now.d+1, 12)),tz);
        nextKey = 'fajr'; nextMin = Math.round(tt.fajr*60) + 1440;
      }
      var left = nextMin - nowMin;
      cd.innerHTML = 'باقي <b>' + arNum(Math.floor(left/60)) + ' ساعة و' + arNum(left%60) + ' دقيقة</b> على ' + NAMES[nextKey];
    }

    /* جدول الشهر */
    var tbl = document.getElementById('pt-month');
    if (tbl){
      var rows = [], dim = new Date(Date.UTC(now.y, now.m, 0)).getUTCDate();
      for (var d=1; d<=dim; d++){
        var dd = new Date(Date.UTC(now.y, now.m-1, d, 12));
        var x = times(lat,lng,dd,tz);
        var wd = AR_DAYS[dd.getUTCDay()];
        var isToday = (d === now.d);
        rows.push('<tr'+(isToday?' class="pt-today"':'')+'><td>'+d+'</td><td>'+wd+'</td>'+
          KEYS.map(function(k){ return '<td>'+hm(x[k])+'</td>'; }).join('')+'</tr>');
      }
      tbl.innerHTML = '<thead><tr><th>يوم</th><th>اليوم</th>'+KEYS.map(function(k){ return '<th>'+NAMES[k]+'</th>'; }).join('')+'</tr></thead><tbody>'+rows.join('')+'</tbody>';
      var cap = document.getElementById('pt-month-cap');
      if (cap) cap.textContent = 'مواقيت ' + city + ' — ' + AR_MONTHS[now.m-1] + ' ' + now.y;
    }

    var dEl = document.getElementById('pt-date');
    if (dEl) dEl.textContent = AR_DAYS[today.getUTCDay()] + ' ' + arNum(now.d) + ' ' + AR_MONTHS[now.m-1] + ' ' + now.y;
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', render);
  else render();
  window.ptTimes = times; window.ptRender = render;
})();
