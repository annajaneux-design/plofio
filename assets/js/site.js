(function () {
  // Mobile menu
  var btn = document.querySelector('.menu-btn');
  var menu = document.getElementById('site-menu');
  if (btn && menu) {
    btn.addEventListener('click', function () {
      var open = menu.classList.toggle('is-open');
      btn.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && menu.classList.contains('is-open')) {
        menu.classList.remove('is-open');
        btn.setAttribute('aria-expanded', 'false');
        btn.focus();
      }
    });
  }
  // Home hero exercise: a tapped word fills the gap and shows its feedback; every word stays tappable
  var demo = document.querySelector('.hero-demo');
  if (demo) {
    var options = demo.querySelectorAll('.hd-option');
    options.forEach(function (option) {
      option.addEventListener('click', function () {
        var right = option.hasAttribute('data-correct');
        options.forEach(function (o) { o.setAttribute('aria-pressed', o === option ? 'true' : 'false'); });
        demo.classList.toggle('is-right', right);
        demo.classList.toggle('is-wrong', !right);
        demo.querySelector('.hd-gap').textContent = option.dataset.answer;
        demo.querySelector('.hd-text').innerHTML = demo.querySelector('[data-feedback="' + option.dataset.answer + '"]').innerHTML;
      });
    });
  }
  // Trustpilot review button: loads only after a yes in the cookie banner, else the plain link stays
  var tp = document.querySelector('.trustpilot-widget');
  function loadTrustpilot() {
    if (!tp || tp.dataset.loading || !window.hpConsent || !hpConsent.trustpilotOk()) return;
    tp.dataset.loading = '1';
    var s = document.createElement('script');
    s.async = true;
    s.src = 'https://widget.trustpilot.com/bootstrap/v5/tp.widget.bootstrap.min.js';
    document.head.appendChild(s);
  }
  loadTrustpilot();
  document.addEventListener('hp-consent-granted', loadTrustpilot);
  // Footer year
  var y = document.getElementById('year');
  if (y) y.textContent = new Date().getFullYear();
})();
