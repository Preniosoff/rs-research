// R&S website: remembers the chosen language and copies the contact address.
(function () {
  var sw = document.querySelectorAll('[data-lang]');
  for (var i = 0; i < sw.length; i++) {
    sw[i].addEventListener('click', function () {
      try { localStorage.setItem('rs-site-lang', this.getAttribute('data-lang')); } catch (e) {}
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
