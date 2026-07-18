(function () {
  'use strict';

  /* ── Dark mode ── */
  const toggle = document.getElementById('theme-toggle');
  const stored = localStorage.getItem('theme');
  if (stored) document.documentElement.setAttribute('data-theme', stored);
  if (toggle) {
    toggle.textContent = stored === 'dark' ? '☀️' : '🌙';
    toggle.addEventListener('click', function () {
      const cur = document.documentElement.getAttribute('data-theme');
      const next = cur === 'dark' ? 'light' : 'dark';
      document.documentElement.setAttribute('data-theme', next);
      localStorage.setItem('theme', next);
      toggle.textContent = next === 'dark' ? '☀️' : '🌙';
    });
  }

  /* ── Copy code button ── */
  document.querySelectorAll('pre').forEach(function (pre) {
    var btn = document.createElement('button');
    btn.className = 'copy-btn';
    btn.textContent = 'Copy';
    pre.style.position = 'relative';
    pre.appendChild(btn);
    btn.addEventListener('click', function () {
      var code = pre.querySelector('code');
      var text = code ? code.textContent : pre.textContent;
      navigator.clipboard.writeText(text).then(function () {
        btn.textContent = 'Copied!';
        btn.classList.add('copied');
        setTimeout(function () {
          btn.textContent = 'Copy';
          btn.classList.remove('copied');
        }, 2000);
      });
    });
  });

  /* ── Reading progress ── */
  var bar = document.getElementById('progress-bar');
  if (bar) {
    window.addEventListener('scroll', function () {
      var dh = document.documentElement.scrollHeight - window.innerHeight;
      var pct = dh > 0 ? (window.scrollY / dh) * 100 : 0;
      bar.style.width = pct + '%';
    });
  }

  /* ── Anchor heading links ── */
  document.querySelectorAll('h2, h3, h4').forEach(function (h) {
    var id = h.getAttribute('id');
    if (!id) return;
    var a = document.createElement('a');
    a.className = 'anchor';
    a.href = '#' + id;
    a.textContent = '#';
    a.setAttribute('aria-hidden', 'true');
    h.insertBefore(a, h.firstChild);
    a.addEventListener('click', function (e) {
      e.preventDefault();
      navigator.clipboard.writeText(window.location.href.split('#')[0] + '#' + id);
    });
  });

  /* ── Sidebar TOC highlight ── */
  var tocLinks = document.querySelectorAll('.sidebar-toc nav a');
  if (tocLinks.length) {
    var headings = [];
    tocLinks.forEach(function (a) {
      var id = a.getAttribute('href').replace('#', '');
      var el = document.getElementById(id);
      if (el) headings.push({ el: el, link: a });
    });
    window.addEventListener('scroll', function () {
      var scrollY = window.scrollY;
      var active = null;
      headings.forEach(function (item) {
        if (item.el.offsetTop - 100 <= scrollY) active = item;
      });
      tocLinks.forEach(function (a) { a.classList.remove('active'); });
      if (active) active.link.classList.add('active');
    });
  }
})();
