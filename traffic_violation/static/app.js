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
  uploadCalibrated: false,
  signalCandidates: [],
  signalCandIndex: 0,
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

const signalLabels = {
  red: 'ĐỎ (đọc rõ)',
  yellow: 'VÀNG (đọc rõ)',
  green: 'XANH (đọc rõ)',
  unknown: 'CHƯA XÁC ĐỊNH (mờ hoặc lệch vị trí đèn)',
};

function updateCalibrationBanner() {
  const alertEl = $('calibration-alert');
  const badgeEl = $('calibration-summary-badge');
  if (!state.video || state.pilotActive) {
    alertEl.hidden = true;
    badgeEl.textContent = state.pilotActive ? 'Đã gắn sẵn theo mẫu' : 'Mở / Thu gọn';
    badgeEl.className = 'pill pill-muted';
    return;
  }
  alertEl.hidden = false;
  if (state.uploadCalibrated) {
    alertEl.className = 'calibration-alert ok';
    alertEl.textContent = '✓ Đã cập nhật cấu hình góc camera cho video này. Bạn có thể bấm "Phân tích vi phạm →" ở cột trái.';
    badgeEl.textContent = 'Đã hiệu chỉnh';
    badgeEl.className = 'pill pill-live';
  } else {
    alertEl.className = 'calibration-alert';
    alertEl.textContent = '⚠ Video mới tải lên đang dùng cấu hình mẫu mặc định. Trước khi bấm Phân tích, hãy chọn 1 "Mẫu hướng nhanh" + bấm "✨ Tự động tìm bóng đèn (AI)" (hoặc vẽ nhanh 4 bước bên dưới / nạp file .json).';
    badgeEl.textContent = 'Cần hiệu chỉnh theo video';
    badgeEl.className = 'pill pill-running';
  }
}

function markUploadCalibrated() {
  if (state.video && !state.pilotActive) {
    state.uploadCalibrated = true;
    updateCalibrationBanner();
  }
}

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

    clearOutput(title = 'Sẵn sàng nhận diện AI', hint = 'Kiểm tra vùng & đèn rồi bấm "Phân tích vi phạm" để xem kết quả chạy song song', metaText = 'Chưa xử lý') {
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

function readConfig() {
  return JSON.parse($('config').value);
}

function syncConfig() {
  const selectedZone = $('zone-select').value;
  const selectedSignal = $('signal-select').value;
  const zones = state.config.zones || [];
  const signals = state.config.signals || [];
  $('calibration-notice').textContent = state.config.detection_only
    ? 'Chỉ nhận diện/theo dõi: chưa áp dụng quy tắc vi phạm. Muốn phân tích vi phạm phải tắt detection_only và cấu hình vùng/đèn.'
    : 'Hiệu chỉnh vùng đường, vạch dừng, hướng hợp lệ và vùng đèn đúng với video trước khi bấm Phân tích.';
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

function classifyRoiHsv(image, x, y, w, h) {
  try {
    const probe = document.createElement('canvas');
    probe.width = w;
    probe.height = h;
    const pctx = probe.getContext('2d');
    pctx.drawImage(image, x, y, w, h, 0, 0, w, h);
    const data = pctx.getImageData(0, 0, w, h).data;
    const total = w * h;
    if (!total) return 'unknown';
    let red = 0, yellow = 0, green = 0;
    for (let i = 0; i < data.length; i += 4) {
      const r = data[i], g = data[i + 1], b = data[i + 2];
      const max = Math.max(r, g, b), min = Math.min(r, g, b), d = max - min;
      const v = max;
      const s = max === 0 ? 0 : (d / max) * 255;
      if (s < 90 || v < 100 || d === 0) continue;
      let hDeg;
      if (max === r) hDeg = 60 * (((g - b) / d) % 6);
      else if (max === g) hDeg = 60 * ((b - r) / d + 2);
      else hDeg = 60 * ((r - g) / d + 4);
      if (hDeg < 0) hDeg += 360;
      const hCv = hDeg / 2;
      if (hCv <= 10 || hCv >= 170) red++;
      else if (hCv >= 18 && hCv <= 35) yellow++;
      else if (hCv >= 40 && hCv <= 90) green++;
    }
    const ratios = [
      ['red', red / total],
      ['yellow', yellow / total],
      ['green', green / total],
    ].sort((a, b) => b[1] - a[1]);
    return ratios[0][1] >= 0.025 && ratios[0][1] > ratios[1][1] * 1.5 ? ratios[0][0] : 'unknown';
  } catch {
    return 'unknown';
  }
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
  const detectedState = classifyRoiHsv(image, x, y, w, h);
  const badge = $('signal-live-badge');
  badge.className = `signal-badge ${detectedState}`;
  badge.textContent = `Đọc thử khung đầu: ${signalLabels[detectedState] || detectedState}`;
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
        ? 'Bấm các đỉnh của vùng đường, bấm đúp để kết thúc.'
        : 'Bấm hai điểm trên hình. Với hướng hợp lệ: điểm đầu → điểm cuối.';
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
    let s = signals.find(item => item.id === $('signal-select').value);
    if (!s) {
      s = { id: 'main', roi: [0.8, 0.12, 0.85, 0.18] };
      signals.push(s);
      state.config.signals = signals;
    }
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
      notify('Cần tắt detection_only hoặc chọn một Mẫu hướng nhanh trước khi vẽ.', true);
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
      z.signal_id = $('signal-select').value || (signals[0]?.id ?? null);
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
  markUploadCalibrated();
  syncConfig();
}

function applyTemplate(kind) {
  const base = state.config ? structuredClone(state.config) : {};
  const existingSignals = Array.isArray(base.signals) && base.signals.length
    ? base.signals
    : [{ id: 'main', roi: [0.80, 0.14, 0.84, 0.20] }];

  if (kind === 'up') {
    state.config = {
      name: 'Ngã tư đi lên (Vượt đèn đỏ)',
      vehicle_classes: ['car', 'motorcycle'],
      confidence_threshold: null,
      signal_smoothing_window: 5,
      signals: existingSignals,
      zones: [{
        id: 'near-approach',
        polygon: [[0.06, 0.96], [0.06, 0.45], [0.94, 0.45], [0.94, 0.96]],
        allowed_direction: [0, -1],
        signal_id: existingSignals[0].id,
        stop_line: [[0.10, 0.64], [0.90, 0.64]],
        crossing_direction: [0, -1],
      }],
      wrong_way: { min_duration: 0.6, min_displacement: 0.03, cosine_threshold: -0.5 },
      red_light: { min_red_duration: 0.2, max_unknown_gap: 0.15, line_margin: 0.01 },
      max_track_gap: 1.0,
    };
    notify('Đã áp dụng mẫu Ngã tư đi lên. Bấm "✨ Tự động tìm bóng đèn (AI)" hoặc vẽ lại vị trí đèn & vạch dừng khớp với video.');
  } else if (kind === 'down') {
    state.config = {
      name: 'Đường đi xuống (Ngược chiều)',
      vehicle_classes: ['car', 'motorcycle'],
      confidence_threshold: null,
      signal_smoothing_window: 5,
      signals: [],
      zones: [{
        id: 'main-carriageway',
        polygon: [[0.08, 0.18], [0.92, 0.18], [0.95, 0.96], [0.05, 0.96]],
        allowed_direction: [0, 1],
        signal_id: null,
        stop_line: null,
        crossing_direction: null,
      }],
      wrong_way: { min_duration: 0.6, min_displacement: 0.03, cosine_threshold: -0.5 },
      red_light: { min_red_duration: 0.2, max_unknown_gap: 0.15, line_margin: 0.01 },
      max_track_gap: 1.0,
    };
    notify('Đã áp dụng mẫu Đường đi xuống. Hãy vẽ lại vùng đường nếu chỉ giám sát một bên dải phân cách.');
  } else {
    state.config = savedConfig ? structuredClone(savedConfig) : state.config;
    notify('Đã áp dụng mẫu Đường ngang (trái → phải).');
  }
  markUploadCalibrated();
  syncConfig();
}

$('tpl-up').onclick = () => applyTemplate('up');
$('tpl-down').onclick = () => applyTemplate('down');
$('tpl-horiz').onclick = () => applyTemplate('horiz');

function applySignalCandidate(cand, idx, total) {
  state.config.detection_only = false;
  if (!Array.isArray(state.config.signals) || !state.config.signals.length) {
    state.config.signals = [{ id: 'main', roi: cand.roi }];
  } else {
    const sel = $('signal-select').value;
    const target = state.config.signals.find(s => s.id === sel) || state.config.signals[0];
    target.roi = cand.roi;
  }
  const sigId = state.config.signals[0].id;
  if (Array.isArray(state.config.zones) && state.config.zones.length) {
    const z = state.config.zones.find(x => x.id === $('zone-select').value) || state.config.zones[0];
    if (!z.signal_id) z.signal_id = sigId;
  }
  markUploadCalibrated();
  syncConfig();
  notify(`Tìm thấy bóng đèn ${idx + 1}/${total} (độ tin cậy ${cand.confidence.toFixed(2)}, khung đầu: ${signalLabels[cand.state] || cand.state}). Kiểm tra ô phóng to bên dưới rồi bấm Phân tích.`);
}

$('auto-signal').onclick = async () => {
  if (!state.video) {
    notify(state.pilotActive ? 'Video mẫu có sẵn đã được cấu hình sẵn vị trí đèn chính xác.' : 'Hãy tải một video lên trước khi tìm bóng đèn tự động.', state.pilotActive ? false : 'warn');
    return;
  }
  try {
    if (state.signalCandidates.length > 1) {
      state.signalCandIndex = (state.signalCandIndex + 1) % state.signalCandidates.length;
      applySignalCandidate(state.signalCandidates[state.signalCandIndex], state.signalCandIndex, state.signalCandidates.length);
      return;
    }
    notify('Đang quét khung hình đầu tìm vị trí đèn giao thông…');
    const res = await api(`/api/videos/${state.video.id}/detect-signals`, { method: 'POST' });
    const cands = res.candidates || [];
    if (!cands.length) {
      notify(res.notice || 'Không nhận diện được bóng đèn ở khung đầu. Hãy dùng nút "4. Vẽ vùng đèn" khoanh trực tiếp 2 điểm quanh đèn đỏ.', 'warn');
      return;
    }
    state.signalCandidates = cands;
    state.signalCandIndex = 0;
    applySignalCandidate(cands[0], 0, cands.length);
  } catch (e) {
    notify(e.message, true);
  }
};

$('apply-config').onclick = () => {
  try {
    state.config = readConfig();
    markUploadCalibrated();
    syncConfig();
    notify('Đã cập nhật bản vẽ từ JSON. Bấm Lưu cấu hình hoặc Phân tích.');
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
    markUploadCalibrated();
    syncConfig();
    notify('Đã lưu cấu hình camera.');
  } catch (e) {
    notify(e.message, true);
  }
};

$('config-file').onchange = async e => {
  const file = e.target.files[0];
  e.target.value = '';
  if (!file) return;
  try {
    const parsed = JSON.parse(await file.text());
    state.config = await api('/api/config', {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(parsed),
    });
    savedConfig = structuredClone(state.config);
    state.pilotActive = false;
    markUploadCalibrated();
    syncConfig();
    notify(`Đã nạp cấu hình camera từ tệp "${file.name}".`);
  } catch (err) {
    notify(`Không nạp được tệp cấu hình: ${err.message}`, true);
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
  state.uploadCalibrated = false;
  state.signalCandidates = [];
  state.signalCandIndex = 0;
  $('start').disabled = true;
  $('video-meta').textContent = `Đang tải: ${file.name}`;
  $('ws-events-strip').hidden = true;
  $('download-video').hidden = true;
  $('download-source-video').hidden = true;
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
      'Kiểm tra góc camera ở Bước 2 bên trên (hoặc nạp .json), rồi bấm "Phân tích vi phạm →"',
      'Chờ bấm Phân tích',
    );
    $('calibration-drawer').open = true;
    updateCalibrationBanner();
    $('start').disabled = ['queued', 'running'].includes(state.job?.status);
    notify('Đã nạp video lên! Hãy kiểm tra Bước 2 (Góc camera) trước khi bấm "Phân tích vi phạm →".', 'warn');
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
  $('calibration-drawer').open = false;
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
  state.uploadCalibrated = false;
  state.signalCandidates = [];
  $('video-file').value = '';
  $('video-meta').textContent = `Đang chọn mẫu thật: ${p.title}`;
  $('start').disabled = true;
  state.draw = null;
  state.points = [];
  state.pilotActive = true;
  state.config = structuredClone(p.camera_config);
  updateCalibrationBanner();
  syncConfig();
  $('pilot-source').href = p.video_url;
  $('pilot-source').hidden = false;
  loadPreview(p.preview_url, version);
  wsPlayer.setSource(p.video_url, p.title);
  wsPlayer.clearOutput('Chờ chạy video mẫu', 'Bấm "Chạy video mẫu →" ở cột trái để xem video gốc & YOLO song song');
  notify(p.notice);
}

$('real-pilot').onclick = async () => {
  try {
    const pilot = state.pilots.find(p => p.id === $('pilot-select').value);
    showPilot(pilot);
    const job = await api(`/api/pilots/${pilot.id}/start?model=${encodeURIComponent($('model').value)}`, { method: 'POST' });
    watch(job);
    notify('Đang phân tích video giao thông mẫu bằng YOLO. Cả hai video sẽ tự chạy đồng bộ khi hoàn tất.');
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
      await loadResults({ syncPlayer: false, preferredJobId: j.id });

      notify(
        j.mode === 'synthetic'
          ? 'Mô phỏng hoàn tất — cả hai video đang phát đồng bộ song song.'
          : `Phân tích hoàn tất (${events.length} sự kiện) — video song song và danh sách minh chứng đã cập nhật bên dưới.`,
      );
      wsPlayer.startSyncedFromStart();
    } else {
      wsPlayer.clearOutput('Phân tích không hoàn tất', j.error || 'Kiểm tra lại thông báo lỗi ở cột trái.', 'Lỗi xử lý');
      await loadResults({ syncPlayer: false, preferredJobId: j.id });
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

async function loadResults({ syncPlayer = true, preferredJobId = null } = {}) {
  state.jobs = await api('/api/jobs');
  const selected = preferredJobId || state.job?.id || $('job-select').value;
  $('job-select').innerHTML = state.jobs.map(j => (
    `<option value="${j.id}">${j.mode === 'synthetic' ? '[Mô phỏng] ' : ''}${escapeHTML(j.name)} · ${jobStatusLabels[j.status] || j.status}</option>`
  )).join('');
  if (state.jobs.some(j => j.id === selected)) $('job-select').value = selected;
  await selectJob({ syncPlayer });
}

async function selectJob({ syncPlayer = true } = {}) {
  const id = $('job-select').value;
  if (!id) {
    $('events').innerHTML = '<div class="empty">Chưa có lần xử lý nào. Hãy tải video hoặc chọn video mẫu để chạy.</div>';
    $('download-video').hidden = true;
    $('download-source-video').hidden = true;
    return;
  }

  const job = state.jobs.find(j => j.id === id);
  if (!job) return;
  state.events = await api(`/api/events?job_id=${id}`);
  state.selectedEventId = null;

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
    $('download-source-video').href = job.source_video_url;
  }

  $('download-video').hidden = !job.output;
  if (job.output) {
    const outUrl = `/api/media/${id}/${job.output}`;
    $('download-video').href = outUrl;
    $('download-video').download = job.output;
  }

  if (syncPlayer) {
    if (job.source_video_url) {
      wsPlayer.setSource(job.source_video_url, job.name || 'Video gốc');
    } else {
      wsPlayer.setSource('', 'Không lưu nguồn gốc');
    }
    if (job.output) {
      wsPlayer.setOutput(`/api/media/${id}/${job.output}`, `${job.model || 'Mô phỏng'} · ${state.events.length} sự kiện`);
    } else {
      wsPlayer.clearOutput('Chưa có video đầu ra', job.error || 'Tác vụ chưa hoàn tất');
    }
    renderWorkspaceTimeline(state.events);
    if (job.source_video_url && job.output) {
      wsPlayer.startSyncedFromStart();
    }
  }

  $('evidence-detail').innerHTML = '<p class="muted">Chọn một thẻ sự kiện bên trái để xem ảnh cận cảnh, clip cắt riêng và bấm Xác nhận hoặc Bác bỏ.</p>';
  renderEvents();
  if (state.events.length) {
    showEvidence(state.events[0].id, false);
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

  if (jumpVideo && wsPlayer.hasBoth()) {
    wsPlayer.jumpAndPlay(Math.max(0, e.timestamp - 1.2));
    $('ws-compare-card').scrollIntoView({ behavior: 'smooth', block: 'nearest' });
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

  $('jump-dual-btn').onclick = () => {
    wsPlayer.jumpAndPlay(Math.max(0, e.timestamp - 1.2));
    $('ws-compare-card').scrollIntoView({ behavior: 'smooth', block: 'nearest' });
  };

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

$('job-select').onchange = () => selectJob({ syncPlayer: true }).catch(e => notify(e.message, true));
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
    updateCalibrationBanner();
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
    await loadResults({ syncPlayer: false });
  } catch (e) {
    conn.classList.add('offline');
    connLabel.textContent = 'Chưa kết nối';
    notify(e.message, true);
  }
}

init();
