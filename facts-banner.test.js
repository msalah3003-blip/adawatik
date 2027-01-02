#!/usr/bin/env node
/* facts-banner.test.js — اختبار facts-banner.js من غير أي مكتبات.
 *
 *   node facts-banner.test.js
 *
 * بيغطي ٤ حالات، وأهمها التانية: صفحة عليها حقيقتين، الأولى حديثة والتانية قديمة —
 * البانر لازم يظهر بالقديمة. الـ`return` اللي كان برّه الـ`if` كان بيخليها تطلع صفر بانر.
 * أي تعديل على facts-banner.js لازم يشغّل الملف ده قبل الدفع.
 */
'use strict';

const fs = require('fs');
const path = require('path');
const vm = require('vm');

const SRC_PATH = path.join(__dirname, 'facts-banner.js');
const src = fs.readFileSync(SRC_PATH, 'utf8');

function daysAgo(n) {
  return new Date(Date.now() - n * 86400000).toISOString().slice(0, 10);
}

function runScenario(facts, pathname) {
  return new Promise((resolve) => {
    const inserted = [];
    const host = { firstChild: {}, insertBefore: (el) => { inserted.push(el); } };
    const document = {
      readyState: 'complete',
      getElementById: (id) => (id === 'facts-stale-banner' ? (inserted[0] || null) : null),
      querySelector: () => host,
      body: host,
      createElement: () => ({
        id: '', style: { cssText: '' }, innerHTML: '',
        setAttribute: function () {},
      }),
    };
    const data = { facts: facts };
    const ctx = {
      document: document,
      location: { pathname: pathname },
      fetch: () => Promise.resolve({ ok: true, json: () => Promise.resolve(data) }),
      Intl: Intl,
      Date: Date,
      console: console,
    };
    vm.createContext(ctx);
    vm.runInContext(src, ctx);
    setTimeout(() => {
      resolve({ count: inserted.length, text: inserted[0] ? inserted[0].innerHTML : '' });
    }, 80);
  });
}

const PAGE = '/adawatik/currency.html';
const cases = [
  {
    name: 'حقيقة واحدة قديمة → بانر',
    facts: [{ key: 'a', pages: [PAGE], last_verified: daysAgo(40), max_age_days: 7, source_org: 'X' }],
    pathname: PAGE,
    expect: 1,
    mustInclude: 'عدّى 40 يوم',
  },
  {
    name: 'الأولى حديثة والتانية قديمة → بانر بالقديمة (الباج القديم كان بيطلع صفر)',
    facts: [
      { key: 'fresh', pages: [PAGE], last_verified: daysAgo(1), max_age_days: 7, source_org: 'A' },
      { key: 'stale', pages: [PAGE], last_verified: daysAgo(40), max_age_days: 7, source_org: 'B' },
    ],
    pathname: PAGE,
    expect: 1,
    mustInclude: 'المصدر: B',
  },
  {
    name: 'الاتنين حديثين → صفر بانر',
    facts: [
      { key: 'f1', pages: [PAGE], last_verified: daysAgo(1), max_age_days: 7 },
      { key: 'f2', pages: [PAGE], last_verified: daysAgo(2), max_age_days: 7 },
    ],
    pathname: PAGE,
    expect: 0,
  },
  {
    name: 'حقيقة على صفحة تانية → صفر بانر هنا',
    facts: [{ key: 'a', pages: ['/adawatik/x.html'], last_verified: daysAgo(40), max_age_days: 7 }],
    pathname: PAGE,
    expect: 0,
  },
  {
    name: 'حقيقة حيّة (max_age_days=null) → صفر بانر',
    facts: [{ key: 'live', pages: [PAGE], last_verified: daysAgo(99), max_age_days: null, mode: 'live' }],
    pathname: PAGE,
    expect: 0,
  },
];

(async () => {
  let failed = 0;
  for (const c of cases) {
    const got = await runScenario(c.facts, c.pathname);
    const okCount = got.count === c.expect;
    const okText = !c.mustInclude || got.text.indexOf(c.mustInclude) !== -1;
    const ok = okCount && okText;
    if (!ok) failed++;
    console.log((ok ? 'PASS' : 'FAIL') + ' — ' + c.name +
      ' · بانر=' + got.count + ' (متوقع ' + c.expect + ')' +
      (c.mustInclude && !okText ? ' · النص مش فيه: ' + c.mustInclude : ''));
  }
  console.log(failed === 0 ? '\nكله عدّى (' + cases.length + ' حالات).' : '\nفشل ' + failed + ' من ' + cases.length + '.');
  process.exit(failed === 0 ? 0 : 1);
})();
