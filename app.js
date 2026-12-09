/* أدواتك — دوال مشتركة */
(function () {
  var AR_MONTHS = ['يناير','فبراير','مارس','أبريل','مايو','يونيو','يوليو','أغسطس','سبتمبر','أكتوبر','نوفمبر','ديسمبر'];

  var LANG = ((document.documentElement.getAttribute('lang') || 'ar').toLowerCase().indexOf('en') === 0) ? 'en' : 'ar';
  var EN_MONTHS = ['January','February','March','April','May','June','July','August','September','October','November','December'];

  function n(x, digits) {
    if (x === null || x === undefined || isNaN(x)) return '—';
    var d = typeof digits === 'number' ? digits : 0;
    return Number(x).toLocaleString('en-US', { minimumFractionDigits: d, maximumFractionDigits: d });
  }

  function dateAr(d) {
    return d.getDate() + ' ' + AR_MONTHS[d.getMonth()] + ' ' + d.getFullYear();
  }

  function dateEn(d) {
    return d.getDate() + ' ' + EN_MONTHS[d.getMonth()] + ' ' + d.getFullYear();
  }

  function hijriEn(d) {
    try {
      return new Intl.DateTimeFormat('en-u-ca-islamic-umalqura', {
        day: 'numeric', month: 'long', year: 'numeric'
      }).format(d);
    } catch (e) { return null; }
  }

  function hijriAr(d) {
    try {
      return new Intl.DateTimeFormat('ar-SA-u-ca-islamic-umalqura-nu-latn', {
        day: 'numeric', month: 'long', year: 'numeric'
      }).format(d);
    } catch (e) { return null; }
  }

  function daysBetween(a, b) {
    var ms = Date.UTC(b.getFullYear(), b.getMonth(), b.getDate()) -
             Date.UTC(a.getFullYear(), a.getMonth(), a.getDate());
    return Math.round(ms / 86400000);
  }

  function parseDateInput(v) {
    if (!v) return null;
    var p = v.split('-');
    if (p.length !== 3) return null;
    var d = new Date(Number(p[0]), Number(p[1]) - 1, Number(p[2]));
    if (isNaN(d.getTime())) return null;
    return d;
  }

  function today() {
    var t = new Date();
    return new Date(t.getFullYear(), t.getMonth(), t.getDate());
  }

  function showError(box, msg) {
    box.hidden = false;
    box.className = 'result error';
    box.innerHTML = msg;
  }

  function showResult(box, html) {
    box.hidden = false;
    box.className = 'result';
    box.innerHTML = html;
  }

  window.Adawatik = { n: n, dateAr: dateAr, hijriAr: hijriAr,
                      date: LANG === 'en' ? dateEn : dateAr,
                      hijri: LANG === 'en' ? hijriEn : hijriAr,
                      lang: LANG, daysBetween: daysBetween,
                      parseDateInput: parseDateInput, today: today,
                      showError: showError, showResult: showResult };
})();
