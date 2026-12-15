// R&S website: remembers the chosen language and theme, and copies the contact address.
(function () {
  var sw = document.querySelectorAll('[data-lang]');
  for (var i = 0; i < sw.length; i++) {
    sw[i].addEventListener('click', function () {
      try { localStorage.setItem('rs-site-lang', this.getAttribute('data-lang')); } catch (e) {}
    });
  }
  var root = document.documentElement;
  var tb = document.getElementById('theme-btn');
  if (tb) {
    tb.hidden = false;
    tb.setAttribute('aria-pressed', root.getAttribute('data-theme') === 'dark' ? 'true' : 'false');
    tb.addEventListener('click', function () {
      var dark = root.getAttribute('data-theme') !== 'dark';
      if (dark) root.setAttribute('data-theme', 'dark'); else root.removeAttribute('data-theme');
      tb.setAttribute('aria-pressed', dark ? 'true' : 'false');
      try { localStorage.setItem('rs-site-theme', dark ? 'dark' : 'light'); } catch (e) {}
    });
  }
  var b = document.getElementById('copy-mail');
  var out = document.getElementById('copy-done');
  if (b && navigator.clipboard) {
    b.hidden = false;
    b.addEventListener('click', function () {
      navigator.clipboard.writeText(b.getAttribute('data-mail')).then(function () {
        if (out) out.textContent = b.getAttribute('data-done');
      });
    });
  }
})();
