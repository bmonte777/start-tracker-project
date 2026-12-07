/*
 * Canopus · graphic system "Turned" (D118): display mode.
 *
 * Day (bead-blast), Night (gunmetal, the default) and Red. Red (D7's night mode: red only, dim) puts a dim-red
 * multiply veil over the whole window, live view and pictures included, so it does not spoil dark-adapted eyes.
 * Colours come from tokens.css (copied from docs/style/turned/turned.css). No scene, no ornament here.
 * Loaded in <head> before anything is drawn, so a dark screen never flashes white. The choice is remembered, and on
 * Android passed to the shell so the status bar follows. `?theme=day|night|red` in the address overrides it (screenshots).
 */
(function () {
  var KEY = 'startracker-theme', MODES = ['day', 'night', 'red'];
  var root = document.documentElement;

  function read() {
    var q = /[?&]theme=(day|night|red)/.exec(location.search);
    if (q) return q[1];
    try { var t = localStorage.getItem(KEY); if (MODES.indexOf(t) >= 0) return t; } catch (e) { /* storage blocked */ }
    return 'night';
  }

  var style = document.createElement('style');
  style.textContent =
    '#theme-red{position:fixed;inset:0;z-index:2147483647;pointer-events:none;background:#b80000;mix-blend-mode:multiply;display:none}' +
    'html[data-theme=red] #theme-red{display:block}html[data-theme=red]{background:#000}';
  document.head.appendChild(style);

  var listeners = [];
  function apply(t) {
    root.setAttribute('data-theme', t);
    try { localStorage.setItem(KEY, t); } catch (e) { /* */ }
    try { if (window.StNative && StNative.setTheme) StNative.setTheme(t); } catch (e) { /* */ }
    var set = document.querySelectorAll('.mode button');
    for (var i = 0; i < set.length; i++) set[i].setAttribute('aria-pressed', String(set[i].value === t));
    listeners.forEach(function (f) { f(t); });
  }
  apply(read());

  function frame() {
    var veil = document.createElement('div');
    veil.id = 'theme-red';
    document.body.appendChild(veil);
    apply(read());
  }
  if (document.body) frame(); else document.addEventListener('DOMContentLoaded', frame);

  window.StTheme = { get: read, set: apply, onChange: function (f) { listeners.push(f); } };
})();
