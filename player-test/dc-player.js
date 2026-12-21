/* 站內影片播放器：無平台標誌、無觀看數、不連外部統計。
   用法：<div class="dc-player" data-src="影片網址.mp4" data-poster="封面.jpg" data-title="標題"></div>
   再載入本檔即可。點封面才有聲播放；播完或出錯回到封面並發出 dc-player-end 事件。 */
(function () {
  var css = '' +
    '.dc-player{position:relative;width:100%;aspect-ratio:16/9;background:#111;border-radius:8px;overflow:hidden;color:#fff;font-family:inherit}' +
    '.dc-player video{width:100%;height:100%;display:block;background:#000;object-fit:contain}' +
    '.dc-cover{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;background:#222 center/cover no-repeat;cursor:pointer;border:0;padding:0;width:100%}' +
    '.dc-cover::after{content:"";position:absolute;inset:0;background:linear-gradient(transparent 55%,rgba(0,0,0,.65))}' +
    '.dc-play{position:relative;z-index:1;width:68px;height:68px;border-radius:50%;background:rgba(0,0,0,.6);display:flex;align-items:center;justify-content:center}' +
    '.dc-play::before{content:"";margin-left:6px;border-style:solid;border-width:14px 0 14px 24px;border-color:transparent transparent transparent #fff}' +
    '.dc-title{position:absolute;left:12px;right:12px;bottom:10px;z-index:1;font-size:15px;line-height:1.4;text-align:left;text-shadow:0 1px 2px #000}' +
    '.dc-bar{position:absolute;left:0;right:0;bottom:0;display:flex;align-items:center;gap:8px;padding:6px 10px;background:linear-gradient(transparent,rgba(0,0,0,.7));opacity:0;transition:opacity .2s}' +
    '.dc-player.playing:hover .dc-bar,.dc-player.playing.touch .dc-bar,.dc-player.paused .dc-bar{opacity:1}' +
    '.dc-bar button{background:none;border:0;color:#fff;font-size:15px;cursor:pointer;min-width:36px;min-height:36px}' +
    '.dc-bar input[type=range]{flex:1;accent-color:#e33}' +
    '.dc-time{font-size:12px;font-variant-numeric:tabular-nums;white-space:nowrap}' +
    '.dc-msg{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;background:rgba(0,0,0,.75);font-size:14px}';
  var st = document.createElement('style'); st.textContent = css; document.head.appendChild(st);

  function fmt(s) { s = Math.max(0, Math.floor(s || 0)); return Math.floor(s / 60) + ':' + ('0' + s % 60).slice(-2); }

  function build(box) {
    if (box.dataset.ready) return; box.dataset.ready = '1';
    var src = box.dataset.src, poster = box.dataset.poster || '', title = box.dataset.title || '';
    box.innerHTML = '';
    var cover = document.createElement('button');
    cover.className = 'dc-cover'; cover.type = 'button'; cover.setAttribute('aria-label', '播放' + (title ? '：' + title : ''));
    if (poster) cover.style.backgroundImage = 'url("' + poster.replace(/"/g, '%22') + '")';
    var pl = document.createElement('span'); pl.className = 'dc-play'; cover.appendChild(pl);
    if (title) { var t = document.createElement('span'); t.className = 'dc-title'; t.textContent = title; cover.appendChild(t); }
    box.appendChild(cover);

    var v, bar, seek, time, btn, mute;
    function reset(msg) {
      if (v) { v.pause(); v.removeAttribute('src'); v.load(); v.remove(); v = null; }
      if (bar) { bar.remove(); bar = null; }
      box.classList.remove('playing', 'paused');
      cover.style.display = '';
      box.dispatchEvent(new CustomEvent('dc-player-end', { bubbles: true, detail: { reason: msg || 'ended' } }));
    }
    cover.addEventListener('click', function () {
      cover.style.display = 'none';
      v = document.createElement('video');
      v.playsInline = true; v.setAttribute('playsinline', ''); v.preload = 'auto';
      v.setAttribute('controlsList', 'nodownload noplaybackrate noremoteplayback');
      v.disablePictureInPicture = true; v.disableRemotePlayback = true;
      if (poster) v.poster = poster;
      v.src = src;
      v.addEventListener('contextmenu', function (e) { e.preventDefault(); });
      box.insertBefore(v, box.firstChild);

      bar = document.createElement('div'); bar.className = 'dc-bar';
      btn = document.createElement('button'); btn.type = 'button'; btn.textContent = '❚❚'; btn.setAttribute('aria-label', '暫停');
      seek = document.createElement('input'); seek.type = 'range'; seek.min = 0; seek.max = 1000; seek.value = 0; seek.setAttribute('aria-label', '進度');
      time = document.createElement('span'); time.className = 'dc-time'; time.textContent = '0:00';
      mute = document.createElement('button'); mute.type = 'button'; mute.textContent = '🔊'; mute.setAttribute('aria-label', '靜音');
      var fs = document.createElement('button'); fs.type = 'button'; fs.textContent = '⛶'; fs.setAttribute('aria-label', '全螢幕');
      var close = document.createElement('button'); close.type = 'button'; close.textContent = '✕'; close.setAttribute('aria-label', '關閉影片');
      [btn, seek, time, mute, fs, close].forEach(function (n) { bar.appendChild(n); });
      box.appendChild(bar);

      function toggle() { if (v.paused) v.play(); else v.pause(); }
      btn.onclick = toggle;
      v.addEventListener('click', function () { box.classList.add('touch'); toggle(); });
      v.addEventListener('play', function () { box.classList.add('playing'); box.classList.remove('paused'); btn.textContent = '❚❚'; });
      v.addEventListener('pause', function () { box.classList.add('paused'); btn.textContent = '▶'; });
      v.addEventListener('timeupdate', function () {
        if (v.duration) seek.value = v.currentTime / v.duration * 1000;
        time.textContent = fmt(v.currentTime) + ' / ' + fmt(v.duration);
      });
      seek.oninput = function () { if (v.duration) v.currentTime = seek.value / 1000 * v.duration; };
      mute.onclick = function () { v.muted = !v.muted; mute.textContent = v.muted ? '🔇' : '🔊'; };
      fs.onclick = function () {
        if (document.fullscreenElement) document.exitFullscreen();
        else if (box.requestFullscreen) box.requestFullscreen();
        else if (v.webkitEnterFullscreen) v.webkitEnterFullscreen();
      };
      close.onclick = function () { reset('closed'); };
      v.addEventListener('ended', function () { reset('ended'); });
      v.addEventListener('error', function () {
        var m = document.createElement('div'); m.className = 'dc-msg'; m.textContent = '影片暫時無法播放';
        box.appendChild(m); setTimeout(function () { m.remove(); reset('error'); }, 2000);
      });
      var p = v.play(); if (p && p.catch) p.catch(function () { box.classList.add('paused'); });
    });
  }
  function init() { document.querySelectorAll('.dc-player').forEach(build); }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
  window.DCPlayer = { init: init };
})();
