/**
 * PMFrame.works — Shared Logo Injector
 * Injects the PMFrame.works logo into the nav + rainbow hover easter egg.
 * Usage: <script src="svgs/pmf-logo.js"></script>
 */
(function () {
  // ── Inject styles ──
  var style = document.createElement('style');
  style.textContent = [
    '.nav-logo{font-family:"JetBrains Mono",monospace;font-size:12px;color:var(--ink2,#4a4740);user-select:none;}',
    '.nav-logo .domain-pmf{color:#1a7a4a;font-weight:500;cursor:default;transition:all 0.4s ease;display:inline-block;}',
    '.nav-logo .domain-pmf:hover{',
    '  background:linear-gradient(90deg,#1a7a4a,#2a9d5c,#f5a623,#e8734a,#d94f8c,#7b61ff,#1a7a4a);',
    '  background-size:200% auto;',
    '  -webkit-background-clip:text;background-clip:text;-webkit-text-fill-color:transparent;',
    '  animation:pmf-logo-grad 2s linear infinite;',
    '  transform:scale(1.08);letter-spacing:0.08em;',
    '}',
    '@keyframes pmf-logo-grad{0%{background-position:0% center}100%{background-position:200% center}}',
  ].join('');
  document.head.appendChild(style);

  // ── Inject logo into nav ──
  function inject() {
    var nav = document.querySelector('nav');
    if (!nav || nav.querySelector('.nav-logo')) return;
    var logo = document.createElement('span');
    logo.className = 'nav-logo';
    logo.innerHTML = '<span class="domain-pmf">PMF</span>rame.works';
    // Insert between the back-link and the badge (if badge exists).
    // If badge is nested inside a child element (e.g. .nav-fav-group),
    // walk up to find the direct child of nav to use as reference.
    var badge = nav.querySelector('.nav-badge');
    if (badge) {
      var ref = badge;
      while (ref.parentNode && ref.parentNode !== nav) { ref = ref.parentNode; }
      nav.insertBefore(logo, ref);
    } else {
      nav.appendChild(logo);
    }
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', inject);
  } else {
    inject();
  }
})();
