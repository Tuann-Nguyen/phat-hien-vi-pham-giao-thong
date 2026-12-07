const $ = id => document.getElementById(id);

let savedConfig = null;
const state = {
  pilots: [],
  config: null,
  video: null,
  job: null,
  jobs: [],
  events: [],
  selectedEventId: null,
  image: null,
  draw: null,
  points: [],
  pilotActive: false,
  pollErrors: 0,
};

const escapeHTML = s => String(s ?? '').replace(/[&<>"']/g, c => (
  { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]
));

async function api(path, options = {}) {
  const r = await fetch(path, options);
  if (!r.ok) {
    let d;
    try {
      d = await r.json();
    } catch {
      d = { detail: r.statusText };
    }
    throw Error(typeof d.detail === 'string' ? d.detail : JSON.stringify(d.detail));
  }
  return r.json();
}

function notify(message, type = false) {
  const el = $('message');
  el.hidden = false;
  el.textContent = message;
  el.classList.remove('error', 'warn');
  if (type === true || type === 'error') el.classList.add('error');
  else if (type === 'warn') el.classList.add('warn');
}

function formatTime(sec) {
  if (!Number.isFinite(sec) || sec < 0) return '00:00.0';
  const m = Math.floor(sec / 60);
  const s = (sec % 60).toFixed(1).padStart(4, '0');
  return `${String(m).padStart(2, '0')}:${s}`;
}

function kindLabel(kind) {
  return kind === 'red_light' ? 'Nghi vượt đèn đỏ' : 'Nghi đi ngược chiều';
}

const reviewLabels = {
  pending: 'Chờ xem lại',
  confirmed: 'Đã xác nhận',
  rejected: 'Đã bác bỏ',
};

const jobStatusLabels = {
  queued: 'Đang chờ',
  running: 'Đang xử lý',
  completed: 'Hoàn tất',
  failed: 'Xử lý thất bại',
  interrupted: 'Đã gián đoạn',
};

function createDualSyncPlayer(prefix, options = {}) {
  const srcVideo = $(`${prefix}-src-video`);
  const outVideo = $(`${prefix}-out-video`);
  const srcEmpty = $(`${prefix}-src-empty`);
  const outEmpty = $(`${prefix}-out-empty`);
  const srcMeta = $(`${prefix}-src-meta`);
  const outMeta = $(`${prefix}-out-meta`);
  const outTitle = $(`${prefix}-out-title`);
  const outHint = $(`${prefix}-out-hint`);
  const playBtn = $(`${prefix}-play`);
  const seekBar = $(`${prefix}-seek`);
  const timeReadout = $(`${prefix}-time`);
  const rateSelect = $(`${prefix}-rate`);
  const syncBtn = $(`${prefix}-sync`);
  const loopBtn = $(`${prefix}-loop`);
  const driftEl = $(`${prefix}-drift`);
  const statusBadge = $(`${prefix}-sync-badge`);
  const scanWrap = $(`${prefix}-out-progress-wrap`);
  const scanFill = $(`${prefix}-out-scan-fill`);
  const scanText = $(`${prefix}-out-scan-text`);

  let srcUrl = '';
  let outUrl = '';
  let loopEnabled = true;
  let isSyncing = false;
  let syncLockTimer = null;
  let scrubbing = false;
  let lastDriftFix = 0;

  [srcVideo, outVideo].forEach(v => {
    v.muted = true;
    v.playsInline = true;
  });

  function withSyncLock(fn) {
    clearTimeout(syncLockTimer);
    isSyncing = true;
    try {
      fn();
    } finally {
      syncLockTimer = setTimeout(() => {
        isSyncing = false;
      }, 90);
    }
  }

  function hasSrc() { return Boolean(srcUrl); }
  function hasOut() { return Boolean(outUrl); }
  function loadedVideos() {
    const list = [];
    if (hasSrc()) list.push(srcVideo);
    if (hasOut()) list.push(outVideo);
    return list;
  }

  function leaderVideo() {
    if (hasSrc()) return srcVideo;
    if (hasOut()) return outVideo;
    return null;
  }

  function totalDuration() {
    const durations = loadedVideos()
      .map(v => v.duration)
      .filter(d => Number.isFinite(d) && d > 0);
    return durations.length ? Math.min(...durations) : 0;
  }

  function setBadge(text, variant = 'pill-muted') {
    if (!statusBadge) return;
    statusBadge.textContent = text;
    statusBadge.className = `pill ${variant}`;
  }

  function updateControlsState() {
    const loaded = loadedVideos();
    const both = hasSrc() && hasOut();
    const anyPlaying = loaded.some(v => !v.paused && !v.ended);
    const dur = totalDuration();

    playBtn.disabled = loaded.length === 0;
    playBtn.textContent = anyPlaying
      ? (both ? '⏸ Tạm dừng đồng bộ' : '⏸ Tạm dừng')
      : (both ? '▶ Phát đồng bộ' : '▶ Phát video');

    seekBar.disabled = loaded.length === 0 || dur <= 0;
    if (dur > 0) seekBar.max = String(dur);
    rateSelect.disabled = loaded.length === 0;
    syncBtn.disabled = !both;
  }

  function refreshHud() {
    const lead = leaderVideo();
    const cur = lead && Number.isFinite(lead.currentTime) ? lead.currentTime : 0;
    const dur = totalDuration();
    if (!scrubbing && dur > 0) {
      seekBar.value = String(Math.min(dur, cur));
    } else if (!dur) {
      seekBar.value = '0';
    }
    timeReadout.textContent = `${formatTime(cur)} / ${formatTime(dur)}`;

    if (hasSrc() && hasOut()) {
      const diff = Math.abs((srcVideo.currentTime || 0) - (outVideo.currentTime || 0));
      driftEl.textContent = `±${diff.toFixed(2)}s`;
    } else {
      driftEl.textContent = '±0.00s';
    }

    if (typeof options.onTimeTick === 'function') {
      options.onTimeTick(cur, hasSrc() && hasOut());
    }
    updateControlsState();
  }

  function clampForVideo(v, t) {
    if (Number.isFinite(v.duration) && v.duration > 0) {
      return Math.max(0, Math.min(t, Math.max(0, v.duration - 0.02)));
    }
    return Math.max(0, t);
  }

  function waitReady(video, timeoutMs = 3000) {
    if (video.readyState >= 2) return Promise.resolve();
    return new Promise(resolve => {
      let done = false;
      const finish = () => {
        if (done) return;
        done = true;
        video.removeEventListener('canplay', finish);
        video.removeEventListener('loadeddata', finish);
        clearTimeout(timer);
        resolve();
      };
      const timer = setTimeout(finish, timeoutMs);
      video.addEventListener('canplay', finish, { once: true });
      video.addEventListener('loadeddata', finish, { once: true });
    });
  }

  async function playSynced(startTime = null) {
    const list = loadedVideos();
    if (!list.length) return;

    await Promise.allSettled(list.map(v => waitReady(v)));
    if (list.length !== loadedVideos().length) return;

    const dur = totalDuration();
    const rate = Number(rateSelect.value) || 1;
    let target = startTime;
    if (target === null) {
      const lead = leaderVideo();
      target = lead ? lead.currentTime : 0;
      if (dur > 0 && target >= dur - 0.08) target = 0;
    }

    withSyncLock(() => {
      for (const v of list) {
        v.muted = true;
        v.playbackRate = rate;
        const clamped = clampForVideo(v, target);
        if (Math.abs((v.currentTime || 0) - clamped) > 0.04) {
          v.currentTime = clamped;
        }
      }
    });

    await Promise.allSettled(list.map(v => v.play()));
    if (hasSrc() && hasOut()) {
      setBadge('Đang phát đồng bộ 2 video', 'pill-live');
    } else if (hasSrc()) {
      setBadge('Đang phát video gốc', 'pill-muted');
    }
    refreshHud();
  }

  function pauseAll() {
    const list = loadedVideos();
    if (!list.length) return;
    withSyncLock(() => {
      for (const v of list) v.pause();
    });
    if (hasSrc() && hasOut()) setBadge('Tạm dừng đồng bộ', 'pill-muted');
    refreshHud();
  }

  function seekBoth(seconds, shouldPlay = false) {
    const list = loadedVideos();
    if (!list.length) return;
    withSyncLock(() => {
      for (const v of list) {
        v.currentTime = clampForVideo(v, seconds);
      }
    });
    refreshHud();
    if (shouldPlay) playSynced(seconds);
  }

  function attachVideoSync(primary, partner, role) {
    primary.addEventListener('loadedmetadata', () => {
      if (hasSrc() && hasOut()) {
        withSyncLock(() => {
          partner.currentTime = clampForVideo(partner, primary.currentTime || 0);
        });
      }
      refreshHud();
    });

    primary.addEventListener('play', () => {
      if (isSyncing) return;
      const partnerLoaded = role === 'src' ? hasOut() : hasSrc();
      if (partnerLoaded && partner.paused) {
        withSyncLock(() => {
          partner.muted = true;
          partner.playbackRate = primary.playbackRate;
          partner.currentTime = clampForVideo(partner, primary.currentTime || 0);
          partner.play().catch(() => {});
        });
      }
      if (hasSrc() && hasOut()) setBadge('Đang phát đồng bộ 2 video', 'pill-live');
      refreshHud();
    });

    primary.addEventListener('pause', () => {
      if (isSyncing) return;
      const partnerLoaded = role === 'src' ? hasOut() : hasSrc();
      if (partnerLoaded && !partner.paused && !primary.ended) {
        withSyncLock(() => partner.pause());
      }
      refreshHud();
    });

    primary.addEventListener('seeking', () => {
      if (isSyncing) return;
      const partnerLoaded = role === 'src' ? hasOut() : hasSrc();
      if (partnerLoaded) {
        withSyncLock(() => {
          partner.currentTime = clampForVideo(partner, primary.currentTime || 0);
        });
      }
      refreshHud();
    });

    primary.addEventListener('ratechange', () => {
      if (isSyncing) return;
      rateSelect.value = String(primary.playbackRate);
      const partnerLoaded = role === 'src' ? hasOut() : hasSrc();
      if (partnerLoaded) {
        withSyncLock(() => {
          partner.playbackRate = primary.playbackRate;
        });
      }
    });

    primary.addEventListener('ended', () => {
      if (loopEnabled && loadedVideos().length) {
        playSynced(0);
      } else {
        pauseAll();
      }
    });

    primary.addEventListener('timeupdate', () => {
      if (role === 'src' || !hasSrc()) refreshHud();
      if (!isSyncing && hasSrc() && hasOut() && !srcVideo.paused && !outVideo.paused) {
        const now = performance.now();
        if (now - lastDriftFix > 220) {
          const drift = Math.abs(srcVideo.currentTime - outVideo.currentTime);
          if (drift > 0.18 && !srcVideo.seeking && !outVideo.seeking) {
            lastDriftFix = now;
            withSyncLock(() => {
              outVideo.currentTime = clampForVideo(outVideo, srcVideo.currentTime);
            });
          }
        }
      }
    });
  }

  attachVideoSync(srcVideo, outVideo, 'src');
  attachVideoSync(outVideo, srcVideo, 'out');

  playBtn.onclick = () => {
    const anyPlaying = loadedVideos().some(v => !v.paused && !v.ended);
    if (anyPlaying) pauseAll();
    else playSynced();
  };

  syncBtn.onclick = () => {
    if (!hasSrc() || !hasOut()) return;
    seekBoth(srcVideo.currentTime || 0, false);
    notify('Đã đồng bộ lại thời điểm hai video.');
  };

  loopBtn.onclick = () => {
    loopEnabled = !loopEnabled;
    loopBtn.classList.toggle('active', loopEnabled);
    loopBtn.setAttribute('aria-pressed', String(loopEnabled));
  };

  rateSelect.onchange = () => {
    const rate = Number(rateSelect.value) || 1;
    withSyncLock(() => {
      for (const v of loadedVideos()) v.playbackRate = rate;
    });
  };

  seekBar.addEventListener('input', () => {
    scrubbing = true;
    const t = Number(seekBar.value) || 0;
    timeReadout.textContent = `${formatTime(t)} / ${formatTime(totalDuration())}`;
  });
  seekBar.addEventListener('change', () => {
    scrubbing = false;
    seekBoth(Number(seekBar.value) || 0, false);
  });

  function setMediaElement(videoEl, emptyEl, currentUrl, nextUrl) {
    if (nextUrl === currentUrl && nextUrl) return nextUrl;
    if (!nextUrl) {
      videoEl.pause();
      videoEl.removeAttribute('src');
      videoEl.load();
      emptyEl.hidden = false;
      return '';
    }
    videoEl.src = nextUrl;
    videoEl.load();
    emptyEl.hidden = true;
    return nextUrl;
  }

  return {
    setSource(url, metaText = '') {
      srcUrl = setMediaElement(srcVideo, srcEmpty, srcUrl, url || '');
      if (srcMeta) srcMeta.textContent = metaText || (srcUrl ? 'Nguồn gốc' : 'Chưa có nguồn');
      if (hasSrc() && hasOut()) setBadge('Sẵn sàng phát song song 2 video', 'pill-live');
      else if (hasSrc()) setBadge('Đã nạp video gốc', 'pill-muted');
      else setBadge('Chờ video', 'pill-muted');
      refreshHud();
    },

    clearOutput(title = 'Sẵn sàng nhận diện AI', hint = 'Bấm "Phân tích & Phát song song" để xem nhận diện vi phạm chạy cùng lúc', metaText = 'Chưa xử lý') {
      outUrl = setMediaElement(outVideo, outEmpty, outUrl, '');
      if (outMeta) outMeta.textContent = metaText;
      if (outTitle) outTitle.textContent = title;
      if (outHint) outHint.textContent = hint;
      if (scanWrap) scanWrap.hidden = true;
      if (hasSrc()) setBadge('Đã nạp video gốc', 'pill-muted');
      else setBadge('Chờ video', 'pill-muted');
      refreshHud();
    },

    setProcessing(progress = 0, detailText = 'Đang chạy nhận diện phương tiện và quy tắc vi phạm…') {
      outUrl = setMediaElement(outVideo, outEmpty, outUrl, '');
      const pct = Math.max(0, Math.min(100, Math.round((progress || 0) * 100)));
      if (outTitle) outTitle.textContent = 'Đang phân tích khung hình…';
      if (outHint) outHint.textContent = detailText;
      if (outMeta) outMeta.textContent = `${pct}% hoàn tất`;
      if (scanWrap && scanFill && scanText) {
        scanWrap.hidden = false;
        scanFill.style.width = `${pct}%`;
        scanText.textContent = `${pct}%`;
      }
      setBadge(`Đang phân tích (${pct}%)`, 'pill-running');
      refreshHud();
    },

    setOutput(url, metaText = 'Video nhận diện AI') {
      if (scanWrap) scanWrap.hidden = true;
      outUrl = setMediaElement(outVideo, outEmpty, outUrl, url || '');
      if (outMeta) outMeta.textContent = metaText;
      if (hasSrc() && hasOut()) setBadge('Sẵn sàng phát song song 2 video', 'pill-live');
      refreshHud();
    },

    startSyncedFromStart() {
      return playSynced(0);
    },

    jumpAndPlay(seconds) {
      return playSynced(Math.max(0, seconds));
    },

    pauseAll,
    hasBoth: () => hasSrc() && hasOut(),
  };
}

let wsEventsForTimeline = [];

function highlightActiveTimelineChips(currentSec) {
  document.querySelectorAll('#ws-events-strip .timeline-chip').forEach(btn => {
    const ts = Number(btn.dataset.ts);
    const active = Number.isFinite(ts) && currentSec >= Math.max(0, ts - 1.2) && currentSec <= ts + 2.2;
    btn.classList.toggle('active', active);
  });
}

const wsPlayer = createDualSyncPlayer('ws', {
  onTimeTick: (cur, bothReady) => {
    if (bothReady && wsEventsForTimeline.length) highlightActiveTimelineChips(cur);
  },
});

const resPlayer = createDualSyncPlayer('res');

function renderWorkspaceTimeline(events) {
  wsEventsForTimeline = events || [];
  const strip = $('ws-events-strip');
  if (!events || !events.length) {
    strip.hidden = false;
    strip.innerHTML = '<span class="muted">Không ghi nhận cảnh báo vượt đèn đỏ hay đi ngược chiều trong lần chạy này.</span>';
    return;
  }
  strip.hidden = false;
  strip.innerHTML = `<span class="muted">Nhảy tới sự kiện trên cả 2 video:</span>` + events.map(e => (
    `<button type="button" class="timeline-chip ${escapeHTML(e.kind)}" data-ts="${e.timestamp}">` +
    `${kindLabel(e.kind)} · Xe #${e.track_id} · ${e.timestamp.toFixed(2)}s` +
    `</button>`
  )).join('');

  strip.querySelectorAll('.timeline-chip').forEach(btn => {
    btn.onclick = () => {
      const ts = Number(btn.dataset.ts) || 0;
      wsPlayer.jumpAndPlay(Math.max(0, ts - 1.2));
    };
  });
}

function showPage(name) {
  document.querySelectorAll('.page').forEach(p => { p.hidden = p.id !== name; });
  document.querySelectorAll('.tab').forEach(b => b.classList.toggle('active', b.dataset.page === name));
  if (name === 'results') {
    wsPlayer.pauseAll();
    loadResults().catch(e => notify(e.message, true));
  } else {
    resPlayer.pauseAll();
  }
}

document.querySelectorAll('.tab').forEach(b => {
  b.onclick = () => showPage(b.dataset.page);
});

$('ws-open-results').onclick = () => showPage('results');

function readConfig() {
  return JSON.parse($('config').value);
}

function syncConfig() {
  const selectedZone = $('zone-select').value;
  const selectedSignal = $('signal-select').value;
  const zones = state.config.zones || [];
  const signals = state.config.signals || [];
  $('calibration-notice').textContent = state.config.detection_only
    ? 'Chỉ nhận diện/theo dõi: chưa áp dụng quy tắc vi phạm. Muốn phân tích vi phạm phải xác minh camera và bổ sung vùng, hướng, đèn phù hợp.'
    : 'Hiệu chỉnh vùng, hướng đường, vạch dừng và đèn đúng theo camera trước khi chạy.';
  document.querySelectorAll('[data-draw]').forEach(b => {
    b.disabled = Boolean(state.config.detection_only);
  });
  $('config').value = JSON.stringify(state.config, null, 2);
  $('zone-select').innerHTML = zones.map(z => `<option>${escapeHTML(z.id)}</option>`).join('');
  if (zones.some(z => z.id === selectedZone)) $('zone-select').value = selectedZone;
  $('signal-select').innerHTML = signals.map(s => `<option>${escapeHTML(s.id)}</option>`).join('');
  if (signals.some(s => s.id === selectedSignal)) $('signal-select').value = selectedSignal;
  drawScene();
}

function drawSignalDetail() {
  const panel = $('signal-detail');
  const selected = (state.config?.signals || []).find(s => s.id === $('signal-select').value);
  panel.hidden = true;
  if (!selected || !state.image || state.config.detection_only) return;
  const image = state.image;
  const [x1, y1, x2, y2] = selected.roi;
  if (![x1, y1, x2, y2].every(v => Number.isFinite(v) && v >= 0 && v <= 1) || x1 >= x2 || y1 >= y2) return;
  const x = Math.floor(x1 * image.width);
  const y = Math.floor(y1 * image.height);
  const w = Math.max(1, Math.floor(x2 * image.width) - x);
  const h = Math.max(1, Math.floor(y2 * image.height) - y);
  const crop = $('signal-crop');
  const scale = Math.min(5, 240 / w, 160 / h);
  crop.width = Math.max(1, Math.round(w * scale));
  crop.height = Math.max(1, Math.round(h * scale));
  const ctx = crop.getContext('2d');
  ctx.imageSmoothingEnabled = false;
  ctx.drawImage(image, x, y, w, h, 0, 0, crop.width, crop.height);
  const zones = (state.config.zones || []).filter(z => z.signal_id === selected.id).map(z => z.id);
  const linked = zones.length ? zones.join(', ') : 'chưa gắn vùng đường';
  $('signal-caption').textContent = `Đèn ${selected.id} · ${w} × ${h} px · ${linked}`;
  panel.hidden = false;
}

$('signal-select').onchange = drawSignalDetail;

let previewVersion = 0;

function clearPreview() {
  previewVersion++;
  state.image = null;
  $('canvas-empty').hidden = false;
  drawScene();
  return previewVersion;
}

function loadPreview(url, version) {
  const image = new Image();
  image.onload = () => {
    if (version !== previewVersion) return;
    state.image = image;
    $('scene').width = image.width;
    $('scene').height = image.height;
    $('canvas-empty').hidden = true;
    drawScene();
  };
  image.onerror = () => {
    if (version === previewVersion) notify('Không đọc được khung xem trước của video.', true);
  };
  image.src = url;
}

function drawScene() {
  drawSignalDetail();
  const c = $('scene');
  const ctx = c.getContext('2d');
  ctx.fillStyle = '#132220';
  ctx.fillRect(0, 0, c.width, c.height);
  if (state.image) ctx.drawImage(state.image, 0, 0, c.width, c.height);
  const p = point => [point[0] * c.width, point[1] * c.height];

  function line(points, color, close = false) {
    if (!points?.length) return;
    ctx.strokeStyle = color;
    ctx.lineWidth = 3;
    ctx.beginPath();
    points.forEach((pt, i) => {
      const [x, y] = p(pt);
      if (i) ctx.lineTo(x, y);
      else ctx.moveTo(x, y);
    });
    if (close) ctx.closePath();
    ctx.stroke();
  }

  if (state.config) {
    for (const z of (state.config.zones || [])) {
      line(z.polygon, '#6ee7b7', true);
      line(z.stop_line, '#fcd34d');
      const x = z.polygon.reduce((s, pt) => s + pt[0], 0) / z.polygon.length;
      const y = z.polygon.reduce((s, pt) => s + pt[1], 0) / z.polygon.length;
      const v = z.allowed_direction;
      const n = Math.hypot(...v) || 1;
      line([[x, y], [x + (v[0] / n) * 0.09, y + (v[1] / n) * 0.09]], '#60a5fa');
      ctx.fillStyle = '#fff';
      ctx.font = '600 14px system-ui';
      ctx.fillText(`${z.id} → ${z.signal_id || 'không gắn đèn'}`, x * c.width, y * c.height - 12);
    }
    for (const s of (state.config.signals || [])) {
      const [a, b, d, e] = s.roi;
      line([[a, b], [d, b], [d, e], [a, e]], '#fb7185', true);
      ctx.fillStyle = '#fff';
      ctx.fillText(s.id, a * c.width, b * c.height - 5);
    }
  }

  line(state.points, '#fff');
  for (const point of state.points) {
    const [x, y] = p(point);
    ctx.beginPath();
    ctx.arc(x, y, 4, 0, Math.PI * 2);
    ctx.fillStyle = '#fff';
    ctx.fill();
  }
}

document.querySelectorAll('[data-draw]').forEach(b => {
  b.onclick = () => {
    try {
      state.config = readConfig();
      state.draw = b.dataset.draw;
      state.points = [];
      document.querySelectorAll('[data-draw]').forEach(x => x.classList.toggle('active', x === b));
      $('draw-hint').textContent = state.draw === 'polygon'
        ? 'Bấm các đỉnh của vùng, bấm đúp để kết thúc.'
        : 'Bấm hai điểm trên hình. Hướng: điểm đầu → điểm cuối.';
      drawScene();
    } catch (e) {
      notify(e.message, true);
    }
  };
});

$('scene').onclick = e => {
  if (!state.draw) return;
  const rect = e.target.getBoundingClientRect();
  state.points.push([
    +(Math.max(0, Math.min(1, (e.clientX - rect.left) / rect.width))).toFixed(5),
    +(Math.max(0, Math.min(1, (e.clientY - rect.top) / rect.height))).toFixed(5),
  ]);
  if (state.draw !== 'polygon' && state.points.length === 2) finishDraw();
  drawScene();
};

$('scene').ondblclick = () => {
  if (state.draw === 'polygon') {
    if (state.points.length > 1 && Math.hypot(
      state.points.at(-1)[0] - state.points.at(-2)[0],
      state.points.at(-1)[1] - state.points.at(-2)[1],
    ) < 0.01) {
      state.points.pop();
    }
    finishDraw();
  }
};

function finishDraw() {
  const resetDraw = () => {
    state.draw = null;
    state.points = [];
    document.querySelectorAll('[data-draw]').forEach(b => b.classList.remove('active'));
  };
  const points = state.points;
  const zones = state.config.zones || [];
  const signals = state.config.signals || [];

  if (state.draw === 'roi') {
    const s = signals.find(item => item.id === $('signal-select').value);
    if (!s) { notify('Chưa chọn hoặc chưa cấu hình đèn tín hiệu trong JSON.', true); resetDraw(); return; }
    const [x1, y1, x2, y2] = [
      Math.min(points[0][0], points[1][0]),
      Math.min(points[0][1], points[1][1]),
      Math.max(points[0][0], points[1][0]),
      Math.max(points[0][1], points[1][1]),
    ];
    if (x1 >= x2 || y1 >= y2) { notify('Vùng đèn tín hiệu phải có chiều rộng và chiều cao lớn hơn 0.', true); resetDraw(); return; }
    s.roi = [x1, y1, x2, y2];
  } else {
    if (!zones.length) {
      notify('Chế độ chỉ nhận diện: cần cấu hình vùng đường và tắt detection_only trong JSON trước khi vẽ.', true);
      resetDraw();
      return;
    }
    const z = zones.find(item => item.id === $('zone-select').value);
    if (!z) { notify('Không tìm thấy vùng đường đang chọn.', true); resetDraw(); return; }
    if (state.draw === 'polygon') {
      if (points.length < 3) { notify('Vùng đường cần ít nhất 3 điểm.', true); resetDraw(); return; }
      z.polygon = points;
    } else if (state.draw === 'line') {
      if (points[0][0] === points[1][0] && points[0][1] === points[1][1]) {
        notify('Vạch dừng cần hai điểm khác nhau.', true);
        resetDraw();
        return;
      }
      z.stop_line = points;
      z.signal_id = $('signal-select').value || null;
      z.crossing_direction = z.allowed_direction;
    } else if (state.draw === 'direction') {
      const dx = +(points[1][0] - points[0][0]).toFixed(5);
      const dy = +(points[1][1] - points[0][1]).toFixed(5);
      if (dx === 0 && dy === 0) { notify('Hướng di chuyển cần hai điểm khác nhau.', true); resetDraw(); return; }
      z.allowed_direction = [dx, dy];
      z.crossing_direction = z.allowed_direction;
    } else {
      return;
    }
  }
  resetDraw();
  syncConfig();
}

$('apply-config').onclick = () => {
  try {
    state.config = readConfig();
    syncConfig();
    notify('Đã cập nhật bản vẽ. Bấm Lưu cấu hình để kiểm tra tính hợp lệ.');
  } catch (e) {
    notify(e.message, true);
  }
};

$('save-config').onclick = async () => {
  try {
    state.config = await api('/api/config', {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(readConfig()),
    });
    savedConfig = structuredClone(state.config);
    state.pilotActive = false;
    syncConfig();
    notify('Đã lưu cấu hình camera.');
  } catch (e) {
    notify(e.message, true);
  }
};

async function handleUploadedFile(file) {
  if (!file) return;
  if (state.pilotActive && savedConfig) {
    state.config = structuredClone(savedConfig);
    state.pilotActive = false;
    $('pilot-source').hidden = true;
    syncConfig();
  }
  const version = clearPreview();
  state.video = null;
  $('start').disabled = true;
  $('video-meta').textContent = `Đang tải: ${file.name}`;
  $('ws-events-strip').hidden = true;
  $('ws-open-results').hidden = true;
  wsPlayer.setSource('', 'Đang tải…');
  wsPlayer.clearOutput();

  try {
    notify('Đang tải và đọc video nguồn…');
    const form = new FormData();
    form.append('file', file);
    const video = await api('/api/videos', { method: 'POST', body: form });
    if (version !== previewVersion) return;
    state.video = video;
    const summary = `${video.name} · ${video.width}×${video.height} · ${video.fps.toFixed(1)} FPS · ${video.frames} khung hình`;
    $('video-meta').textContent = summary;
    loadPreview(video.preview_url, version);
    if (video.video_url) {
      wsPlayer.setSource(video.video_url, `${video.name} (${video.width}×${video.height})`);
    }
    wsPlayer.clearOutput(
      'Sẵn sàng phân tích AI',
      'Hiệu chỉnh vùng & đèn bên dưới (nếu cần), sau đó bấm "Phân tích & Phát song song" để xem 2 video chạy cùng lúc',
      'Chờ bấm Phân tích',
    );
    $('start').disabled = ['queued', 'running'].includes(state.job?.status);
    notify('Đã nạp video gốc ở khung trái. Bấm "Phân tích & Phát song song" để nhận diện vi phạm ở khung phải.');
  } catch (err) {
    if (version === previewVersion) notify(err.message, true);
  }
}

$('video-file').onchange = e => handleUploadedFile(e.target.files[0]);

const dropzone = $('upload-dropzone');
['dragenter', 'dragover'].forEach(evt => {
  dropzone.addEventListener(evt, e => {
    e.preventDefault();
    dropzone.classList.add('drag-over');
  });
});
['dragleave', 'drop'].forEach(evt => {
  dropzone.addEventListener(evt, e => {
    e.preventDefault();
    dropzone.classList.remove('drag-over');
  });
});
dropzone.addEventListener('drop', e => {
  const file = e.dataTransfer?.files?.[0];
  if (file) handleUploadedFile(file);
});

function watch(job) {
  state.job = job;
  state.pollErrors = 0;
  $('job-status').hidden = false;
  $('start').disabled = true;
  $('demo').disabled = true;
  $('real-pilot').disabled = true;
  $('status-label').textContent = 'Đang chờ xử lý';
  $('status-percent').textContent = '0%';
  $('progress').value = 0;
  $('ws-events-strip').hidden = true;
  $('ws-open-results').hidden = true;
  const preferredSrc = (state.video && job.video_id === state.video.id && state.video.video_url)
    ? state.video.video_url
    : job.source_video_url;
  if (preferredSrc) {
    wsPlayer.setSource(preferredSrc, job.name || 'Video gốc');
  }
  wsPlayer.setProcessing(job.progress || 0, 'Đang khởi tạo bộ phát hiện & theo dõi quỹ đạo…');
  poll();
}

$('demo').onclick = async () => {
  try {
    watch(await api('/api/demo', { method: 'POST' }));
    notify('Đang chạy minh họa mô phỏng. Quỹ đạo cho sẵn sẽ hiển thị song song ngay khi hoàn tất.');
  } catch (e) {
    notify(e.message, true);
  }
};

function showPilot(p) {
  if (!p) return;
  const version = clearPreview();
  state.video = null;
  $('video-file').value = '';
  $('video-meta').textContent = `Đang xem mẫu thật: ${p.title}`;
  $('start').disabled = true;
  state.draw = null;
  state.points = [];
  state.pilotActive = true;
  state.config = structuredClone(p.camera_config);
  syncConfig();
  $('pilot-source').href = p.video_url;
  $('pilot-source').hidden = false;
  loadPreview(p.preview_url, version);
  wsPlayer.setSource(p.video_url, p.title);
  wsPlayer.clearOutput('Chờ chạy video thật', 'Bấm "Chạy video thật" ở cột trái để xem video gốc & YOLO song song');
  notify(p.notice);
}

$('real-pilot').onclick = async () => {
  try {
    const pilot = state.pilots.find(p => p.id === $('pilot-select').value);
    showPilot(pilot);
    const job = await api(`/api/pilots/${pilot.id}/start?model=${encodeURIComponent($('model').value)}`, { method: 'POST' });
    watch(job);
    notify('Đang phân tích video giao thông thật bằng YOLO. Cả hai video sẽ tự chạy đồng bộ khi hoàn tất.');
  } catch (e) {
    notify(e.message, true);
  }
};

$('pilot-select').onchange = () => {
  const p = state.pilots.find(x => x.id === $('pilot-select').value);
  showPilot(p);
};

$('start').onclick = async () => {
  try {
    const job = await api('/api/jobs', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        video_id: state.video.id,
        config: readConfig(),
        model: $('model').value,
      }),
    });
    watch(job);
  } catch (e) {
    notify(e.message, true);
  }
};

async function poll() {
  try {
    const j = await api(`/api/jobs/${state.job.id}`);
    state.pollErrors = 0;
    state.job = j;
    const pct = Math.round((j.progress || 0) * 100);
    $('status-label').textContent = jobStatusLabels[j.status] || j.status;
    $('status-percent').textContent = `${pct}%`;
    $('progress').value = j.progress || 0;
    const detail = j.error || `${j.processed_frames || 0} khung hình · ${pct}%`;
    $('status-detail').textContent = detail;

    if (['queued', 'running'].includes(j.status)) {
      wsPlayer.setProcessing(j.progress || 0, detail);
      setTimeout(poll, 850);
      return;
    }

    $('start').disabled = !state.video;
    $('demo').disabled = false;
    $('real-pilot').disabled = !state.pilots.length;

    if (j.status === 'completed') {
      const events = await api(`/api/events?job_id=${j.id}`);
      const badge = $('tab-event-count');
      badge.textContent = String(events.length);
      badge.hidden = false;

      const completedSrc = (state.video && j.video_id === state.video.id && state.video.video_url)
        ? state.video.video_url
        : j.source_video_url;
      if (completedSrc) {
        wsPlayer.setSource(completedSrc, j.name || 'Video gốc');
      }
      if (j.output) {
        wsPlayer.setOutput(
          `/api/media/${j.id}/${j.output}`,
          `${j.model || 'Mô phỏng'} · ${events.length} sự kiện`,
        );
      }
      renderWorkspaceTimeline(events);
      $('ws-open-results').hidden = false;

      notify(
        j.mode === 'synthetic'
          ? 'Mô phỏng hoàn tất — cả hai video đang phát đồng bộ song song.'
          : `Phân tích hoàn tất (${events.length} sự kiện) — cả hai video đang phát đồng bộ song song.`,
      );
      wsPlayer.startSyncedFromStart();
    } else {
      wsPlayer.clearOutput('Phân tích không hoàn tất', j.error || 'Kiểm tra lại thông báo lỗi ở cột trái.', 'Lỗi xử lý');
      notify(j.error || 'Tác vụ không hoàn tất.', true);
    }
  } catch (e) {
    state.pollErrors = (state.pollErrors || 0) + 1;
    if (state.pollErrors < 5 && ['queued', 'running'].includes(state.job?.status)) {
      notify(`Lỗi tạm thời khi cập nhật tiến độ (${state.pollErrors}/5): ${e.message}`, true);
      setTimeout(poll, 2000);
      return;
    }
    $('demo').disabled = false;
    $('real-pilot').disabled = !state.pilots.length;
    $('start').disabled = !state.video;
    notify(e.message, true);
  }
}

async function loadResults() {
  state.jobs = await api('/api/jobs');
  const selected = state.job?.id || $('job-select').value;
  $('job-select').innerHTML = state.jobs.map(j => (
    `<option value="${j.id}">${j.mode === 'synthetic' ? '[Mô phỏng] ' : ''}${escapeHTML(j.name)} · ${jobStatusLabels[j.status] || j.status}</option>`
  )).join('');
  if (state.jobs.some(j => j.id === selected)) $('job-select').value = selected;
  await selectJob();
}

async function selectJob() {
  const id = $('job-select').value;
  if (!id) {
    $('events').innerHTML = '<div class="empty">Chưa có lần xử lý nào.</div>';
    resPlayer.setSource('', '—');
    resPlayer.clearOutput('Chưa có dữ liệu', 'Chạy một video để xem so sánh song song');
    $('download-video').hidden = true;
    $('download-source-video').hidden = true;
    return;
  }

  const job = state.jobs.find(j => j.id === id);
  if (!job) return;
  state.events = await api(`/api/events?job_id=${id}`);
  state.selectedEventId = null;

  const badge = $('tab-event-count');
  badge.textContent = String(state.events.length);
  badge.hidden = false;

  $('csv').href = `/api/export.csv?job_id=${id}`;
  $('pred-json').hidden = job.status !== 'completed';
  $('pred-json').href = `/api/export.json?job_id=${id}`;
  $('result-notice').textContent = job.notice + (job.error ? ` · ${job.error}` : '');
  $('metrics').innerHTML = [
    ['Sự kiện phát hiện', state.events.length],
    ['Tốc độ xử lý (FPS)', job.processing_fps ?? '—'],
    ['Thời gian phân tích', job.elapsed_seconds != null ? `${job.elapsed_seconds}s` : '—'],
    ['Số khung đã đọc', job.processed_frames ?? '—'],
  ].map(([label, val]) => `<div class="metric"><strong>${val}</strong><span>${label}</span></div>`).join('');

  $('download-source-video').hidden = !job.source_video_url;
  if (job.source_video_url) {
    resPlayer.setSource(job.source_video_url, job.name || 'Video gốc');
    $('download-source-video').href = job.source_video_url;
  } else {
    resPlayer.setSource('', 'Không lưu nguồn gốc');
  }

  $('download-video').hidden = !job.output;
  if (job.output) {
    const outUrl = `/api/media/${id}/${job.output}`;
    resPlayer.setOutput(outUrl, `${job.model || 'Mô phỏng'} · ${state.events.length} sự kiện`);
    $('download-video').href = outUrl;
    $('download-video').download = job.output;
  } else {
    resPlayer.clearOutput('Chưa có video đầu ra', job.error || 'Tác vụ chưa hoàn tất');
  }

  $('evidence-detail').innerHTML = '<p class="muted">Chọn một thẻ sự kiện bên trái để xem ảnh cận cảnh, clip cắt riêng và ghi chú xác nhận/bác bỏ.</p>';
  renderEvents();
  if (job.source_video_url && job.output) {
    resPlayer.startSyncedFromStart();
  }
}

function renderEvents() {
  const items = state.events.filter(e => (
    (!$('kind-filter').value || e.kind === $('kind-filter').value)
    && (!$('review-filter').value || e.review === $('review-filter').value)
  ));
  $('events').innerHTML = items.length ? items.map(e => (
    `<article class="event-card${state.selectedEventId === e.id ? ' selected' : ''}" data-event="${e.id}">` +
      `<img src="/api/media/${e.job_id}/${e.image}" alt="Minh chứng sự kiện">` +
      `<div class="event-card-body">` +
        `<div class="event-card-top">` +
          `<span class="badge kind-${escapeHTML(e.kind)}">${kindLabel(e.kind)}</span>` +
          `<span class="badge review-${escapeHTML(e.review)}">${reviewLabels[e.review]}</span>` +
        `</div>` +
        `<p><strong>Xe #${e.track_id}</strong> · Mốc <span class="mono">${e.timestamp.toFixed(2)}s</span> · ${escapeHTML(e.zone_id)}</p>` +
        `<p class="muted">Điểm detector: <span class="mono">${e.confidence.toFixed(3)}</span> · Bấm để phát song song 2 video</p>` +
      `</div>` +
    `</article>`
  )).join('') : '<div class="empty">Không có sự kiện khớp bộ lọc.<br>Không có cảnh báo chưa chứng minh video hoàn toàn không vi phạm.</div>';

  document.querySelectorAll('[data-event]').forEach(el => {
    el.onclick = () => showEvidence(el.dataset.event, true);
  });
}

function showEvidence(id, jumpVideo = false) {
  const e = state.events.find(x => x.id === id);
  if (!e) return;
  state.selectedEventId = id;
  renderEvents();

  if (jumpVideo && resPlayer.hasBoth()) {
    resPlayer.jumpAndPlay(Math.max(0, e.timestamp - 1.2));
  }

  $('evidence-detail').innerHTML = `
    <div class="section-heading" style="margin-bottom:8px">
      <h4 style="margin:0">${kindLabel(e.kind)} · <span class="mono">${e.timestamp.toFixed(2)}s</span></h4>
      <button type="button" id="jump-dual-btn" class="secondary small">▶ Xem trên 2 video</button>
    </div>
    <img src="/api/media/${e.job_id}/${e.image}" alt="Ảnh minh chứng">
    <video controls preload="metadata" src="/api/media/${e.job_id}/${e.clip}"></video>
    <p><a class="secondary small" href="/api/media/${e.job_id}/${e.clip}" download>Tải clip minh chứng ↗</a></p>
    <p class="muted">Điểm phát hiện xe: <span class="mono">${e.confidence.toFixed(3)}</span> (độ tin cậy khung bao, không phải xác suất vi phạm). ${e.evidence_mode === 'synthetic' ? 'Quỹ đạo mô phỏng được cung cấp sẵn.' : ''}</p>
    <label>Ghi chú xem lại
      <textarea id="review-note" rows="3" placeholder="Lý do xác nhận hoặc bác bỏ">${escapeHTML(e.review_note)}</textarea>
    </label>
    <div class="actions">
      <button class="primary small" data-review="confirmed">Xác nhận</button>
      <button class="secondary small" data-review="rejected">Bác bỏ</button>
      <button class="secondary small" data-review="pending">Chờ xem lại</button>
    </div>
  `;

  $('jump-dual-btn').onclick = () => resPlayer.jumpAndPlay(Math.max(0, e.timestamp - 1.2));

  document.querySelectorAll('[data-review]').forEach(b => {
    b.onclick = async () => {
      try {
        const value = await api(`/api/events/${id}`, {
          method: 'PATCH',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ status: b.dataset.review, note: $('review-note').value }),
        });
        state.events = state.events.map(x => (x.id === id ? value : x));
        renderEvents();
        showEvidence(id, false);
        notify('Đã lưu trạng thái xem lại sự kiện.');
      } catch (err) {
        notify(err.message, true);
      }
    };
  });
}

$('job-select').onchange = () => selectJob().catch(e => notify(e.message, true));
$('kind-filter').onchange = renderEvents;
$('review-filter').onchange = renderEvents;

async function init() {
  const conn = $('connection');
  const connLabel = conn.querySelector('.connection-label');
  try {
    const [healthRes, configRes, pilotsRes] = await Promise.allSettled([
      api('/api/health'),
      api('/api/config'),
      api('/api/pilots'),
    ]);
    if (healthRes.status === 'rejected') throw healthRes.reason;
    if (configRes.status === 'rejected') throw configRes.reason;

    const health = healthRes.value;
    const config = configRes.value;
    const pilots = pilotsRes.status === 'fulfilled' ? pilotsRes.value : [];

    state.pilots = pilots;
    $('pilot-select').innerHTML = pilots.map(p => (
      `<option value="${escapeHTML(p.id)}">${escapeHTML(p.title)}</option>`
    )).join('');
    $('real-pilot').disabled = !pilots.length;
    $('pilot-source').hidden = true;

    savedConfig = structuredClone(config);
    state.config = structuredClone(config);
    state.pilotActive = false;
    syncConfig();

    conn.classList.add('online');
    connLabel.textContent = 'Ứng dụng sẵn sàng';

    if (health.models.length) {
      $('model').innerHTML = health.models.map(m => `<option>${escapeHTML(m)}</option>`).join('');
      if (health.default_model && health.models.includes(health.default_model)) {
        $('model').value = health.default_model;
      }
    } else {
      notify('Chưa có trọng số YOLO. Bạn có thể chạy mô phỏng hoặc làm theo models/README.md để cài mô hình.');
    }
    if (pilotsRes.status === 'rejected') {
      notify('Không tải được danh mục video thử nghiệm thật; cấu hình cá nhân vẫn sẵn sàng.', true);
    }
  } catch (e) {
    conn.classList.add('offline');
    connLabel.textContent = 'Chưa kết nối';
    notify(e.message, true);
  }
}

init();
