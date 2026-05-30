// Header behaviour: mobile menu toggle + Subjects dropdown.
(function () {
  var header = document.querySelector('.site-header');
  if (!header) return;

  // Mobile hamburger.
  var toggle = header.querySelector('[data-nav-toggle]');
  if (toggle) {
    toggle.addEventListener('click', function () {
      var open = header.classList.toggle('nav-open');
      toggle.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
  }

  // Dropdowns (click to open; close on outside click / Escape).
  var dropdowns = header.querySelectorAll('[data-dropdown]');
  dropdowns.forEach(function (dd) {
    var btn = dd.querySelector('[data-dropdown-btn]');
    btn.addEventListener('click', function (e) {
      e.stopPropagation();
      var open = dd.classList.toggle('open');
      btn.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
  });

  document.addEventListener('click', function (e) {
    dropdowns.forEach(function (dd) {
      if (!dd.contains(e.target)) {
        dd.classList.remove('open');
        var b = dd.querySelector('[data-dropdown-btn]');
        if (b) b.setAttribute('aria-expanded', 'false');
      }
    });
  });
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape') {
      header.classList.remove('nav-open');
      dropdowns.forEach(function (dd) { dd.classList.remove('open'); });
    }
  });
})();
