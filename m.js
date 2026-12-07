// getinrange.ai visit statistics (B-0749). Cookieless and anonymous.
// Sends one small beacon per page view, per App Store click (with its ct) and per
// calculator use (tool name only, never the values) to Inopia's own server.
// No cookies, no localStorage, no identifiers, no IP or user agent stored.
(function () {
  'use strict';
  // B-0759: an ad or post that links here with ?ct=… or ?utm_source=…&utm_campaign=…
  // carries that campaign on to every App Store link on the page, so App Store
  // Connect counts the install under the ad's campaign (pt/ct) instead of the
  // page placement. First-party only: no cookie, no storage, no identifier.
  var adCt = (function () {
    try {
      var q = new URLSearchParams(location.search);
      var ct = q.get('ct');
      if (!ct) {
        var src = q.get('utm_source'), camp = q.get('utm_campaign');
        if (src || camp) { ct = 'ad-' + (src || 'x') + (camp ? '-' + camp : ''); }
      }
      if (!ct) return null;
      ct = ct.toLowerCase().replace(/[^a-z0-9._-]+/g, '-').slice(0, 40);
      return ct || null;
    } catch (e) { return null; }
  })();
  if (adCt) {
    var retag = function () {
      var links = document.querySelectorAll('a[href*="apps.apple.com"]');
      for (var i = 0; i < links.length; i++) {
        var a = links[i];
        if (/[?&]ct=/.test(a.href)) { a.href = a.href.replace(/([?&]ct=)[^&]*/, '$1' + encodeURIComponent(adCt)); }
        else { a.href = a.href + (a.href.indexOf('?') >= 0 ? '&' : '?') + 'pt=1622438&ct=' + encodeURIComponent(adCt) + '&mt=8'; }
      }
    };
    if (document.readyState === 'loading') { document.addEventListener('DOMContentLoaded', retag); } else { retag(); }
    // Badges some pages write later (appstore.js useStoreBadge) are retagged on click.
    document.addEventListener('click', function (ev) {
      var a = ev.target && ev.target.closest && ev.target.closest('a[href*="apps.apple.com"]');
      if (a && a.href.indexOf('ct=' + encodeURIComponent(adCt)) < 0) { retag(); }
    }, true);
  }
  if (location.hostname !== 'getinrange.ai' && location.hostname !== 'www.getinrange.ai') return;
  var U = 'https://inopia.com/irs/c.php';
  // On the 404 page the missing path is recorded as /404/<path>, so broken inbound links show up in stats.
  var path = (document.documentElement.getAttribute('data-page') === '404' ? '/404' : '') + location.pathname;
  function send(o) {
    o.p = path;
    try {
      var b = new Blob([JSON.stringify(o)], { type: 'text/plain' });
      if (!(navigator.sendBeacon && navigator.sendBeacon(U, b))) {
        fetch(U, { method: 'POST', body: b, mode: 'no-cors', keepalive: true, credentials: 'omit' });
      }
    } catch (e) { /* statistics must never break the page */ }
  }
  var r = '(direct)';
  try {
    if (document.referrer) {
      var h = new URL(document.referrer).hostname.replace(/^www\./, '');
      r = (h === 'getinrange.ai') ? '(internal)' : h;
    }
  } catch (e) { /* keep (direct) */ }
  send({ e: 'pv', r: r });
  document.addEventListener('click', function (ev) {
    var a = ev.target && ev.target.closest && ev.target.closest('a[href*="apps.apple.com"]');
    if (!a) return;
    var m = /[?&]ct=([^&]+)/.exec(a.href);
    send({ e: 'click', k: m ? decodeURIComponent(m[1]) : '(none)' });
  }, true);
  window.INRANGE_TRACK = function (tool) { send({ e: 'calc', k: tool }); };
})();
