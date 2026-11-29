// "Add this app to your phone" bar, shared by Pathway and East Kent Jobs.
// Android/Chrome/Edge: a real Install button. iPhone/iPad: the two Safari steps.
// Hidden when already opened from the home screen, and for 14 days after "Not now".
// Add ?install=1 to the address (the posters do) to show it straight away, even if it was dismissed.
(function () {
  var me = document.currentScript, app = (me && me.dataset.app) || "this app";
  var standalone = window.navigator.standalone || matchMedia("(display-mode: standalone)").matches;
  if (standalone) return;
  var forced = /[?&]install=1\b/.test(location.search);
  var KEY = "installNo:" + app;
  try { if (!forced && Date.now() - (+localStorage.getItem(KEY) || 0) < 14 * 864e5) return; } catch (e) {}
  var ua = navigator.userAgent, ios = /iPhone|iPad|iPod/.test(ua) || (/Macintosh/.test(ua) && navigator.maxTouchPoints > 1);
  var deferred = null;

  var css = document.createElement("style");
  css.textContent = ".inst{position:fixed;left:10px;right:10px;bottom:10px;z-index:9000;max-width:560px;margin:0 auto;background:#0b2a4a;color:#fff;border-radius:16px;padding:14px 16px;box-shadow:0 8px 30px rgba(0,0,0,.35);font:16px/1.4 system-ui,-apple-system,'Segoe UI',Roboto,Arial,sans-serif;display:flex;gap:12px;align-items:flex-start}" +
    ".inst img{width:48px;height:48px;border-radius:11px;flex:0 0 48px}.inst b{display:block;font-size:17px;margin-bottom:2px}" +
    ".inst .row{display:flex;gap:8px;margin-top:10px;flex-wrap:wrap}.inst button{font:inherit;font-weight:800;border-radius:10px;padding:9px 14px;border:0;cursor:pointer}" +
    ".inst .yes{background:#ffdd00;color:#0b0c0c}.inst .no{background:transparent;color:#fff;border:2px solid rgba(255,255,255,.5)}" +
    ".inst .sh{display:inline-block;vertical-align:-4px;width:20px;height:20px}" +
    "@media print{.inst{display:none!important}}";
  document.head.appendChild(css);

  function show(html, withInstall) {
    if (document.querySelector(".inst")) return;
    var icon = (document.querySelector("link[rel=apple-touch-icon]") || {}).href || "";
    var d = document.createElement("div");
    d.className = "inst"; d.setAttribute("role", "dialog"); d.setAttribute("aria-label", "Add " + app + " to your phone");
    d.innerHTML = (icon ? '<img src="' + icon + '" alt="">' : "") + "<div><b>Add " + app + " to your phone</b>" + html +
      '<div class="row">' + (withInstall ? '<button class="yes" type="button">Add to phone</button>' : "") +
      '<button class="no" type="button">' + (withInstall ? "Not now" : "Got it") + "</button></div></div>";
    document.body.appendChild(d);
    var no = d.querySelector(".no"), yes = d.querySelector(".yes");
    no.onclick = function () { try { localStorage.setItem(KEY, Date.now()); } catch (e) {} d.remove(); };
    if (yes) yes.onclick = function () {
      if (!deferred) return;
      deferred.prompt();
      deferred.userChoice.then(function () { deferred = null; d.remove(); });
    };
  }

  if (ios) {
    var share = '<svg class="sh" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-label="Share"><path d="M12 15V3M8 7l4-4 4 4"/><path d="M6 11H5a1 1 0 0 0-1 1v8a1 1 0 0 0 1 1h14a1 1 0 0 0 1-1v-8a1 1 0 0 0-1-1h-1"/></svg>';
    setTimeout(function () {
      show("It opens in one tap, like any app. Tap " + share + " <b style=\"display:inline\">Share</b> at the bottom of Safari, then <b style=\"display:inline\">Add to Home Screen</b>.", false);
    }, forced ? 300 : 2500);
  } else {
    window.addEventListener("beforeinstallprompt", function (e) {
      e.preventDefault(); deferred = e;
      setTimeout(function () { show("It opens in one tap, like any app. It takes up almost no space.", true); }, forced ? 300 : 2500);
    });
    window.addEventListener("appinstalled", function () { var d = document.querySelector(".inst"); if (d) d.remove(); });
  }
})();
