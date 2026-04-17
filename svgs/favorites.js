/* ─── PMFrame.works · Favorites (localStorage) ─── */
(function() {
  var KEY = 'pmf_favorites';

  function getFavs() {
    try { return JSON.parse(localStorage.getItem(KEY) || '[]'); } catch(e) { return []; }
  }
  function saveFavs(arr) { localStorage.setItem(KEY, JSON.stringify(arr)); }
  function isFav(slug) { return getFavs().indexOf(slug) >= 0; }
  function toggleFav(slug) {
    var favs = getFavs();
    var idx = favs.indexOf(slug);
    if (idx >= 0) favs.splice(idx, 1); else favs.push(slug);
    saveFavs(favs);
    return favs.indexOf(slug) >= 0; // return new state
  }

  // Expose globally
  window.getFavs = getFavs;
  window.saveFavs = saveFavs;
  window.isFav = isFav;
  window.toggleFav = toggleFav;
})();
