(function () {
  'use strict';

  /* ── Dark mode ── */
  const toggle = document.getElementById('theme-toggle');
  const stored = localStorage.getItem('theme');
  const isDark = stored === 'dark' || (!stored && window.matchMedia('(prefers-color-scheme: dark)').matches);
  if (stored) document.documentElement.setAttribute('data-theme', stored);
  if (toggle) {
    const sunIcon = `<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="theme-icon"><circle cx="12" cy="12" r="5"></circle><line x1="12" y1="1" x2="12" y2="3"></line><line x1="12" y1="21" x2="12" y2="23"></line><line x1="4.22" y1="4.22" x2="5.64" y2="5.64"></line><line x1="18.36" y1="18.36" x2="19.78" y2="19.78"></line><line x1="1" y1="12" x2="3" y2="12"></line><line x1="21" y1="12" x2="23" y2="12"></line><line x1="4.22" y1="19.78" x2="5.64" y2="18.36"></line><line x1="18.36" y1="5.64" x2="19.78" y2="4.22"></line></svg>`;
    const moonIcon = `<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="theme-icon"><path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"></path></svg>`;

    toggle.innerHTML = isDark ? sunIcon : moonIcon;
    toggle.addEventListener('click', function () {
      const cur = document.documentElement.getAttribute('data-theme') || (window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light');
      const next = cur === 'dark' ? 'light' : 'dark';
      document.documentElement.setAttribute('data-theme', next);
      localStorage.setItem('theme', next);
      toggle.innerHTML = next === 'dark' ? sunIcon : moonIcon;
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
