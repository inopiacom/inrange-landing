// getinrange.ai calculators (B-0749). Everything runs in this browser tab:
// no network requests, no storage, nothing is sent anywhere.
//
// Formulas (sources are cited on each page):
//   mmol/L = mg/dL / 18.0156            (glucose molar mass 180.156 g/mol)
//   GMI (%)        = 3.31 + 0.02392 × mean glucose (mg/dL)    Bergenstal 2018
//   GMI (mmol/mol) = 12.71 + 4.70587 × mean glucose (mmol/L)  Bergenstal 2018
//   eA1C / ADAG (%) = (mean glucose mg/dL + 46.7) / 28.7      Nathan 2008
//   eAG (mg/dL)     = 28.7 × A1C (%) − 46.7                   Nathan 2008
//   NGSP % = 0.09148 × IFCC mmol/mol + 2.152                   IFCC–NGSP master equation (ngsp.org)
//   Ranges: very low <54 (<3.0), low 54–69 (3.0–3.8), in range 70–180 (3.9–10.0),
//   high 181–250 (10.1–13.9), very high >250 (>13.9)          Battelino 2019 / ADA 2026
(function () {
  'use strict';
  var F = 18.0156;
  var lang = (document.documentElement.lang || 'en').slice(0, 2);
  var nf = function (v, d) {
    return new Intl.NumberFormat(lang === 'sv' ? 'sv-SE' : 'en-US', {
      minimumFractionDigits: d, maximumFractionDigits: d
    }).format(v);
  };
  var $ = function (id) { return document.getElementById(id); };
  var num = function (s) {
    if (s == null) return NaN;
    s = String(s).trim().replace(',', '.');
    if (!/^-?\d*\.?\d+$/.test(s)) return NaN;
    return parseFloat(s);
  };
  var text = function (el, key) { return el.getAttribute('data-' + key) || ''; };

  var C = {
    toMmol: function (mg) { return mg / F; },
    toMg: function (mmol) { return mmol * F; },
    gmiPct: function (mg) { return 3.31 + 0.02392 * mg; },
    gmiMmolMol: function (mmol) { return 12.71 + 4.70587 * mmol; },
    adagA1c: function (mg) { return (mg + 46.7) / 28.7; },
    eag: function (a1c) { return 28.7 * a1c - 46.7; },
    pctToIfcc: function (p) { return (p - 2.152) / 0.09148; },
    ifccToPct: function (m) { return 0.09148 * m + 2.152; },
    classify: function (values, unit) {
      // Thresholds in the unit the user typed, so that 10.0 mmol/L and
      // 180 mg/dL are both "in range" (inclusive upper bound).
      var t = unit === 'mmol' ? [3.0, 3.9, 10.0, 13.9] : [54, 70, 180, 250];
      var c = { vlow: 0, low: 0, inr: 0, high: 0, vhigh: 0 };
      values.forEach(function (v) {
        if (v < t[0]) c.vlow++;
        else if (v < t[1]) c.low++;
        else if (v <= t[2]) c.inr++;
        else if (v <= t[3]) c.high++;
        else c.vhigh++;
      });
      return c;
    },
    parseReadings: function (raw, unit) {
      // One value per line, or separated by spaces, semicolons or tabs.
      // Commas separate values, except "5,6" with mmol/L (decimal comma).
      var out = [], bad = 0;
      String(raw).split(/[\s;]+/).forEach(function (tok) {
        if (!tok) return;
        var parts = (unit === 'mmol' && /^\d+,\d+$/.test(tok)) ? [tok] : tok.split(',');
        parts.forEach(function (p) {
          if (!p) return;
          var v = num(p);
          var lo = unit === 'mmol' ? 1.1 : 20, hi = unit === 'mmol' ? 33.3 : 600;
          if (isNaN(v) || v < lo || v > hi) bad++; else out.push(v);
        });
      });
      return { values: out, ignored: bad };
    }
  };
  window.INRANGE_CALC = C; // exposed for the verification probe
  // CSV import for the time in range calculator. The file is read with FileReader in
  // this tab only; nothing is uploaded. Picks the glucose column by header name
  // (sgv, glucose, "historic glucose", glukos ...) or, for headerless exports such as
  // Nightscout entries.csv, the column whose values look most like glucose readings.
  C.parseCsv = function (txt) {
    var lines = String(txt).replace(/\r/g, '').split('\n').filter(function (l) { return l.trim(); });
    if (!lines.length) return null;
    var sample = lines.slice(0, 20).join('\n');
    var delim = ['\t', ';', ','].map(function (d) { return [d, sample.split(d).length]; })
      .sort(function (x, y) { return y[1] - x[1]; })[0][0];
    var rows = lines.map(function (l) { return l.split(delim).map(function (c) { return c.trim().replace(/^"|"$/g, ''); }); });
    var isNum = function (c) { return /^-?\d+([.,]\d+)?$/.test(c); };
    var hIdx = -1;
    for (var i = 0; i < Math.min(rows.length, 15); i++) {
      // A header row is followed by data rows of the same width (skips title lines such as "Glucose Data,Generated on,…").
      if (rows[i + 1] && rows[i + 1].length === rows[i].length &&
          rows[i].some(function (c) { return /glucose|glukos|sgv|blood ?sugar|blodsocker/i.test(c); })) { hIdx = i; break; }
    }
    var col = -1, name = '', unit = '';
    if (hIdx >= 0) {
      var h = rows[hIdx], prefs = [/^sgv$/i, /historic glucose|historisk glukos/i, /glucose value|glukosvärde/i, /^glucose|^glukos/i, /glucose|glukos|blood ?sugar|blodsocker/i];
      for (var p = 0; p < prefs.length && col < 0; p++) {
        for (var j = 0; j < h.length; j++) { if (prefs[p].test(h[j])) { col = j; break; } }
      }
      if (col >= 0) { name = h[col]; unit = /mmol/i.test(name) ? 'mmol' : (/mg/i.test(name) ? 'mgdl' : ''); }
    }
    var body = rows.slice(hIdx + 1);
    if (col < 0) {
      var width = Math.max.apply(null, body.slice(0, 200).map(function (r) { return r.length; }));
      var best = -1, bestScore = 0;
      for (var k = 0; k < width; k++) {
        var vals = body.slice(0, 500).map(function (r) { return r[k]; }).filter(function (c) { return c !== undefined && isNum(c); })
          .map(function (c) { return parseFloat(c.replace(',', '.')); });
        var ok = vals.filter(function (v) { return v >= 1.1 && v <= 600; }).length;
        if (ok > bestScore && ok >= body.slice(0, 500).length * 0.5) { best = k; bestScore = ok; }
      }
      col = best; name = col >= 0 ? '#' + (col + 1) : '';
    }
    if (col < 0) return null;
    var values = [], ignored = 0;
    body.forEach(function (r) {
      var c = r[col];
      if (c === undefined || c === '') return;
      if (isNum(c)) values.push(parseFloat(c.replace(',', '.'))); else ignored++;
    });
    if (!unit) {
      var sorted = values.slice().sort(function (x, y) { return x - y; });
      unit = sorted.length && sorted[Math.floor(sorted.length / 2)] < 33.3 ? 'mmol' : 'mgdl';
    }
    return { values: values, ignored: ignored, column: name, unit: unit };
  };
  // Usage count only (tool name), never the values: see m.js.
  var track = function (tool) { if (window.INRANGE_TRACK) window.INRANGE_TRACK(tool); };

  // ---- mg/dL <-> mmol/L converter -------------------------------------
  var mg = $('conv-mg'), mm = $('conv-mmol');
  if (mg && mm) {
    var lock = false;
    mg.addEventListener('input', function () {
      if (lock) return; var v = num(mg.value); lock = true;
      mm.value = isNaN(v) ? '' : C.toMmol(v).toFixed(1); lock = false;
    });
    [mg, mm].forEach(function (el) { el.addEventListener('change', function () { if (!isNaN(num(el.value))) track('unit-glucose'); }); });
    mm.addEventListener('input', function () {
      if (lock) return; var v = num(mm.value); lock = true;
      mg.value = isNaN(v) ? '' : String(Math.round(C.toMg(v))); lock = false;
    });
  }
  var ap = $('conv-a1c-pct'), am = $('conv-a1c-mmol');
  if (ap && am) {
    var lock2 = false;
    ap.addEventListener('input', function () {
      if (lock2) return; var v = num(ap.value); lock2 = true;
      am.value = isNaN(v) ? '' : String(Math.round(C.pctToIfcc(v))); lock2 = false;
    });
    am.addEventListener('input', function () {
      if (lock2) return; var v = num(am.value); lock2 = true;
      ap.value = isNaN(v) ? '' : C.ifccToPct(v).toFixed(1); lock2 = false;
    });
    [ap, am].forEach(function (el) { el.addEventListener('change', function () { if (!isNaN(num(el.value))) track('unit-a1c'); }); });
  }

  // ---- GMI calculator ----------------------------------------------------
  var gf = $('gmi-form');
  if (gf) {
    gf.addEventListener('submit', function (e) {
      e.preventDefault();
      var unit = $('gmi-unit').value, v = num($('gmi-mean').value), msg = $('gmi-msg');
      var lo = unit === 'mmol' ? 2.8 : 50, hi = unit === 'mmol' ? 22.2 : 400;
      if (isNaN(v) || v < lo || v > hi) {
        msg.textContent = text(gf, 'err').replace('{lo}', nf(lo, unit === 'mmol' ? 1 : 0)).replace('{hi}', nf(hi, unit === 'mmol' ? 1 : 0));
        $('gmi-out').hidden = true; return;
      }
      msg.textContent = '';
      var mgv = unit === 'mmol' ? C.toMg(v) : v, mmv = unit === 'mmol' ? v : C.toMmol(v);
      $('gmi-pct').textContent = nf(C.gmiPct(mgv), 1);
      $('gmi-ifcc').textContent = nf(C.gmiMmolMol(mmv), 0);
      $('gmi-adag').textContent = nf(C.adagA1c(mgv), 1);
      $('gmi-mean-other').textContent = unit === 'mmol' ? nf(mgv, 0) + ' mg/dL' : nf(mmv, 1) + ' mmol/L';
      $('gmi-out').hidden = false;
      track('gmi');
    });
  }
  var ef = $('eag-form');
  if (ef) {
    ef.addEventListener('submit', function (e) {
      e.preventDefault();
      var v = num($('eag-a1c').value), msg = $('eag-msg');
      if (isNaN(v) || v < 4 || v > 15) { msg.textContent = text(ef, 'err'); $('eag-out').hidden = true; return; }
      msg.textContent = '';
      var g = C.eag(v);
      $('eag-mg').textContent = nf(g, 0);
      $('eag-mmol').textContent = nf(C.toMmol(g), 1);
      $('eag-out').hidden = false;
      track('eag');
    });
  }

  // ---- Time in range ------------------------------------------------------
  var tf = $('tir-form');
  if (tf) {
    var file = $('tir-file');
    if (file) {
      file.addEventListener('change', function () {
        var f = file.files && file.files[0], msg = $('tir-file-msg');
        if (!f) return;
        if (f.size > 20 * 1024 * 1024) { msg.textContent = text(tf, 'file-big'); return; }
        var rd = new FileReader();
        rd.onload = function () {
          var r = C.parseCsv(rd.result);
          if (!r || r.values.length < 2) { msg.textContent = text(tf, 'file-none'); return; }
          $('tir-unit').value = r.unit;
          $('tir-readings').value = r.values.map(function (v) { return String(v).replace('.', lang === 'sv' && r.unit === 'mmol' ? ',' : '.'); }).join('\n');
          msg.textContent = text(tf, 'file-ok').replace('{n}', nf(r.values.length, 0)).replace('{col}', r.column)
            .replace('{unit}', r.unit === 'mmol' ? 'mmol/L' : 'mg/dL');
          track('tir-csv');
          tf.requestSubmit ? tf.requestSubmit() : tf.dispatchEvent(new Event('submit', { cancelable: true }));
        };
        rd.readAsText(f);
      });
    }
    tf.addEventListener('submit', function (e) {
      e.preventDefault();
      var unit = $('tir-unit').value, msg = $('tir-msg');
      var p = C.parseReadings($('tir-readings').value, unit);
      if (p.values.length < 2) { msg.textContent = text(tf, 'err'); $('tir-out').hidden = true; return; }
      msg.textContent = p.ignored ? text(tf, 'ignored').replace('{n}', p.ignored) : '';
      var n = p.values.length, c = C.classify(p.values, unit);
      var pc = function (k) { return 100 * c[k] / n; };
      var sum = p.values.reduce(function (a, b) { return a + b; }, 0), mean = sum / n;
      var sd = Math.sqrt(p.values.reduce(function (a, b) { return a + (b - mean) * (b - mean); }, 0) / (n - 1));
      var mgMean = unit === 'mmol' ? C.toMg(mean) : mean;
      var set = function (id, v) { $(id).textContent = v; };
      set('tir-n', nf(n, 0));
      set('tir-in', nf(pc('inr'), 1));
      set('tir-in-2', nf(pc('inr'), 1));
      set('tir-below', nf(pc('vlow') + pc('low'), 1));
      set('tir-vlow', nf(pc('vlow'), 1));
      set('tir-above', nf(pc('high') + pc('vhigh'), 1));
      set('tir-vhigh', nf(pc('vhigh'), 1));
      set('tir-mean', unit === 'mmol' ? nf(mean, 1) + ' mmol/L' : nf(mean, 0) + ' mg/dL');
      set('tir-cv', nf(100 * sd / mean, 1));
      set('tir-gmi', nf(C.gmiPct(mgMean), 1));
      set('tir-hours', hm(24 * c.inr / n));
      var yes = text(tf, 'yes'), no = text(tf, 'no');
      var mark = function (id, ok) { var el = $(id); el.textContent = ok ? yes : no; el.className = ok ? 'ok' : 'no'; };
      mark('tir-t-in', pc('inr') > 70);
      mark('tir-t-below', pc('vlow') + pc('low') < 4);
      mark('tir-t-vlow', pc('vlow') < 1);
      mark('tir-t-above', pc('high') + pc('vhigh') < 25);
      mark('tir-t-vhigh', pc('vhigh') < 5);
      var bar = $('tir-bar');
      ['vlow', 'low', 'inr', 'high', 'vhigh'].forEach(function (k, i) {
        bar.children[i].style.width = pc(k) + '%';
      });
      $('tir-out').hidden = false;
      track('tir');
    });
  }
  function hm(h) {
    var m = Math.round(h * 60);
    return Math.floor(m / 60) + ' h ' + (m % 60) + ' min';
  }
  var hp = $('hours-pct');
  if (hp) {
    var upd = function () {
      var v = num(hp.value);
      $('hours-out').textContent = (isNaN(v) || v < 0 || v > 100) ? '–' : hm(24 * v / 100);
    };
    hp.addEventListener('input', upd); upd();
  }
})();
