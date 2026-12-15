// R&S website: language and theme memory, phone menu, and copying the contact address.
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
  var mb = document.getElementById('menu-btn');
  var nav = document.getElementById('site-nav');
  if (mb && nav) {
    mb.hidden = false;
    var setOpen = function (open) {
      nav.classList.toggle('open', open);
      mb.setAttribute('aria-expanded', open ? 'true' : 'false');
    };
    mb.addEventListener('click', function () { setOpen(!nav.classList.contains('open')); });
    nav.addEventListener('click', function (e) { if (e.target.closest('a')) setOpen(false); });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && nav.classList.contains('open')) { setOpen(false); mb.focus(); }
    });
    window.addEventListener('resize', function () { if (window.innerWidth > 1060) setOpen(false); });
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
