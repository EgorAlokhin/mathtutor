// Turn any [data-desmos] element into a live, interactive Desmos calculator.
// Used by both the tutor (chat.js inserts these) and the pre-made guides (rendered
// server-side). Degrades gracefully when the Desmos library/key is unavailable.
(function () {
  function makeCalc(el, spec) {
    var type = (spec.type || '2d').toLowerCase();
    var holder = document.createElement('div');
    holder.className = 'desmos-holder';
    el.innerHTML = '';
    if (spec.title) {
      var cap = document.createElement('div');
      cap.className = 'desmos-title';
      cap.textContent = spec.title;
      el.appendChild(cap);
    }
    el.appendChild(holder);

    if (typeof Desmos === 'undefined') {
      var note = document.createElement('div');
      note.className = 'notice notice-warn';
      note.textContent =
        'Interactive graph unavailable (Desmos not loaded). Expressions: ' +
        (spec.expressions || []).map(function (e) { return e.latex; }).join(', ');
      el.appendChild(note);
      return;
    }

    var opts = { expressionsCollapsed: true, settingsMenu: false, border: false };
    var calc;
    try {
      if (type === '3d' && Desmos.Calculator3D) {
        calc = Desmos.Calculator3D(holder, opts);
      } else {
        calc = Desmos.GraphingCalculator(holder, opts);
      }
    } catch (e) {
      calc = Desmos.GraphingCalculator(holder, opts);
    }
    (spec.expressions || []).forEach(function (expr, i) {
      try { calc.setExpression(Object.assign({ id: 'e' + i }, expr)); } catch (e) {}
    });
  }

  function renderAll(root) {
    (root || document).querySelectorAll('[data-desmos]:not([data-rendered])').forEach(function (el) {
      el.setAttribute('data-rendered', '1');
      var raw = el.getAttribute('data-desmos');
      var spec;
      try { spec = JSON.parse(raw); } catch (e) { return; }
      makeCalc(el, spec);
    });
  }

  window.MathTutorDesmos = { renderAll: renderAll };
  document.addEventListener('DOMContentLoaded', function () { renderAll(document); });
})();
