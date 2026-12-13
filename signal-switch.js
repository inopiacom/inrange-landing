/* B-0840 × B-0832 (Jonas 2026-12-13): Signal-kanalen kan stängas av i
   getinrange.ai/admin › Configuration › Signal channel. Medan den är AV ska
   sidorna bara nämna Telegram. Sidornas grundtext nämner därför bara Telegram;
   den här filen byter till texten med Signal först när servern svarar att
   Signal är PÅ. Fel, timeout eller okänt svar = grundtexten står kvar. */
(function () {
  var URL = "https://api.getinrange.ai/api/v1/channels/config";
  var pending = null;
  function signalOn() {
    if (!pending) {
      pending = fetch(URL, { credentials: "omit", cache: "no-store" })
        .then(function (r) { return r.ok ? r.json() : null; })
        .then(function (j) { return !!(j && j.signal_enabled === true); })
        .catch(function () { return false; });
    }
    return pending;
  }
  // Byt elementets text till `withSignal` om (och bara om) Signal är PÅ.
  window.inrangeSignalText = function (id, withSignal) {
    signalOn().then(function (on) {
      var el = document.getElementById(id);
      if (on && el) { el.textContent = withSignal; el.setAttribute("data-signal", "on"); }
      else if (el) { el.setAttribute("data-signal", "off"); }
    });
  };
})();
