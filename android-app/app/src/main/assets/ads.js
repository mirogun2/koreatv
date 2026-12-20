(function () {
  'use strict';
  if (window.__koreaAdMonitor) return;
  window.__koreaAdMonitor = true;
  var active = null, lastButton = null;
  var lastCaptionClick = 0;
  function disableCaptions() {
    var toggle = document.querySelector('.ytp-subtitles-button[aria-pressed="true"]');
    if (toggle && Date.now() - lastCaptionClick > 1200) {
      lastCaptionClick = Date.now();
      toggle.click();
      console.info('KTV: captions off');
    }
    var tracks = document.querySelectorAll('video');
    for (var i = 0; i < tracks.length; i++) {
      var items = tracks[i].textTracks;
      for (var j = 0; j < items.length; j++) {
        if (/^(captions|subtitles)$/.test(items[j].kind) && items[j].mode !== 'disabled')
          items[j].mode = 'disabled';
      }
    }
  }
  function restore() {
    if (!active) return;
    var state = active;
    active = lastButton = null;
    try { state.video.playbackRate = state.rate; } catch (_) {}
    state.video.muted = state.muted;
  }
  function update() {
    disableCaptions();
    var ad = document.querySelector('.html5-video-player.ad-showing, .html5-video-player.ad-interrupting');
    var v = ad && ad.querySelector('video');
    if (active && active.video !== v) restore();
    if (!v) return;
    if (!active) {
      active = {video: v, muted: v.muted, rate: v.playbackRate};
      console.info('KTV: ad start');
    }
    if (!v.muted) v.muted = true;
    try { if (v.playbackRate !== 16) v.playbackRate = 16; } catch (_) {}
    var buttons = ad.querySelectorAll('.ytp-ad-skip-button, .ytp-ad-skip-button-modern, .ytp-skip-ad-button, button.ytp-ad-skip-button-slot');
    for (var i = 0; i < buttons.length; i++) {
      var b = buttons[i];
      if (b !== lastButton && !b.disabled && b.getAttribute('aria-disabled') !== 'true' &&
          b.offsetWidth && b.offsetHeight && getComputedStyle(b).visibility === 'visible') {
        lastButton = b;
        b.click();
        console.info('KTV: ad skipped');
        break;
      }
    }
  }
  function start() {
    if (window.top !== window) console.info('KTV: frame monitor');
    var style = document.createElement('style');
    style.textContent = '.ytp-caption-window-container,.ytp-caption-segment,.ytp-caption-window-bottom,.html5-video-player .caption-window{display:none!important}';
    document.head.appendChild(style);
    update();
    new MutationObserver(update).observe(document.documentElement,
      {subtree:true, childList:true, attributes:true, attributeFilter:['class', 'disabled','aria-pressed']});
    setInterval(update, 450);
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start);
  else start();
})();
