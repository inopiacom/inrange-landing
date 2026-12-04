// getinrange.ai visit statistics (B-0749). Cookieless and anonymous.
// Sends one small beacon per page view, per App Store click (with its ct) and per
// calculator use (tool name only, never the values) to Inopia's own server.
// No cookies, no localStorage, no identifiers, no IP or user agent stored.
(function () {
  'use strict';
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
