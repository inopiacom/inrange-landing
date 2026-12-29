// The one place the site's prices live (site-fb-feedback, Jonas 2026-12-29).
//
// These must match App Store Connect. Check with
//   python3.13 ~/tools/appstore/asc_b0205_probe.py
// before changing anything here. Last checked against ASC: 2026-12-29.
//
// Sweden has its own deliberate SEK prices (Jonas 2026-11-01: "svenska priserna
// är så, resten av världen utgår ifrån amerikanska priserna"). Never "tidy" SEK
// to match the USD base. Everyone outside Sweden sees USD, and the App Store
// shows their local price before they buy.
//
// GitHub Pages has no country header, so Sweden is detected in the browser:
// the time zone first (Europe/Stockholm is Sweden only), the browser language
// as a fallback when no time zone is available. ?cc=se or ?cc=us forces one.
// The static HTML holds the price the page expects (USD on /, SEK on /sv/),
// so it still reads correctly without JavaScript.
(function () {
  'use strict';
  var PRICES = {
    us: {
      monthly: '$14.99', yearly: '$119.99',
      monthlyIntro: '$8.99', yearlyIntro: '$89.00'
    },
    se: {
      monthly: '49 kr', yearly: '399 kr',
      monthlyIntro: '29 kr', yearlyIntro: '299 kr'
    }
  };

  function country() {
    try {
      var forced = new URLSearchParams(location.search).get('cc');
      if (forced === 'se' || forced === 'us') return forced;
    } catch (e) { /* old browser: fall through */ }
    var tz = '';
    try { tz = Intl.DateTimeFormat().resolvedOptions().timeZone || ''; } catch (e) { tz = ''; }
    if (tz) return tz === 'Europe/Stockholm' ? 'se' : 'us';
    var langs = navigator.languages || [navigator.language || ''];
    for (var i = 0; i < langs.length; i++) {
      if (/^sv(-|$)/i.test(langs[i] || '')) return 'se';
    }
    return 'us';
  }

  function apply() {
    var cc = country();
    var p = PRICES[cc];
    document.documentElement.setAttribute('data-price-cc', cc);
    var nodes = document.querySelectorAll('[data-price]');
    for (var i = 0; i < nodes.length; i++) {
      var v = p[nodes[i].getAttribute('data-price')];
      if (v) nodes[i].textContent = v;
    }
    // Lines that only make sense for one currency (e.g. "shown in US dollars").
    var only = document.querySelectorAll('[data-price-only]');
    for (var j = 0; j < only.length; j++) {
      only[j].hidden = only[j].getAttribute('data-price-only') !== cc;
    }
  }

  window.INRANGE_PRICES = PRICES;
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', apply);
  else apply();
})();
