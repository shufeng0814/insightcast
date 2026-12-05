(() => {
  const SPEEDS = [1.0, 1.25, 1.5, 1.75, 2.0];
  const PROGRESS_KEY = 'insightcast-progress-v1';
  const AUTONEXT_KEY = 'insightcast-autonext-v1';
  const VOICE_PREF_KEY = 'insightcast-voice-pref-v1';
  const OWNER_KEY = 'insightcast-owner-v1';
  const OWNER_HASH = '8c313d3b04010bb9';
  const PREVIEW_CONFIG = {
    'ep02-wealth-freedom-overview': { startSec: 198.2, durationSec: 29.8, label: '2016→2026 十年账本验货片段' },
  };

  function hashOwnerKey(raw) {
    const s = 'ic-vault-2026::' + String(raw || '').trim() + '::salt-91';
    let h1 = 0x811c9dc5;
    let h2 = 0x01000193;
    for (let i = 0; i < s.length; i++) {
      const c = s.charCodeAt(i);
      h1 ^= c;
      h1 = Math.imul(h1, 0x01000193);
      h2 ^= (c + ((i * 31) & 0xff));
      h2 = Math.imul(h2, 0x85ebca6b);
    }
    return (h1 >>> 0).toString(16).padStart(8, '0') + (h2 >>> 0).toString(16).padStart(8, '0');
  }

  function isOwnerStored() {
    try { return localStorage.getItem(OWNER_KEY) === OWNER_HASH; } catch (_) { return false; }
  }

  const state = {
    episodes: [],
    episodeCache: new Map(),
    ownerUnlocked: isOwnerStored(),
    pendingOwnerToast: null,
    currentEpisode: null,
    playingEpisode: null,
    playingEpisodeId: null,
    activeTab: 'summary',
    filterType: 'all',
    searchQuery: '',
    autoScroll: true,
    autoNext: (() => {
      try { return localStorage.getItem(AUTONEXT_KEY) !== 'false'; } catch (_) { return true; }
    })(),
    userPausedFollow: false,
    programmaticScrollUntil: 0,
    activeLineIndex: -1,
    speedIdx: 0,
    isSeeking: false,
    drawerOpen: false,
    lastSavedAt: 0,
    previewStopAt: null,
    previewSlug: null,
    activeTimeEcho: null,
    timeEchoReturn: null,
    activeFactCheck: null,
    dismissedFactIds: new Set(),
    preferredVoiceId: (() => {
      try { return localStorage.getItem(VOICE_PREF_KEY) || null; } catch (_) { return null; }
    })(),
    activeVoiceBySlug: new Map(),
    variantTimelineCache: new Map(),
  };

  const els = {
    root: document.getElementById('app-root'),
    brandLink: document.getElementById('brand-link'),
    themeToggle: document.getElementById('theme-toggle'),
    dock: document.getElementById('player-dock'),
    shell: document.getElementById('player-shell'),
    audio: document.getElementById('audio-el'),
    playerCover: document.getElementById('player-cover'),
    playerTitle: document.getElementById('player-title'),
    playerSub: document.getElementById('player-sub'),
    miniProgressFill: document.getElementById('mini-progress-fill'),
    btnToggleDrawer: document.getElementById('btn-toggle-drawer'),
    btnExpandChevron: document.getElementById('btn-expand-chevron'),
    btnPlay: document.getElementById('btn-play'),
    btnMiniNext: document.getElementById('btn-mini-next'),
    btnPrevEp: document.getElementById('btn-prev-ep'),
    btnNextEp: document.getElementById('btn-next-ep'),
    btnAutoNext: document.getElementById('btn-autonext'),
    btnBack15: document.getElementById('btn-back15'),
    btnFwd15: document.getElementById('btn-fwd15'),
    seekBar: document.getElementById('seek-bar'),
    timeCurrent: document.getElementById('time-current'),
    timeTotal: document.getElementById('time-total'),
    btnSpeed: document.getElementById('btn-speed'),
    btnVoiceSwitch: document.getElementById('btn-voice-switch'),
    btnDownloadMp3: document.getElementById('btn-download-mp3'),
    liveCaption: document.getElementById('player-live-caption'),
    captionSpeaker: document.getElementById('caption-speaker'),
    captionText: document.getElementById('caption-text'),
    btnReturnPlaying: document.getElementById('btn-return-playing'),
    timeEchoPill: document.getElementById('time-echo-pill'),
    timeEchoEra: document.getElementById('time-echo-era'),
    timeEchoQuote: document.getElementById('time-echo-quote'),
    timeEchoExtra: document.getElementById('time-echo-extra'),
    btnTimeEchoAction: document.getElementById('btn-time-echo-action'),
    btnTimeEchoClose: document.getElementById('btn-time-echo-close'),
    toast: document.getElementById('toast'),
  };

  function showToast(msg, durationMs = 2600) {
    els.toast.textContent = msg;
    els.toast.classList.add('show');
    clearTimeout(showToast._t);
    showToast._t = setTimeout(() => els.toast.classList.remove('show'), durationMs);
  }

  function fmtTime(sec) {
    if (!Number.isFinite(sec) || sec < 0) return '00:00';
    const total = Math.floor(sec);
    const m = Math.floor(total / 60);
    const s = total % 60;
    return `${String(m).padStart(2, '0')}:${String(s).padStart(2, '0')}`;
  }

  function fmtShortTime(sec) {
    if (!Number.isFinite(sec) || sec < 0) return '0:00';
    const total = Math.floor(sec);
    const m = Math.floor(total / 60);
    const s = total % 60;
    return `${m}:${String(s).padStart(2, '0')}`;
  }

  function escHtml(str) {
    return String(str ?? '')
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;');
  }

  function shortHook(text, maxLen = 58) {
    if (!text) return '';
    const clean = String(text).trim();
    const firstSent = clean.split(/[。！？]/)[0];
    if (firstSent && firstSent.length >= 16 && firstSent.length <= maxLen) {
      return `${firstSent}。`;
    }
    if (clean.length <= maxLen) return clean;
    return `${clean.slice(0, maxLen).replace(/[，、；：]$/, '')}…`;
  }

  /* ==========================================================================
     Listening Progress Persistence (Continue Listening / 续听)
     ========================================================================== */
  function readAllProgress() {
    try {
      return JSON.parse(localStorage.getItem(PROGRESS_KEY) || '{}') || {};
    } catch (_) {
      return {};
    }
  }

  function getSavedProgress(slug) {
    if (!slug) return null;
    const rec = readAllProgress()[slug];
    if (!rec || !Number.isFinite(rec.time)) return null;
    if (rec.time < 5) return null;
    if (rec.duration && rec.duration - rec.time < 8) return null;
    return rec;
  }

  function saveProgress(slug, time, duration, force = false) {
    if (!slug || !Number.isFinite(time)) return;
    const now = Date.now();
    if (!force && now - state.lastSavedAt < 1800) return;
    state.lastSavedAt = now;
    try {
      const all = readAllProgress();
      if (time < 3 || (duration && duration - time < 6)) {
        delete all[slug];
      } else {
        all[slug] = {
          time: Math.floor(time),
          duration: duration ? Math.floor(duration) : 0,
          updatedAt: now,
        };
      }
      localStorage.setItem(PROGRESS_KEY, JSON.stringify(all));
    } catch (_) {}
  }

  /* ==========================================================================
     Theme (Default: Calm Light Surface + Selective Glass Accents)
     ========================================================================== */
  function applyTheme(theme) {
    const isDark = theme === 'dark';
    const bg = isDark ? '#08090D' : '#F5F6FA';
    document.documentElement.setAttribute('data-theme', theme);
    document.documentElement.style.backgroundColor = bg;
    document.documentElement.style.colorScheme = isDark ? 'dark' : 'light';
    if (document.body) document.body.style.backgroundColor = bg;
    const meta = document.getElementById('meta-theme-color');
    if (meta) meta.setAttribute('content', bg);
  }

  function initTheme() {
    const saved = localStorage.getItem('insightcast-theme');
    applyTheme(saved === 'dark' ? 'dark' : 'light');
    els.themeToggle.addEventListener('click', () => {
      const curr = document.documentElement.getAttribute('data-theme');
      const next = curr === 'dark' ? 'light' : 'dark';
      applyTheme(next);
      localStorage.setItem('insightcast-theme', next);
    });
  }

  /* ==========================================================================
     Voice Studio Modal (quietly accessible from footer)
     ========================================================================== */
  const VOICE_PRESETS = [
    {
      id: 'mm_bestie',
      badge: '当前默认',
      title: '小宇宙轻松对谈（小桑 + 布拿拿）',
      desc: 'MiniMax Speech-2.8-HD · 女声自然亲和，男声温润磁性，贴近真人朋友聊天质感。',
      src: './assets/auditions/mm_bestie.mp3',
    },
    {
      id: 'mm_radio',
      badge: '方案 B · 深夜电台',
      title: '高级感电台（温柔学姐 + 松弛男声）',
      desc: 'MiniMax Speech-2.8-HD · 女声细腻舒缓、男声松弛自然无播音腔，适合长故事与深夜深读。',
      src: './assets/auditions/mm_radio.mp3',
    },
    {
      id: 'mm_exec',
      badge: '方案 C · 深度商业',
      title: '通透阅历风（阅历姐姐 + 沉稳高管）',
      desc: 'MiniMax Speech-2.8-HD · 成熟沉稳、有说服力，适合商业分析与硬核书籍拆解。',
      src: './assets/auditions/mm_exec.mp3',
    },
    {
      id: 'mm_youth',
      badge: '方案 D · 鲜活明快',
      title: '清爽活力搭档（清脆少女 + 真诚青年）',
      desc: 'MiniMax Speech-2.8-HD · 语态轻快明亮，适合科技趋势与日常轻话题。',
      src: './assets/auditions/mm_youth.mp3',
    },
  ];

  function initVoiceLab() {
    const btnOpen = document.getElementById('btn-voice-lab');
    const modal = document.getElementById('voice-modal');
    const btnClose = document.getElementById('btn-close-voice');
    const list = document.getElementById('voice-list');
    if (!btnOpen || !modal || !list) return;

    list.innerHTML = VOICE_PRESETS.map((v) => `
      <div class="voice-card">
        <div class="voice-card-top">
          <h3>${escHtml(v.title)}</h3>
          <span class="voice-badge">${escHtml(v.badge)}</span>
        </div>
        <p>${escHtml(v.desc)}</p>
        <audio controls preload="none" src="${escHtml(v.src)}"></audio>
      </div>
    `).join('');

    const audios = () => Array.from(list.querySelectorAll('audio'));
    audios().forEach((a) => {
      a.addEventListener('play', () => {
        if (!els.audio.paused) els.audio.pause();
        audios().forEach((other) => { if (other !== a && !other.paused) other.pause(); });
      });
    });

    const closeModal = () => {
      audios().forEach((a) => { if (!a.paused) a.pause(); });
      modal.classList.add('hidden');
    };

    btnOpen.addEventListener('click', () => modal.classList.remove('hidden'));
    btnClose.addEventListener('click', closeModal);
    modal.addEventListener('click', (e) => { if (e.target === modal) closeModal(); });
    document.addEventListener('keydown', (e) => {
      if (e.key === 'Escape' && !modal.classList.contains('hidden')) closeModal();
    });
  }

  /* ==========================================================================
     Routing & Data Loading
     ========================================================================== */
  function getRouteSlug() {
    const params = new URLSearchParams(window.location.search);
    if (params.get('ep')) return params.get('ep');
    if (window.location.hash.startsWith('#ep=')) return decodeURIComponent(window.location.hash.slice(4));
    return null;
  }

  function getRouteTab() {
    const params = new URLSearchParams(window.location.search);
    const tab = params.get('tab');
    if (['summary', 'subtitles', 'transcript'].includes(tab)) return tab;
    return null;
  }

  function navigateTo(slug, tab = null) {
    let url = window.location.pathname;
    if (slug) {
      const qs = new URLSearchParams();
      qs.set('ep', slug);
      if (tab) qs.set('tab', tab);
      url = `?${qs.toString()}`;
    }
    if (tab) state.activeTab = tab;
    else if (!slug) state.activeTab = 'summary';
    history.pushState({ ep: slug, tab }, '', url);
    renderRoute();
    window.scrollTo({ top: 0, behavior: 'instant' });
  }

  function syncOwnerUi() {
    const btnLock = document.getElementById('btn-owner-lock');
    if (btnLock) {
      btnLock.classList.toggle('hidden', !state.ownerUnlocked);
    }
  }

  function processOwnerUrlParams() {
    const url = new URL(window.location.href);
    let dirty = false;
    if (url.searchParams.has('lock')) {
      try { localStorage.removeItem(OWNER_KEY); } catch (_) {}
      state.ownerUnlocked = false;
      state.pendingOwnerToast = '已锁定私人空间';
      url.searchParams.delete('lock');
      dirty = true;
    }
    if (url.searchParams.has('key')) {
      const raw = url.searchParams.get('key');
      if (hashOwnerKey(raw) === OWNER_HASH) {
        try { localStorage.setItem(OWNER_KEY, OWNER_HASH); } catch (_) {}
        state.ownerUnlocked = true;
        state.pendingOwnerToast = '已开启私人空间 · 仅本设备可见';
      }
      url.searchParams.delete('key');
      dirty = true;
    }
    if (dirty) {
      const cleanSearch = url.searchParams.toString();
      const cleanUrl = url.pathname + (cleanSearch ? `?${cleanSearch}` : '') + url.hash;
      history.replaceState(history.state, '', cleanUrl);
    }
  }

  async function unlockOwnerMode(rawPasscode) {
    if (hashOwnerKey(rawPasscode) !== OWNER_HASH) {
      showToast('口令不对');
      return false;
    }
    try { localStorage.setItem(OWNER_KEY, OWNER_HASH); } catch (_) {}
    state.ownerUnlocked = true;
    syncOwnerUi();
    await loadIndex();
    renderRoute();
    showToast('已开启私人空间 · 仅本设备可见', 3200);
    return true;
  }

  async function lockOwnerMode() {
    try { localStorage.removeItem(OWNER_KEY); } catch (_) {}
    state.ownerUnlocked = false;
    syncOwnerUi();
    // Stop audio & hide dock if currently playing a private episode
    if (state.playingEpisode?.private) {
      try { els.audio.pause(); } catch (_) {}
      els.audio.removeAttribute('src');
      state.playingEpisode = null;
      state.playingEpisodeId = null;
      els.dock.classList.add('hidden');
      if (els.timeEchoPill) els.timeEchoPill.classList.add('hidden');
    }
    // Evict private episodes from cache
    for (const [slug, ep] of state.episodeCache.entries()) {
      if (ep?.private) state.episodeCache.delete(slug);
    }
    await loadIndex();
    if (state.currentEpisode?.private) {
      navigateTo(null);
    } else {
      renderRoute();
    }
    showToast('已锁定私人空间', 2600);
  }

  function initOwnerTrigger() {
    syncOwnerUi();
    const btnLock = document.getElementById('btn-owner-lock');
    if (btnLock) {
      btnLock.addEventListener('click', () => {
        lockOwnerMode();
      });
    }
    const trigger = document.getElementById('footer-brand-trigger');
    if (trigger) {
      let taps = 0;
      let timer = null;
      trigger.addEventListener('click', () => {
        if (state.ownerUnlocked) return;
        taps += 1;
        clearTimeout(timer);
        if (taps >= 5) {
          taps = 0;
          const code = window.prompt('输入私人空间口令：');
          if (code !== null && code.trim()) {
            unlockOwnerMode(code);
          }
          return;
        }
        timer = setTimeout(() => { taps = 0; }, 2200);
      });
    }
  }

  async function loadIndex() {
    if (window.__PRELOADED_DATA__) {
      state.episodes = (window.__PRELOADED_DATA__.episodes || []).filter((ep) => state.ownerUnlocked || !ep.private);
      return;
    }
    const res = await fetch('./data/episodes.json', { cache: 'no-cache' });
    const data = await res.json();
    let list = (data.episodes || []).filter((ep) => state.ownerUnlocked || !ep.private);
    if (state.ownerUnlocked) {
      try {
        const privRes = await fetch('./data/private_episodes.json', { cache: 'no-cache' });
        if (privRes.ok) {
          const privData = await privRes.json();
          const privList = (privData.episodes || []).map((ep) => ({ ...ep, private: true }));
          const existing = new Set(list.map((e) => e.slug));
          const freshPriv = privList.filter((e) => !existing.has(e.slug));
          list = [...freshPriv, ...list];
        }
      } catch (_) {}
    }
    state.episodes = list;
  }

  async function loadEpisodeDetail(slug) {
    if (state.episodeCache.has(slug)) {
      return state.episodeCache.get(slug);
    }
    if (window.__PRELOADED_DATA__ && window.__PRELOADED_DATA__.details && window.__PRELOADED_DATA__.details[slug]) {
      const pre = window.__PRELOADED_DATA__.details[slug];
      state.episodeCache.set(slug, pre);
      return pre;
    }
    const res = await fetch(`./episodes/${encodeURIComponent(slug)}/episode.json`, { cache: 'no-cache' });
    const data = await res.json();
    state.episodeCache.set(slug, data);
    return data;
  }

  /* ==========================================================================
     Series Queue Helpers (Seamless Auto-Next & In-Page Switching)
     ========================================================================== */
  function getSeriesSiblings(ep) {
    if (!ep?.series?.id) return [];
    return state.episodes
      .filter((e) => e.series && e.series.id === ep.series.id)
      .sort((a, b) => (a.series?.order || 0) - (b.series?.order || 0));
  }

  function getAdjacentSeriesEpisode(ep, delta) {
    const siblings = getSeriesSiblings(ep);
    if (!siblings.length) return null;
    const idx = siblings.findIndex((s) => s.slug === ep.slug);
    if (idx === -1) return null;
    return siblings[idx + delta] || null;
  }

  function prefetchAdjacentSeriesEpisodes(ep) {
    if (!ep?.series?.id) return;
    [-1, 1].forEach((d) => {
      const adj = getAdjacentSeriesEpisode(ep, d);
      if (adj && !state.episodeCache.has(adj.slug)) {
        loadEpisodeDetail(adj.slug).catch(() => {});
      }
    });
  }

  function syncDockSeriesControls() {
    const ep = state.playingEpisode;
    const inSeries = Boolean(ep?.series?.id);
    const prevMeta = inSeries ? getAdjacentSeriesEpisode(ep, -1) : null;
    const nextMeta = inSeries ? getAdjacentSeriesEpisode(ep, 1) : null;

    if (els.btnAutoNext) {
      els.btnAutoNext.classList.toggle('hidden', !inSeries);
      els.btnAutoNext.classList.toggle('active', state.autoNext);
      els.btnAutoNext.textContent = `连播：${state.autoNext ? '开' : '关'}`;
    }
    if (els.btnPrevEp) {
      els.btnPrevEp.classList.toggle('hidden', !inSeries);
      els.btnPrevEp.disabled = !prevMeta;
      els.btnPrevEp.title = prevMeta ? `上一讲：${prevMeta.series?.part_label || prevMeta.issue_no}` : '已是第一讲';
    }
    if (els.btnNextEp) {
      els.btnNextEp.classList.toggle('hidden', !inSeries);
      els.btnNextEp.disabled = !nextMeta;
      els.btnNextEp.title = nextMeta ? `下一讲：${nextMeta.series?.part_label || nextMeta.issue_no}` : '已是最后一讲';
    }
    if (els.btnMiniNext) {
      els.btnMiniNext.classList.toggle('hidden', !nextMeta);
      if (nextMeta) {
        els.btnMiniNext.title = `播放下一讲：${nextMeta.series?.part_label || nextMeta.issue_no}`;
      }
    }
  }

  function playSeriesEpisodeBySlug(targetSlug, opts = {}) {
    const {
      seekToSec = null,
      syncPageIfViewingSlug = null,
      forceNavigate = false,
      replaceHistory = false,
      toastPrefix = '已切换播放',
    } = opts;

    const applyTarget = (targetEp) => {
      const saved = seekToSec === null ? getSavedProgress(targetEp.slug) : null;
      const startAt = seekToSec !== null ? seekToSec : (saved ? saved.time : 0);
      // Start audio synchronously first so iOS Safari keeps autoplay / background playback alive
      startPlayback(targetEp, { seekToSec: startAt });

      const shouldSyncDetail =
        forceNavigate ||
        (state.currentEpisode && syncPageIfViewingSlug && state.currentEpisode.slug === syncPageIfViewingSlug);

      if (shouldSyncDetail && state.currentEpisode?.slug !== targetEp.slug) {
        const qs = new URLSearchParams();
        qs.set('ep', targetEp.slug);
        if (state.activeTab && state.activeTab !== 'summary') {
          qs.set('tab', state.activeTab);
        }
        const url = `?${qs.toString()}`;
        if (replaceHistory) {
          history.replaceState({ ep: targetEp.slug, tab: state.activeTab }, '', url);
        } else {
          history.pushState({ ep: targetEp.slug, tab: state.activeTab }, '', url);
        }
        renderEpisode(targetEp);
        if (!replaceHistory) {
          window.scrollTo({ top: 0, behavior: 'smooth' });
        }
      } else if (!state.currentEpisode) {
        // On Home view: refresh track status pills ("播放中")
        renderHome();
      }

      const label = targetEp.series?.part_label || targetEp.issue_no;
      showToast(`${toastPrefix}：${label}`, 3000);
    };

    const cached = state.episodeCache.get(targetSlug);
    if (cached) {
      applyTarget(cached);
    } else {
      loadEpisodeDetail(targetSlug)
        .then(applyTarget)
        .catch(() => showToast('切换选集失败，请稍后重试'));
    }
  }

  function playAdjacentSeriesEpisode(delta, opts = {}) {
    const baseEp = state.playingEpisode || state.currentEpisode;
    if (!baseEp?.series?.id) return;
    const adj = getAdjacentSeriesEpisode(baseEp, delta);
    if (!adj) {
      showToast(delta > 0 ? '已经是本连载的最后一讲啦' : '已经是本连载的第一讲啦');
      return;
    }
    playSeriesEpisodeBySlug(adj.slug, {
      seekToSec: opts.seekToSec ?? null,
      syncPageIfViewingSlug: baseEp.slug,
      replaceHistory: Boolean(opts.replaceHistory),
      toastPrefix: opts.toastPrefix || (delta > 0 ? '已切换下一讲' : '已切换上一讲'),
    });
  }

  /* ==========================================================================
     Media Session (Lock Screen & Control Center Support on Mobile)
     ========================================================================== */
  function updateMediaSession(ep) {
    if (!('mediaSession' in navigator) || !ep) return;
    try {
      const coverAbs = new URL(ep.cover, window.location.href).href;
      navigator.mediaSession.metadata = new MediaMetadata({
        title: ep.title,
        artist: '小桑 & 布拿拿 · 听见逻辑',
        album: ep.series?.title || '听见逻辑 · InsightCast',
        artwork: [
          { src: coverAbs, sizes: '512x512', type: 'image/jpeg' },
        ],
      });
      navigator.mediaSession.setActionHandler('play', () => els.audio.play().catch(() => {}));
      navigator.mediaSession.setActionHandler('pause', () => els.audio.pause());
      navigator.mediaSession.setActionHandler('seekbackward', (d) => {
        els.audio.currentTime = Math.max(0, els.audio.currentTime - (d?.seekOffset || 15));
      });
      navigator.mediaSession.setActionHandler('seekforward', (d) => {
        const dur = els.audio.duration || 0;
        els.audio.currentTime = Math.min(dur, els.audio.currentTime + (d?.seekOffset || 15));
      });
      navigator.mediaSession.setActionHandler('seekto', (d) => {
        if (typeof d?.seekTime === 'number') els.audio.currentTime = d.seekTime;
      });
      const hasPrev = Boolean(getAdjacentSeriesEpisode(ep, -1));
      const hasNext = Boolean(getAdjacentSeriesEpisode(ep, 1));
      navigator.mediaSession.setActionHandler('previoustrack', hasPrev ? () => playAdjacentSeriesEpisode(-1) : null);
      navigator.mediaSession.setActionHandler('nexttrack', hasNext ? () => playAdjacentSeriesEpisode(1) : null);
    } catch (_) {}
  }

  /* ==========================================================================
     Playback Engine & Dock Management
     ========================================================================== */
  function setDockExpanded(expanded) {
    state.drawerOpen = Boolean(expanded);
    els.shell.classList.toggle('expanded', state.drawerOpen);
    els.btnToggleDrawer.setAttribute('aria-expanded', String(state.drawerOpen));
    if (els.timeEchoPill) els.timeEchoPill.classList.toggle('dock-expanded', state.drawerOpen);
  }

  /* ==========================================================================
     "Hear One Sentence Twice" · Effortless 2016 ⇄ 2026 Time-Echo Switcher
     ========================================================================== */
  let _chimeCtx = null;
  function playTimeShiftChime(direction = 'forward') {
    try {
      const AC = window.AudioContext || window.webkitAudioContext;
      if (!AC) return;
      if (!_chimeCtx) _chimeCtx = new AC();
      if (_chimeCtx.state === 'suspended') _chimeCtx.resume().catch(() => {});
      const now = _chimeCtx.currentTime;
      const osc = _chimeCtx.createOscillator();
      const gain = _chimeCtx.createGain();
      osc.type = 'sine';
      const f0 = direction === 'forward' ? 490 : 660;
      const f1 = direction === 'forward' ? 720 : 470;
      osc.frequency.setValueAtTime(f0, now);
      osc.frequency.exponentialRampToValueAtTime(f1, now + 0.11);
      gain.gain.setValueAtTime(0.001, now);
      gain.gain.linearRampToValueAtTime(0.032, now + 0.025);
      gain.gain.exponentialRampToValueAtTime(0.0008, now + 0.14);
      osc.connect(gain);
      gain.connect(_chimeCtx.destination);
      osc.start(now);
      osc.stop(now + 0.15);
    } catch (_) {}
  }

  function softJumpPlayback(ep, targetSec, direction) {
    playTimeShiftChime(direction);
    try { els.audio.volume = 0.22; } catch (_) {}
    startPlayback(ep, { seekToSec: targetSec });
    setTimeout(() => {
      try { els.audio.volume = 1.0; } catch (_) {}
    }, 110);
  }

  function jumpToTimeEcho(ep, echo, customReturnSec = null) {
    if (!ep || !echo) return;
    const isThis = state.playingEpisodeId === ep.slug;
    const returnSec =
      typeof customReturnSec === 'number'
        ? customReturnSec
        : isThis && els.audio.currentTime > 0
          ? els.audio.currentTime
          : echo.from_start_ms / 1000;
    state.timeEchoReturn = {
      slug: ep.slug,
      echo,
      returnSec,
      createdAt: Date.now(),
    };
    softJumpPlayback(ep, echo.to_ms / 1000, 'forward');
    syncTimeEchoPill();
  }

  function returnFromTimeEcho() {
    const ret = state.timeEchoReturn;
    if (!ret || !state.playingEpisode || state.playingEpisode.slug !== ret.slug) {
      state.timeEchoReturn = null;
      syncTimeEchoPill();
      return;
    }
    const targetSec = ret.returnSec;
    const ep = state.playingEpisode;
    state.timeEchoReturn = null;
    softJumpPlayback(ep, targetSec, 'back');
    syncTimeEchoPill();
  }

  function openFactCheckCard(ep, fc) {
    if (!ep || !fc) return;
    const focusCard = () => {
      if (state.activeTab !== 'summary') switchTab('summary');
      const el = document.getElementById(`fc-${fc.id}`);
      if (el) {
        el.scrollIntoView({ behavior: 'smooth', block: 'center' });
        el.classList.remove('fc-pulse');
        void el.offsetWidth;
        el.classList.add('fc-pulse');
        setTimeout(() => el.classList.remove('fc-pulse'), 1800);
      }
    };
    if (state.currentEpisode && state.currentEpisode.slug === ep.slug) {
      focusCard();
    } else {
      state.activeTab = 'summary';
      navigateTo(ep.slug, 'summary');
      setTimeout(focusCard, 220);
    }
  }

  function clearFactPillClasses() {
    if (!els.timeEchoPill) return;
    els.timeEchoPill.classList.remove('mode-fact', 'grade-verified', 'grade-nuanced', 'grade-caution');
  }

  function syncTimeEchoPill() {
    if (!els.timeEchoPill) return;
    const ep = state.playingEpisode;
    const echoes = ep?.time_echoes || [];
    const facts = ep?.fact_checks || [];
    if (!ep || (!echoes.length && !facts.length) || els.dock.classList.contains('hidden')) {
      els.timeEchoPill.classList.add('hidden');
      clearFactPillClasses();
      state.activeTimeEcho = null;
      state.activeFactCheck = null;
      return;
    }

    const ms = (els.audio.currentTime || 0) * 1000;

    // Auto-clear return mode if user manually scrubbed far away (after brief seek grace period)
    if (state.timeEchoReturn) {
      if (state.timeEchoReturn.slug !== ep.slug) {
        state.timeEchoReturn = null;
      } else if (Date.now() - (state.timeEchoReturn.createdAt || 0) > 1600) {
        const e = state.timeEchoReturn.echo;
        if (ms < e.to_ms - 1800 || ms > e.to_ms + 75000) {
          state.timeEchoReturn = null;
        }
      }
    }

    // Priority 1: Currently in 2026 hindsight -> offer one-tap return to the exact 2016 second
    if (state.timeEchoReturn) {
      const { echo, returnSec } = state.timeEchoReturn;
      state.activeTimeEcho = echo;
      state.activeFactCheck = null;
      clearFactPillClasses();
      els.timeEchoPill.classList.remove('hidden', 'era-2016');
      els.timeEchoPill.classList.add('era-2026');
      els.timeEchoPill.classList.toggle('dock-expanded', state.drawerOpen);
      els.timeEchoEra.textContent = '2026 复盘';
      els.timeEchoQuote.textContent = echo.to_hint || echo.quote;
      els.btnTimeEchoAction.textContent = `↺ 回到 2016 · ${fmtShortTime(returnSec)}`;
      els.btnTimeEchoClose.classList.remove('hidden');
      if (echo.extra_link && echo.extra_link.href) {
        els.timeEchoExtra.href = echo.extra_link.href;
        els.timeEchoExtra.textContent = echo.extra_link.label || '延伸语音';
        els.timeEchoExtra.classList.remove('hidden');
      } else {
        els.timeEchoExtra.classList.add('hidden');
      }
      return;
    }

    // Priority 2: Currently playing through a 2016 anchor window -> gently float "听十年后"
    const matched = echoes.find((e) => ms >= e.from_start_ms - 350 && ms <= e.from_end_ms + 700);
    if (matched) {
      state.activeTimeEcho = matched;
      state.activeFactCheck = null;
      clearFactPillClasses();
      els.timeEchoPill.classList.remove('hidden', 'era-2026');
      els.timeEchoPill.classList.add('era-2016');
      els.timeEchoPill.classList.toggle('dock-expanded', state.drawerOpen);
      els.timeEchoEra.textContent = '2016';
      els.timeEchoQuote.textContent = matched.quote;
      els.btnTimeEchoAction.textContent = '⇄ 听十年后';
      els.btnTimeEchoClose.classList.add('hidden');
      els.timeEchoExtra.classList.add('hidden');
      return;
    }

    // Priority 3: Effortless Fact-Check Capsule (floats softly during verified-claim audio windows)
    const matchedFact = facts.find((fc) => {
      const win = getFactCheckWindow(ep, fc);
      return (
        typeof win.startMs === 'number' &&
        typeof win.endMs === 'number' &&
        ms >= win.startMs - 300 &&
        ms <= win.endMs + 800 &&
        !state.dismissedFactIds.has(`${ep.slug}:${fc.id}`)
      );
    });
    if (matchedFact) {
      state.activeTimeEcho = null;
      state.activeFactCheck = matchedFact;
      clearFactPillClasses();
      const gradeClass = `grade-${matchedFact.grade || 'nuanced'}`;
      els.timeEchoPill.classList.remove('hidden', 'era-2016', 'era-2026');
      els.timeEchoPill.classList.add('mode-fact', gradeClass);
      els.timeEchoPill.classList.toggle('dock-expanded', state.drawerOpen);
      els.timeEchoEra.textContent = matchedFact.pill_badge || matchedFact.grade_label || '核查';
      els.timeEchoQuote.textContent = matchedFact.pill_note || matchedFact.claim;
      els.btnTimeEchoAction.textContent = '查看证据';
      els.btnTimeEchoClose.classList.remove('hidden');
      els.timeEchoExtra.classList.add('hidden');
      return;
    }

    state.activeTimeEcho = null;
    state.activeFactCheck = null;
    clearFactPillClasses();
    els.timeEchoPill.classList.add('hidden');
  }

  /* ==========================================================================
     Dual-Voice Seamless Switcher (Line-Aligned Audio & Subtitle Sync)
     ========================================================================== */
  function getActiveVoiceVariant(ep) {
    const vars = ep?.audio_variants;
    if (!vars || !vars.length) return null;
    const chosenId = state.activeVoiceBySlug.get(ep.slug) || state.preferredVoiceId;
    return vars.find((v) => v.id === chosenId) || vars[0];
  }

  function getActiveAudioUrl(ep) {
    return getActiveVoiceVariant(ep)?.audio_url || ep.audio_url;
  }

  function getActiveDurationStr(ep) {
    return getActiveVoiceVariant(ep)?.duration || ep.podcast_duration;
  }

  function getActiveSyncedLines(ep) {
    const v = getActiveVoiceVariant(ep);
    if (v?.timestamps_url && state.variantTimelineCache.has(v.timestamps_url)) {
      return state.variantTimelineCache.get(v.timestamps_url);
    }
    return ep?.synced_lines || [];
  }

  function getFactCheckWindow(ep, fc) {
    const lines = getActiveSyncedLines(ep);
    if (
      typeof fc.line_start_idx === 'number' &&
      typeof fc.line_end_idx === 'number' &&
      lines[fc.line_start_idx] &&
      lines[fc.line_end_idx]
    ) {
      return {
        startMs: lines[fc.line_start_idx].start_ms,
        endMs: lines[fc.line_end_idx].end_ms,
      };
    }
    return {
      startMs: typeof fc.audio_start_ms === 'number' ? fc.audio_start_ms : null,
      endMs: typeof fc.audio_end_ms === 'number' ? fc.audio_end_ms : null,
    };
  }

  function findLinePosition(lines, ms) {
    if (!lines || !lines.length) return { idx: 0, frac: 0 };
    for (let i = 0; i < lines.length; i++) {
      if (ms <= lines[i].end_ms) {
        const dur = Math.max(1, lines[i].end_ms - lines[i].start_ms);
        const frac = Math.min(0.92, Math.max(0, (ms - lines[i].start_ms) / dur));
        return { idx: i, frac };
      }
    }
    return { idx: lines.length - 1, frac: 0 };
  }

  function refreshInPlaceTimestampsForEpisode(ep) {
    if (!ep || state.currentEpisode?.slug !== ep.slug) return;
    const lines = getActiveSyncedLines(ep);
    document.querySelectorAll('.sub-line[data-idx]').forEach((row) => {
      const idx = Number(row.dataset.idx);
      const ln = lines[idx];
      if (!ln) return;
      row.dataset.start = String(ln.start_ms);
      const timeEl = row.querySelector('.sub-time');
      if (timeEl) timeEl.textContent = fmtTime(ln.start_ms / 1000);
    });
    (ep.fact_checks || []).forEach((fc) => {
      const win = getFactCheckWindow(ep, fc);
      const btn = document.querySelector(`#fc-${fc.id} .fc-jump-btn`);
      if (btn && typeof win.startMs === 'number') {
        btn.dataset.jumpMs = String(win.startMs);
        btn.textContent = `▶ 听核查 · ${fmtShortTime(win.startMs / 1000)}`;
      }
    });
    const activeV = getActiveVoiceVariant(ep);
    document.querySelectorAll('.hero-voice-btn[data-voice-id]').forEach((btn) => {
      btn.classList.toggle('active', Boolean(activeV && btn.dataset.voiceId === activeV.id));
    });
    const kickerDur = document.getElementById('hero-kicker-dur');
    if (kickerDur) kickerDur.textContent = getActiveDurationStr(ep);
    syncHeroPlayButton();
  }

  function preloadEpisodeVariantTimelines(ep) {
    const vars = ep?.audio_variants;
    if (!vars || !vars.length) return;
    vars.forEach((v) => {
      if (!v.timestamps_url || state.variantTimelineCache.has(v.timestamps_url)) return;
      fetch(v.timestamps_url)
        .then((r) => (r.ok ? r.json() : null))
        .then((data) => {
          if (data?.lines) {
            state.variantTimelineCache.set(v.timestamps_url, data.lines);
            const activeV = getActiveVoiceVariant(ep);
            if (activeV && activeV.id === v.id) {
              refreshInPlaceTimestampsForEpisode(ep);
              if (state.playingEpisodeId === ep.slug) {
                syncSubtitleHighlight();
                syncTimeEchoPill();
              }
            }
          }
        })
        .catch(() => {});
    });
  }

  function syncDockVoiceControl() {
    if (!els.btnVoiceSwitch) return;
    const ep = state.playingEpisode;
    const vars = ep?.audio_variants;
    if (!ep || !vars || vars.length < 2) {
      els.btnVoiceSwitch.classList.add('hidden');
      return;
    }
    const activeV = getActiveVoiceVariant(ep);
    els.btnVoiceSwitch.classList.remove('hidden');
    els.btnVoiceSwitch.textContent = activeV.label;
    const nextIdx = (vars.findIndex((v) => v.id === activeV.id) + 1) % vars.length;
    els.btnVoiceSwitch.title = `当前：${activeV.label} · 点击切到「${vars[nextIdx].label}」`;
  }

  async function switchEpisodeVoice(ep, targetVariantId) {
    const vars = ep?.audio_variants;
    if (!ep || !vars || vars.length < 2) return;
    const prevVariant = getActiveVoiceVariant(ep);
    const nextVariant = vars.find((v) => v.id === targetVariantId);
    if (!nextVariant || (prevVariant && prevVariant.id === nextVariant.id)) return;

    const oldLines = getActiveSyncedLines(ep);
    const isPlayingThis = state.playingEpisodeId === ep.slug;
    const wasPlaying = isPlayingThis && !els.audio.paused;
    const oldMs = isPlayingThis ? (els.audio.currentTime || 0) * 1000 : 0;
    const pos = findLinePosition(oldLines, oldMs);

    if (nextVariant.timestamps_url && !state.variantTimelineCache.has(nextVariant.timestamps_url)) {
      try {
        const res = await fetch(nextVariant.timestamps_url);
        if (res.ok) {
          const data = await res.json();
          if (data?.lines) state.variantTimelineCache.set(nextVariant.timestamps_url, data.lines);
        }
      } catch (_) {}
    }

    state.activeVoiceBySlug.set(ep.slug, nextVariant.id);
    state.preferredVoiceId = nextVariant.id;
    try { localStorage.setItem(VOICE_PREF_KEY, nextVariant.id); } catch (_) {}

    const newLines = getActiveSyncedLines(ep);
    refreshInPlaceTimestampsForEpisode(ep);

    if (isPlayingThis) {
      const targetLine = newLines[pos.idx] || newLines[0];
      let targetSec = 0;
      if (targetLine && oldMs > 500) {
        const dur = Math.max(0, targetLine.end_ms - targetLine.start_ms);
        const offsetMs = pos.frac < 0.35 ? 0 : Math.min(dur - 250, pos.frac * dur);
        targetSec = Math.max(0, (targetLine.start_ms + Math.max(0, offsetMs)) / 1000);
      }

      playTimeShiftChime(nextVariant.id === 'mm_radio' ? 'back' : 'forward');
      try { els.audio.volume = 0.25; } catch (_) {}
      els.audio.src = nextVariant.audio_url;
      els.audio.playbackRate = SPEEDS[state.speedIdx];
      els.btnDownloadMp3.href = nextVariant.audio_url;
      els.btnDownloadMp3.setAttribute('download', `${ep.slug}-${nextVariant.id}.mp3`);

      const applyResume = () => {
        if (targetSec > 0) els.audio.currentTime = targetSec;
        if (wasPlaying) {
          els.audio.play().catch(() => {});
        }
        setTimeout(() => {
          try { els.audio.volume = 1.0; } catch (_) {}
        }, 120);
        syncSubtitleHighlight();
        syncTimeEchoPill();
        syncHeroPlayButton();
      };

      if (els.audio.readyState < 1) {
        const onMeta = () => {
          els.audio.removeEventListener('loadedmetadata', onMeta);
          applyResume();
        };
        els.audio.addEventListener('loadedmetadata', onMeta);
        els.audio.load();
      } else {
        applyResume();
      }
      syncDockVoiceControl();
      showToast(`已切换声线：${nextVariant.label}${oldMs > 500 ? '（已对齐当前句）' : ''}`, 2800);
    } else {
      syncDockVoiceControl();
      showToast(`已选定声线：${nextVariant.label}，点播放即刻收听`, 2400);
    }
  }

  function showDockForEpisode(ep) {
    const activeV = getActiveVoiceVariant(ep);
    els.playerCover.src = ep.cover;
    els.playerTitle.textContent = ep.title;
    els.btnDownloadMp3.href = getActiveAudioUrl(ep);
    els.btnDownloadMp3.setAttribute('download', activeV ? `${ep.slug}-${activeV.id}.mp3` : `${ep.slug}.mp3`);
    els.dock.classList.remove('hidden');
    document.body.classList.add('has-player-dock');
    syncDockSeriesControls();
    syncDockVoiceControl();
  }

  function startPlayback(ep, opts = {}) {
    const { seekToSec = null, previewDurationSec = null, isPreview = false } = opts;
    const isSame = state.playingEpisodeId === ep.slug;

    state.previewStopAt = null;
    state.previewSlug = null;

    if (!isSame) {
      state.playingEpisodeId = ep.slug;
      state.playingEpisode = ep;
      state.activeLineIndex = -1;
      state.userPausedFollow = false;
      if (state.timeEchoReturn && state.timeEchoReturn.slug !== ep.slug) {
        state.timeEchoReturn = null;
      }
      state.activeTimeEcho = null;
      updateReturnPill();
      preloadEpisodeVariantTimelines(ep);
      els.audio.src = getActiveAudioUrl(ep);
      els.audio.playbackRate = SPEEDS[state.speedIdx];
      els.captionSpeaker.textContent = '';
      els.captionText.textContent = '加载音频中…';
      updateMediaSession(ep);
      prefetchAdjacentSeriesEpisodes(ep);
    }

    showDockForEpisode(ep);
    syncTimeEchoPill();

    const applySeekAndPlay = () => {
      if (typeof seekToSec === 'number' && Number.isFinite(seekToSec)) {
        els.audio.currentTime = Math.max(0, seekToSec);
      }
      if (isPreview && previewDurationSec) {
        state.previewStopAt = els.audio.currentTime + previewDurationSec;
        state.previewSlug = ep.slug;
      }
      els.audio.play().catch(() => {
        showToast('请再次轻触播放键以开始收听');
      });
    };

    if (typeof seekToSec === 'number' && els.audio.readyState < 1) {
      const onMeta = () => {
        els.audio.removeEventListener('loadedmetadata', onMeta);
        applySeekAndPlay();
      };
      els.audio.addEventListener('loadedmetadata', onMeta);
      els.audio.load();
    } else {
      applySeekAndPlay();
    }

    syncHeroPlayButton();
  }

  function syncHeroPlayButton() {
    const btn = document.getElementById('btn-hero-play');
    const restartBtn = document.getElementById('btn-hero-restart');
    const ep = state.currentEpisode;
    if (!btn || !ep) return;

    const isCurrentPlaying = state.playingEpisodeId === ep.slug && !els.audio.paused;
    const isCurrentLoaded = state.playingEpisodeId === ep.slug && els.audio.currentTime > 1;
    const saved = getSavedProgress(ep.slug);

    const playSvg = `<svg viewBox="0 0 24 24" width="16" height="16" fill="currentColor"><path d="M7.5 5.25a1 1 0 0 1 1.5-.86l10.5 6.75a1 1 0 0 1 0 1.72L9 19.61a1 1 0 0 1-1.5-.86V5.25Z"/></svg>`;
    const pauseSvg = `<svg viewBox="0 0 24 24" width="16" height="16" fill="currentColor"><rect x="6.5" y="5" width="4" height="14" rx="1.2"/><rect x="13.5" y="5" width="4" height="14" rx="1.2"/></svg>`;

    const durLabel = getActiveDurationStr(ep);
    if (isCurrentPlaying) {
      const curr = fmtShortTime(els.audio.currentTime);
      btn.innerHTML = `${pauseSvg}<span>暂停播放 · ${curr} / ${escHtml(durLabel)}</span>`;
      btn.classList.add('is-playing');
      if (restartBtn) restartBtn.classList.remove('hidden');
    } else if (isCurrentLoaded) {
      const curr = fmtShortTime(els.audio.currentTime);
      btn.innerHTML = `${playSvg}<span>从 ${curr} 继续 · ${escHtml(durLabel)}</span>`;
      btn.classList.remove('is-playing');
      if (restartBtn) restartBtn.classList.remove('hidden');
    } else if (saved) {
      const tStr = fmtShortTime(saved.time);
      btn.innerHTML = `${playSvg}<span>从 ${tStr} 继续 · ${escHtml(durLabel)}</span>`;
      btn.classList.remove('is-playing');
      if (restartBtn) restartBtn.classList.remove('hidden');
    } else {
      btn.innerHTML = `${playSvg}<span>播放 · ${escHtml(durLabel)}</span>`;
      btn.classList.remove('is-playing');
      if (restartBtn) restartBtn.classList.add('hidden');
    }
  }

  function parseDurationToSec(str) {
    if (!str) return 0;
    const parts = String(str).split(':').map(Number);
    if (parts.length === 2 && Number.isFinite(parts[0]) && Number.isFinite(parts[1])) {
      return parts[0] * 60 + parts[1];
    }
    return 0;
  }

  function compactTrackTitle(ep) {
    let t = ep.title || '';
    t = t.replace(/^孙宇晨《财富自由革命之路》\s*/, '');
    if (ep.series?.title) {
      const base = ep.series.title.replace(/·.*$/, '').trim();
      if (base && t.startsWith(base)) {
        t = t.slice(base.length).replace(/^\s*\d*\s*[：:\s·\-｜|]+/, '');
      }
    }
    return t || ep.title;
  }

  /* ==========================================================================
     Home View (Grouped Series Album Rows + Compact Standalone Cards)
     ========================================================================== */
  function renderHome() {
    state.currentEpisode = null;
    updateReturnPill();
    document.title = '听见逻辑 · InsightCast — 个人知识播客与深度笔记';

    const hasSeries = state.episodes.some((ep) => ep.series && ep.series.id);
    const hasEssay = state.episodes.some((ep) => ep.type === 'essay');
    const q = state.searchQuery.trim().toLowerCase();
    const filtered = state.episodes.filter((ep) => {
      const matchType =
        state.filterType === 'all' ||
        (state.filterType === 'series' ? Boolean(ep.series && ep.series.id) : ep.type === state.filterType);
      const matchQuery = !q ||
        ep.title.toLowerCase().includes(q) ||
        ep.takeaway.toLowerCase().includes(q) ||
        (ep.author || '').toLowerCase().includes(q) ||
        (ep.series && ep.series.title && ep.series.title.toLowerCase().includes(q));
      return matchType && matchQuery;
    });

    // Group series episodes into compact Album shelves; keep standalone episodes separate
    const seriesMap = new Map();
    const standalone = [];
    filtered.forEach((ep) => {
      if (ep.series && ep.series.id && !q) {
        if (!seriesMap.has(ep.series.id)) {
          seriesMap.set(ep.series.id, {
            id: ep.series.id,
            title: ep.series.title,
            description: ep.series.description || '',
            total: ep.series.total || 0,
            roadmap: ep.series.roadmap || [],
            episodes: [],
          });
        }
        seriesMap.get(ep.series.id).episodes.push(ep);
      } else {
        standalone.push(ep);
      }
    });

    const albumsHtml = Array.from(seriesMap.values()).map((album) => {
      album.episodes.sort((a, b) => (a.series?.order || 0) - (b.series?.order || 0));
      const lead = album.episodes[0];
      const totalSec = album.episodes.reduce((acc, e) => acc + parseDurationToSec(e.podcast_duration), 0);
      const totalMin = Math.max(1, Math.round(totalSec / 60));

      // Check most recently listened episode in this series
      let latestResume = null;
      album.episodes.forEach((e) => {
        const p = getSavedProgress(e.slug);
        if (p && (!latestResume || p.updatedAt > latestResume.prog.updatedAt)) {
          latestResume = { ep: e, prog: p };
        }
      });

      const primaryBtnHtml = latestResume
        ? `<button class="btn-primary-play album-cta-btn" data-resume-slug="${escHtml(latestResume.ep.slug)}" data-resume-sec="${latestResume.prog.time}" type="button">
             <svg viewBox="0 0 24 24" width="14" height="14" fill="currentColor"><path d="M7.5 5.25a1 1 0 0 1 1.5-.86l10.5 6.75a1 1 0 0 1 0 1.72L9 19.61a1 1 0 0 1-1.5-.86V5.25Z"/></svg>
             <span>续听第 ${latestResume.ep.series.order} 讲 · ${fmtShortTime(latestResume.prog.time)}</span>
           </button>`
        : `<button class="btn-primary-play album-cta-btn" data-preview-slug="${escHtml(lead.slug)}" type="button">
             <svg viewBox="0 0 24 24" width="14" height="14" fill="currentColor"><path d="M7.5 5.25a1 1 0 0 1 1.5-.86l10.5 6.75a1 1 0 0 1 0 1.72L9 19.61a1 1 0 0 1-1.5-.86V5.25Z"/></svg>
             <span>试听精彩 30 秒</span>
           </button>`;

      const isFullPrivateAlbum = album.episodes.length > 0 && album.episodes.every((e) => e.private);

      const tracksHtml = album.episodes.map((ep, idx) => {
        const num = String(ep.series?.order || idx + 1).padStart(2, '0');
        const saved = getSavedProgress(ep.slug);
        const isPlayingThis = state.playingEpisodeId === ep.slug && !els.audio.paused;
        const privRowPill = ep.private && !isFullPrivateAlbum
          ? `<span class="private-pill" style="margin-right:4px">仅自己可见</span>`
          : '';
        const statusMeta = isPlayingThis
          ? `<span class="track-status playing">播放中</span>`
          : saved
            ? `<span class="track-status resume">续听 ${fmtShortTime(saved.time)}</span>`
            : `<span class="track-dur">${escHtml(ep.podcast_duration)}</span>`;
        return `
          <button class="album-track-row" data-slug="${escHtml(ep.slug)}" type="button">
            <img class="track-thumb" src="${escHtml(ep.cover)}" alt="" loading="lazy" />
            <span class="track-num">${num}</span>
            <span class="track-title">${privRowPill}${escHtml(compactTrackTitle(ep))}</span>
            ${statusMeta}
            <span class="track-arrow" aria-hidden="true">›</span>
          </button>
        `;
      }).join('');

      const publishedOrders = new Set(album.episodes.map((e) => e.series?.order));
      const upcomingRowsHtml = (album.roadmap || [])
        .filter((r) => !publishedOrders.has(r.order))
        .sort((a, b) => (a.order || 0) - (b.order || 0))
        .map((r) => {
          const num = String(r.order).padStart(2, '0');
          return `
            <div class="album-track-row upcoming" aria-disabled="true">
              <span class="track-thumb-placeholder" aria-hidden="true">${num}</span>
              <span class="track-num">${num}</span>
              <span class="track-title">${escHtml(r.title)}</span>
              <span class="track-status upcoming-tag">待更</span>
              <span class="track-arrow" aria-hidden="true"></span>
            </div>
          `;
        }).join('');

      const countSummary = album.total > album.episodes.length
        ? `已更 ${album.episodes.length} / ${album.total} 讲 · 共 ${totalMin} 分钟`
        : `全 ${album.episodes.length} 讲 · 共 ${totalMin} 分钟`;

      const privateAlbumPill = isFullPrivateAlbum ? `<span class="private-pill">仅自己可见</span>` : '';

      return `
        <section class="series-album-card">
          <div class="album-header">
            <img class="album-cover" src="${escHtml(lead.cover)}" alt="${escHtml(album.title)}" />
            <div class="album-info">
              <div class="album-kicker">
                <span class="album-badge">连载专辑</span>
                ${privateAlbumPill}
                <span>${countSummary}</span>
              </div>
              <h2 class="album-title">${escHtml(album.title)}</h2>
              <p class="album-desc">${escHtml(album.description || '145 篇专栏脱水重组为 5 期精讲，结合 2016→2026 十年真实新闻复盘。')}</p>
            </div>
            <div class="album-head-actions">
              ${primaryBtnHtml}
            </div>
          </div>
          <div class="album-track-list">${tracksHtml}${upcomingRowsHtml}</div>
        </section>
      `;
    }).join('');

    const standaloneHtml = standalone.length
      ? `
        ${seriesMap.size > 0 ? `<div class="home-section-label">${q ? `搜索结果 (${standalone.length})` : '单期精选'}</div>` : ''}
        <section class="episode-grid">
          ${standalone.map((ep) => {
            const saved = getSavedProgress(ep.slug);
            const resumeTag = saved
              ? `<span class="card-resume-tag">续听 ${fmtShortTime(saved.time)}</span>`
              : '';
            const partTag = ep.series
              ? `<span class="card-series-inline">${escHtml(ep.series.part_label || '')}</span>`
              : '';
            const privTag = ep.private ? `<span class="private-pill">仅自己可见</span>` : '';
            return `
            <article class="episode-card" data-slug="${escHtml(ep.slug)}">
              <div class="card-cover-wrap">
                <img src="${escHtml(ep.cover)}" alt="${escHtml(ep.title)}" loading="lazy" />
                <span class="card-duration-tag">${escHtml(ep.podcast_duration)}</span>
              </div>
              <div class="card-body">
                <div class="card-meta-row">
                  <span class="card-type-inline">${escHtml(ep.type_label)}</span>
                  ${privTag}
                  ${partTag}
                  <span>${escHtml(ep.issue_no)}</span>
                  ${resumeTag}
                </div>
                <h2 class="card-title">${escHtml(ep.title)}</h2>
                <p class="card-takeaway">${escHtml(shortHook(ep.takeaway, 56))}</p>
              </div>
            </article>
          `;
          }).join('')}
        </section>
      `
      : '';

    const emptyHtml = (!albumsHtml && !standaloneHtml)
      ? `<div class="loading-state">暂无匹配的节目内容</div>`
      : '';

    const seriesPillHtml = hasSeries
      ? `<button class="filter-pill ${state.filterType === 'series' ? 'active' : ''}" data-type="series">连载专辑</button>`
      : '';
    const essayPillHtml = hasEssay
      ? `<button class="filter-pill ${state.filterType === 'essay' ? 'active' : ''}" data-type="essay">原创</button>`
      : '';

    els.root.innerHTML = `
      <section class="home-masthead">
        <h1>戴上耳机 听点有意思的</h1>
        <p>坐地铁、做有氧，顺手听一集。小桑和布拿拿陪你聊聊好书、好视频，说不定哪句话就让你觉得，诶，这事儿还能这么看？想回头细看，还有图文笔记。</p>
      </section>
      <div class="filter-toolbar">
        <div class="filter-pills">
          <button class="filter-pill ${state.filterType === 'all' ? 'active' : ''}" data-type="all">全部 (${state.episodes.length})</button>
          ${essayPillHtml}
          ${seriesPillHtml}
          <button class="filter-pill ${state.filterType === 'video' ? 'active' : ''}" data-type="video">视频</button>
          <button class="filter-pill ${state.filterType === 'book' ? 'active' : ''}" data-type="book">书籍</button>
          <button class="filter-pill ${state.filterType === 'guide' ? 'active' : ''}" data-type="guide">导览</button>
        </div>
        <label class="search-box">
          <svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="2"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>
          <input id="search-input" type="search" placeholder="搜索节目、专辑或作者..." value="${escHtml(state.searchQuery)}" />
        </label>
      </div>
      ${albumsHtml}
      ${standaloneHtml}
      ${emptyHtml}
    `;

    els.root.querySelectorAll('.album-cta-btn[data-preview-slug]').forEach((btn) => {
      btn.addEventListener('click', async () => {
        const slug = btn.dataset.previewSlug;
        try {
          const fullEp = await loadEpisodeDetail(slug);
          const metaEp = state.episodes.find((e) => e.slug === slug);
          const cfg = metaEp?.preview || fullEp?.preview || PREVIEW_CONFIG[slug] || { startSec: 15, durationSec: 30, label: '精彩片段' };
          startPlayback(fullEp, { seekToSec: cfg.startSec, previewDurationSec: cfg.durationSec, isPreview: true });
          showToast(`试听 30 秒：${cfg.label}`, 3400);
        } catch (_) {
          navigateTo(slug);
        }
      });
    });

    els.root.querySelectorAll('.album-cta-btn[data-resume-slug]').forEach((btn) => {
      btn.addEventListener('click', async () => {
        const slug = btn.dataset.resumeSlug;
        const sec = Number(btn.dataset.resumeSec || 0);
        try {
          const fullEp = await loadEpisodeDetail(slug);
          startPlayback(fullEp, { seekToSec: sec });
          showToast(`已从 ${fmtShortTime(sec)} 继续播放`);
        } catch (_) {
          navigateTo(slug);
        }
      });
    });

    els.root.querySelectorAll('.album-track-row[data-slug]').forEach((row) => {
      row.addEventListener('click', () => navigateTo(row.dataset.slug));
    });

    els.root.querySelectorAll('.filter-pill').forEach((btn) => {
      btn.addEventListener('click', () => {
        state.filterType = btn.dataset.type;
        renderHome();
      });
    });

    const searchInput = document.getElementById('search-input');
    if (searchInput) {
      searchInput.addEventListener('input', (e) => {
        state.searchQuery = e.target.value;
        renderHome();
      });
    }

    els.root.querySelectorAll('.episode-card').forEach((card) => {
      card.addEventListener('click', () => navigateTo(card.dataset.slug));
    });
  }

  /* ==========================================================================
     Episode Detail View (Mobile-First Above-the-Fold Play + Calm Reading)
     ========================================================================== */
  function findBestJumpMsForTakeaway(ep, takeaway, idx) {
    if (typeof takeaway.jump_ms === 'number') return takeaway.jump_ms;
    const lines = ep.synced_lines || [];
    if (!lines.length) return null;
    const rawKeywords = `${takeaway.title || ''} ${takeaway.detail || ''}`
      .replace(/[《》「」【】（）()：:，。、·\-—\d\s]/g, ' ')
      .split(/\s+/)
      .filter((w) => w.length >= 2);
    // Extract 2-char bigrams from title for reliable Chinese matching
    const titleClean = (takeaway.title || '').replace(/[^\u4e00-\u9fa5a-zA-Z]/g, '');
    const tokens = new Set();
    for (let i = 0; i < titleClean.length - 1; i++) {
      tokens.add(titleClean.slice(i, i + 2));
    }
    rawKeywords.forEach((w) => { if (w.length <= 6) tokens.add(w); });

    let bestScore = 0;
    let bestMs = null;
    lines.forEach((line, li) => {
      if (li === 0) return; // skip intro greeting
      const hay = `${line.section || ''} ${line.text || ''}`;
      let score = 0;
      tokens.forEach((tk) => {
        if (hay.includes(tk)) score += tk.length >= 3 ? 2 : 1;
      });
      if (score > bestScore) {
        bestScore = score;
        bestMs = line.start_ms;
      }
    });
    if (bestScore >= 2 && bestMs !== null) return bestMs;
    const total = ep.summary?.takeaways?.length || 1;
    const fallbackIdx = Math.min(lines.length - 1, Math.max(1, Math.floor(((idx + 0.5) / total) * lines.length)));
    return lines[fallbackIdx]?.start_ms ?? null;
  }

  function renderEpisode(ep) {
    state.currentEpisode = ep;
    state.userPausedFollow = false;
    preloadEpisodeVariantTimelines(ep);
    document.title = `${ep.title} — 听见逻辑 · InsightCast`;

    const takeawaysHtml = (ep.summary.takeaways || []).map((t, i) => {
      const jumpMs = findBestJumpMsForTakeaway(ep, t, i);
      const jumpBtn = jumpMs !== null
        ? `<button class="takeaway-jump-btn" data-jump-ms="${jumpMs}" type="button" title="直接播放音频对应段落">▶ 听这段 · ${fmtShortTime(jumpMs / 1000)}</button>`
        : '';
      return `
      <li class="takeaway-item">
        <span class="takeaway-num">0${i + 1}</span>
        <div>
          <div class="takeaway-head">
            <strong>${escHtml(t.title)}</strong>
            ${jumpBtn}
          </div>
          <p>${escHtml(t.detail)}</p>
        </div>
      </li>
    `;
    }).join('');

    const logicStepsHtml = (ep.logic.steps || []).map((s) => `
      <div class="logic-step">
        <span class="logic-step-tag">${escHtml(s.tag)}</span>
        <h3>${escHtml(s.title)}</h3>
        <p>${escHtml(s.detail)}</p>
      </div>
    `).join('');

    let factChecksSectionHtml = '';
    if (ep.fact_checks && ep.fact_checks.length) {
      const counts = { verified: 0, nuanced: 0, caution: 0 };
      ep.fact_checks.forEach((fc) => {
        const g = fc.grade || 'nuanced';
        if (counts[g] !== undefined) counts[g] += 1;
      });
      const cardsHtml = ep.fact_checks.map((fc) => {
        const g = fc.grade || 'nuanced';
        const tsLink = fc.source_ts_url
          ? `<a class="fc-ts-link" href="${escHtml(fc.source_ts_url)}" target="_blank" rel="noopener">原片 ${escHtml(fc.source_ts || '')} ↗</a>`
          : (fc.source_ts ? `<span class="fc-ts-link">原片 ${escHtml(fc.source_ts)}</span>` : '');
        const win = getFactCheckWindow(ep, fc);
        const jumpBtn = typeof win.startMs === 'number'
          ? `<button class="takeaway-jump-btn fc-jump-btn" data-jump-ms="${win.startMs}" type="button" title="跳到播客核查这段">▶ 听核查 · ${fmtShortTime(win.startMs / 1000)}</button>`
          : '';
        const srcLink = fc.source_url
          ? `<a class="fc-src-link" href="${escHtml(fc.source_url)}" target="_blank" rel="noopener">信源：${escHtml(fc.source_label || '查看原文')} ↗</a>`
          : (fc.source_label ? `<span class="fc-src-link">出处：${escHtml(fc.source_label)}</span>` : '');
        return `
          <div class="fc-card fc-grade-${escHtml(g)}" id="fc-${escHtml(fc.id)}">
            <div class="fc-card-top">
              <span class="fc-badge fc-badge-${escHtml(g)}">${escHtml(fc.grade_label)}</span>
              ${tsLink}
            </div>
            <h3 class="fc-claim">${escHtml(fc.claim)}</h3>
            <p class="fc-verdict">${escHtml(fc.verdict)}</p>
            <div class="fc-card-foot">
              ${jumpBtn}
              ${srcLink}
            </div>
          </div>
        `;
      }).join('');

      factChecksSectionHtml = `
        <article class="editorial-section fact-check-section" id="fact-check-ledger">
          <div class="fc-header">
            <div>
              <div class="section-eyebrow">事实核查 · 证据分级账本</div>
              <h2>${escHtml(ep.fact_check_heading || '关键说法逐条验货')}</h2>
              <p class="fc-subtitle">${escHtml(ep.fact_check_subtitle || '每条结论均标注原片时间戳、证据强弱等级与公开一手信源，只摆事实、不贴主观标签。')}</p>
            </div>
            <div class="fc-score-strip" aria-label="核查分级统计">
              ${counts.verified ? `<span class="fc-badge fc-badge-verified">强证据支持 ${counts.verified}</span>` : ''}
              ${counts.nuanced ? `<span class="fc-badge fc-badge-nuanced">部分成立/有前提 ${counts.nuanced}</span>` : ''}
              ${counts.caution ? `<span class="fc-badge fc-badge-caution">存夸大/物理瓶颈 ${counts.caution}</span>` : ''}
            </div>
          </div>
          <div class="fc-grid">${cardsHtml}</div>
        </article>
      `;
    }

    const echoByLineIdx = new Map();
    (ep.time_echoes || []).forEach((ec) => {
      if (typeof ec.from_line_idx === 'number') echoByLineIdx.set(ec.from_line_idx, ec);
    });

    let lastSection = null;
    const syncedLinesHtml = getActiveSyncedLines(ep).map((line, idx) => {
      let divider = '';
      if (line.section && line.section !== lastSection) {
        lastSection = line.section;
        divider = `<div class="sub-section-divider">${escHtml(line.section)}</div>`;
      }
      const spClass = line.speaker === 'M' ? 'male' : 'female';
      const lineEcho = echoByLineIdx.get(idx);
      const echoInlineBtn = lineEcho
        ? `<button class="sub-echo-btn" data-sub-echo-id="${escHtml(lineEcho.id)}" type="button" title="直接切到十年后的同一句话">⇄ 听十年后</button>`
        : '';
      return `${divider}
        <div class="sub-line" data-idx="${idx}" data-start="${line.start_ms}">
          <span class="sub-time">${fmtTime(line.start_ms / 1000)}</span>
          <div>
            <div class="sub-head-row">
              <span class="sub-speaker ${spClass}">${escHtml(line.name)}</span>
              ${echoInlineBtn}
            </div>
            <p class="sub-text">${escHtml(line.text)}</p>
          </div>
        </div>
      `;
    }).join('');

    const rawParasHtml = (ep.original_transcript || []).map((p) =>
      `<p class="transcript-para">${escHtml(p)}</p>`
    ).join('');

    const sourceLinkHtml = ep.source_url
      ? `<a class="btn-secondary-link" href="${escHtml(ep.source_url)}" target="_blank" rel="noopener">查看原始来源 ↗</a>`
      : '';

    const srtDownloadHtml = ep.srt_url
      ? `<a class="btn-secondary-link" href="${escHtml(ep.srt_url)}" download="${escHtml(ep.slug)}.srt">下载 SRT 字幕</a>`
      : '';

    let seriesPanelHtml = '';
    let heroSeriesBarHtml = '';
    if (ep.series && ep.series.id) {
      prefetchAdjacentSeriesEpisodes(ep);
      const siblings = state.episodes
        .filter((e) => e.series && e.series.id === ep.series.id)
        .sort((a, b) => (a.series?.order || 0) - (b.series?.order || 0));
      const siblingMap = new Map(siblings.map((s) => [s.series.order, s]));
      const total = ep.series.total || siblings.length;
      const roadmap = ep.series.roadmap || [];

      const itemsHtml = [];
      const quickPickerRows = [];
      for (let i = 1; i <= total; i++) {
        const pub = siblingMap.get(i);
        const planned = roadmap.find((r) => r.order === i);
        if (pub) {
          const isCurr = pub.slug === ep.slug;
          const isPlayingThis = state.playingEpisodeId === pub.slug && !els.audio.paused;
          const saved = getSavedProgress(pub.slug);
          const quickStatus = isPlayingThis
            ? `<span class="hero-series-status playing">播放中</span>`
            : isCurr
              ? `<span class="hero-series-status current">当前</span>`
              : saved
                ? `<span class="hero-series-status resume">续听 ${fmtShortTime(saved.time)}</span>`
                : `<span class="hero-series-dur">${escHtml(pub.podcast_duration)}</span>`;
          quickPickerRows.push(`
            <div class="hero-series-row ${isCurr ? 'current' : ''}" data-series-row="${escHtml(pub.slug)}">
              <button class="hero-series-row-main" data-slug="${escHtml(pub.slug)}" type="button">
                <span class="hero-series-idx">0${i}</span>
                <span class="hero-series-title">${escHtml(compactTrackTitle(pub))}</span>
                ${quickStatus}
              </button>
              ${!isCurr ? `<button class="hero-series-play-btn" data-play-slug="${escHtml(pub.slug)}" type="button" title="切到并立即播放第 ${i} 讲" aria-label="立即播放第 ${i} 讲">▶</button>` : ''}
            </div>
          `);
          itemsHtml.push(`
            <button class="series-step-btn ${isCurr ? 'current' : ''}" data-slug="${escHtml(pub.slug)}" type="button">
              <span class="series-step-idx">0${i}</span>
              <span class="series-step-info">
                <strong>${escHtml(pub.series.part_label || pub.issue_no)} · ${escHtml(pub.title)}</strong>
                <small>${isCurr ? '当前正在收听/阅读' : `${pub.podcast_duration} · 点击切换`}</small>
              </span>
              <span class="series-step-state">${isCurr ? '当前' : '→'}</span>
            </button>
          `);
        } else if (planned) {
          itemsHtml.push(`
            <div class="series-step-btn upcoming" aria-disabled="true">
              <span class="series-step-idx">0${i}</span>
              <span class="series-step-info">
                <strong>${escHtml(planned.label)} · ${escHtml(planned.title)}</strong>
                <small>${escHtml(planned.hint || '连载制作中')}</small>
              </span>
              <span class="series-step-state muted">待更</span>
            </div>
          `);
        }
      }

      const prevEp = siblingMap.get((ep.series.order || 0) - 1);
      const nextEp = siblingMap.get((ep.series.order || 0) + 1);

      heroSeriesBarHtml = `
        <div class="hero-series-wrap">
          <div class="hero-series-strip">
            <button class="hero-series-nav-btn" id="btn-hero-prev" data-slug="${prevEp ? escHtml(prevEp.slug) : ''}" type="button" ${prevEp ? '' : 'disabled'} title="${prevEp ? `上一讲：${escHtml(prevEp.series.part_label || prevEp.issue_no)}` : '已是第一讲'}">
              <span>← 上一讲</span>
            </button>
            <button class="hero-series-picker-btn" id="btn-hero-series-picker" type="button" aria-expanded="false">
              <span class="hero-series-count">连载 ${ep.series.order || 1}/${total} 讲</span>
              <span class="hero-series-picker-hint">选集</span>
              <svg class="picker-chevron" viewBox="0 0 24 24" width="13" height="13" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="m6 9 6 6 6-6"/></svg>
            </button>
            <button class="hero-series-nav-btn next" id="btn-hero-next" data-slug="${nextEp ? escHtml(nextEp.slug) : ''}" type="button" ${nextEp ? '' : 'disabled'} title="${nextEp ? `下一讲：${escHtml(nextEp.series.part_label || nextEp.issue_no)}` : '已是最后一讲'}">
              <span>下一讲 →</span>
            </button>
          </div>
          <div class="hero-series-drawer hidden" id="hero-series-drawer">
            <div class="hero-series-drawer-head">
              <span>${escHtml(ep.series.title)}</span>
              <button type="button" class="hero-autonext-chip ${state.autoNext ? 'active' : ''}" id="btn-hero-autonext">播完自动连播：${state.autoNext ? '开' : '关'}</button>
            </div>
            <div class="hero-series-list">${quickPickerRows.join('')}</div>
          </div>
        </div>
      `;

      const navHtml = (prevEp || nextEp)
        ? `<div class="series-prev-next">
            ${prevEp ? `<button class="series-jump-btn" data-slug="${escHtml(prevEp.slug)}" type="button">← 上一讲：${escHtml(prevEp.series.part_label || prevEp.issue_no)}</button>` : '<span></span>'}
            ${nextEp ? `<button class="series-jump-btn" data-slug="${escHtml(nextEp.slug)}" type="button">下一讲：${escHtml(nextEp.series.part_label || nextEp.issue_no)} →</button>` : '<span></span>'}
          </div>`
        : '';

      seriesPanelHtml = `
        <section class="series-navigator">
          <div class="series-nav-header">
            <div>
              <div class="section-eyebrow">连载专辑 · 全套目录</div>
              <h2>${escHtml(ep.series.title)}</h2>
            </div>
            <span class="series-progress-pill">已更新 ${siblings.length} / ${total} 讲</span>
          </div>
          <div class="series-steps-list">${itemsHtml.join('')}</div>
          ${navHtml}
        </section>
      `;
    }

    const kickerPart = ep.series?.part_label || ep.type_label;
    const oneLineHook = shortHook(ep.takeaway, 62);
    const activeVoice = getActiveVoiceVariant(ep);
    const heroVoiceBarHtml = (ep.audio_variants && ep.audio_variants.length > 1)
      ? `<div class="hero-voice-bar" role="group" aria-label="切换主播声线">
          <span class="hero-voice-label">声线</span>
          <div class="hero-voice-pills">
            ${ep.audio_variants.map((v) => `
              <button class="hero-voice-btn ${activeVoice && v.id === activeVoice.id ? 'active' : ''}" data-voice-id="${escHtml(v.id)}" type="button" title="${escHtml(v.desc || v.label)}">
                <span>${escHtml(v.label)}</span>
              </button>
            `).join('')}
          </div>
          <span class="hero-voice-hint">随时无痛切换 · 自动对齐当前句</span>
        </div>`
      : '';

    els.root.innerHTML = `
      <div class="detail-topbar">
        <button class="back-btn" id="btn-back-home" type="button">← 全部节目</button>
        ${ep.private
          ? `<span class="private-pill">仅自己可见</span>`
          : `<button class="share-btn" id="btn-share" type="button">
              <svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="18" cy="5" r="3"/><circle cx="6" cy="12" r="3"/><circle cx="18" cy="19" r="3"/><path d="m8.59 13.51 6.83 3.98m-.01-10.98-6.82 3.98"/></svg>
              分享
            </button>`}
      </div>

      <!-- Above-the-Fold Compact Hero: Small Glass Cover + Short Title + 1-Line Hook + Prominent Play CTA -->
      <section class="episode-hero">
        <div class="hero-compact-grid">
          <div class="hero-media">
            <img src="${escHtml(ep.cover)}" alt="${escHtml(ep.title)}" />
          </div>
          <div class="hero-head-meta">
            <div class="hero-kicker">
              <span>${escHtml(ep.issue_no)}</span>
              <span class="kicker-dot">·</span>
              <span>${escHtml(kickerPart)}</span>
              <span class="kicker-dot">·</span>
              <span id="hero-kicker-dur">${escHtml(getActiveDurationStr(ep))}</span>
            </div>
            <h1>${escHtml(ep.title)}</h1>
            <p class="hero-hook">${escHtml(oneLineHook)}</p>
          </div>
        </div>
        <div class="hero-play-bar">
          <button class="btn-primary-play hero-main-cta" id="btn-hero-play" type="button">
            <svg viewBox="0 0 24 24" width="16" height="16" fill="currentColor"><path d="M7.5 5.25a1 1 0 0 1 1.5-.86l10.5 6.75a1 1 0 0 1 0 1.72L9 19.61a1 1 0 0 1-1.5-.86V5.25Z"/></svg>
            <span>播放 · ${escHtml(getActiveDurationStr(ep))}</span>
          </button>
          <button class="btn-secondary-link hidden" id="btn-hero-restart" type="button">重头听</button>
        </div>
        ${heroVoiceBarHtml}
        ${heroSeriesBarHtml}
      </section>

      <nav class="tabs-bar" aria-label="内容视图切换">
        <div class="tabs-segmented" role="tablist">
          <button class="tab-btn ${state.activeTab === 'summary' ? 'active' : ''}" data-tab="summary" role="tab">图文总结</button>
          <button class="tab-btn ${state.activeTab === 'subtitles' ? 'active' : ''}" data-tab="subtitles" role="tab">同步字幕</button>
          <button class="tab-btn ${state.activeTab === 'transcript' ? 'active' : ''}" data-tab="transcript" role="tab">${escHtml(ep.transcript_tab_label || '原文')}</button>
        </div>
      </nav>

      <section id="panel-summary" class="tab-panel ${state.activeTab === 'summary' ? 'active' : ''}">
        <article class="editorial-section">
          <div class="section-eyebrow">模块一 · 核心内容脉络</div>
          <h2>核心要点与结论</h2>
          <div class="conclusion-callout">${escHtml(ep.summary.core_conclusion)}</div>
          ${(ep.time_echoes && ep.time_echoes.length) ? `
            <div class="echo-quick-bar" aria-label="一句话听两遍 · 2016 与 2026 实时对照">
              <span class="echo-quick-label">⇄ 一句话听两遍</span>
              <div class="echo-quick-pills">
                ${ep.time_echoes.map((ec) => `<button class="echo-quick-pill" data-echo-id="${escHtml(ec.id)}" type="button">${escHtml(ec.short_label || ec.quote)}</button>`).join('')}
              </div>
            </div>
          ` : ''}
          <ul class="takeaway-list">${takeawaysHtml}</ul>
          ${ep.summary.diagram_svg ? `
            <div class="diagram-frame">
              ${ep.summary.diagram_svg}
              <div class="diagram-caption">${escHtml(ep.summary.diagram_caption || '结构化逻辑图解')}</div>
            </div>
          ` : ''}
        </article>

        ${factChecksSectionHtml}

        <article class="editorial-section">
          <div class="logic-header" id="logic-toggle-header">
            <div>
              <div class="section-eyebrow sage">模块二 · 深度拆解</div>
              <h2>${escHtml(ep.logic.heading || '底层思考逻辑拆解')}</h2>
            </div>
            <button class="logic-toggle-btn" id="logic-toggle-btn" type="button">收起</button>
          </div>
          <div class="logic-body" id="logic-body">
            <div class="logic-grid">${logicStepsHtml}</div>
            ${ep.logic.formula ? `
              <div class="formula-box">
                <strong>可迁移思维公式</strong>
                <p>${escHtml(ep.logic.formula)}</p>
              </div>
            ` : ''}
          </div>
        </article>

        <!-- Moved below main notes: Full Intro & Episode Specs -->
        <article class="editorial-section episode-about-card">
          <div class="section-eyebrow">关于本期</div>
          <p class="about-full-desc">${escHtml(ep.takeaway)}</p>
          <div class="diagnostic-strip" aria-label="节目信息">
            <div class="diag-item">
              <span class="diag-label">原始素材</span>
              <span class="diag-value">${escHtml(ep.diagnostic.source_length)}</span>
            </div>
            <div class="diag-item">
              <span class="diag-label">制作形式</span>
              <span class="diag-value">${escHtml(ep.podcast_duration)} ${/单人/.test(ep.podcast_mode || '') ? escHtml(ep.podcast_mode) : `双人播客 · ${escHtml(ep.podcast_mode)}`}</span>
            </div>
            <div class="diag-item">
              <span class="diag-label">讲法亮点</span>
              <span class="diag-value">${escHtml(ep.diagnostic.podcast_strategy)}</span>
            </div>
          </div>
          <div class="about-links">
            ${sourceLinkHtml}
            ${srtDownloadHtml}
          </div>
        </article>
      </section>

      <section id="panel-subtitles" class="tab-panel ${state.activeTab === 'subtitles' ? 'active' : ''}">
        <div class="sync-toolbar">
          <span class="sync-hint">轻点任意一句，立即跳到对应位置播放</span>
          <div class="sync-controls">
            <button id="btn-autoscroll" class="toggle-chip ${state.autoScroll ? 'active' : ''}" type="button">
              自动跟随：${state.autoScroll ? '开' : '关'}
            </button>
          </div>
        </div>
        <div class="subtitle-stream" id="subtitle-stream">${syncedLinesHtml}</div>
      </section>

      <section id="panel-transcript" class="tab-panel ${state.activeTab === 'transcript' ? 'active' : ''}">
        <div class="transcript-box">
          <div class="transcript-header">
            <h2>${escHtml(ep.transcript_tab_label || '原文逐字稿')}</h2>
            <button id="btn-copy-raw" class="btn-secondary-link" type="button">复制全文</button>
          </div>
          <div>${rawParasHtml}</div>
        </div>
      </section>

      ${seriesPanelHtml}
    `;

    // Bind interactions
    document.getElementById('btn-back-home').addEventListener('click', () => navigateTo(null));

    const handleInPageSeriesSwitch = (targetSlug, forceAutoPlay = false) => {
      if (!targetSlug || targetSlug === ep.slug) return;
      const shouldPlay =
        forceAutoPlay ||
        (state.playingEpisodeId === ep.slug && (!els.audio.paused || els.audio.ended || els.audio.currentTime > 1));
      if (shouldPlay) {
        playSeriesEpisodeBySlug(targetSlug, {
          forceNavigate: true,
          toastPrefix: '已切播',
        });
      } else {
        navigateTo(targetSlug);
      }
    };

    els.root.querySelectorAll('.series-step-btn[data-slug], .series-jump-btn[data-slug], .hero-series-nav-btn[data-slug], .hero-series-row-main[data-slug]').forEach((btn) => {
      btn.addEventListener('click', () => {
        if (btn.disabled) return;
        handleInPageSeriesSwitch(btn.dataset.slug, false);
      });
    });

    els.root.querySelectorAll('.hero-series-play-btn[data-play-slug]').forEach((btn) => {
      btn.addEventListener('click', (e) => {
        e.stopPropagation();
        handleInPageSeriesSwitch(btn.dataset.playSlug, true);
      });
    });

    const pickerBtn = document.getElementById('btn-hero-series-picker');
    const pickerDrawer = document.getElementById('hero-series-drawer');
    if (pickerBtn && pickerDrawer) {
      pickerBtn.addEventListener('click', () => {
        const isOpen = !pickerDrawer.classList.toggle('hidden');
        pickerBtn.setAttribute('aria-expanded', String(isOpen));
        pickerBtn.classList.toggle('open', isOpen);
      });
    }

    const heroAutoNextBtn = document.getElementById('btn-hero-autonext');
    if (heroAutoNextBtn) {
      heroAutoNextBtn.addEventListener('click', () => {
        state.autoNext = !state.autoNext;
        try { localStorage.setItem(AUTONEXT_KEY, String(state.autoNext)); } catch (_) {}
        heroAutoNextBtn.classList.toggle('active', state.autoNext);
        heroAutoNextBtn.textContent = `播完自动连播：${state.autoNext ? '开' : '关'}`;
        syncDockSeriesControls();
        showToast(state.autoNext ? '已开启：连载播完自动播放下一讲' : '已关闭：播完后停在本讲');
      });
    }

    const btnShare = document.getElementById('btn-share');
    if (btnShare) {
      btnShare.addEventListener('click', async () => {
        const shareUrl = window.location.href;
        if (navigator.share && /^https?:/.test(shareUrl)) {
          try {
            await navigator.share({ title: ep.title, text: ep.takeaway, url: shareUrl });
            return;
          } catch (_) {}
        }
        try {
          await navigator.clipboard.writeText(shareUrl);
          showToast('分享链接已复制，发给朋友即可打开收听');
        } catch (_) {
          showToast('可复制浏览器地址栏链接分享给朋友');
        }
      });
    }

    // Main Play CTA: plays/pauses IN PLACE without forcing a tab switch!
    document.getElementById('btn-hero-play').addEventListener('click', () => {
      if (state.playingEpisodeId === ep.slug) {
        if (els.audio.paused) {
          els.audio.play().catch(() => {});
        } else {
          els.audio.pause();
        }
        syncHeroPlayButton();
        return;
      }
      const saved = getSavedProgress(ep.slug);
      startPlayback(ep, { seekToSec: saved ? saved.time : 0 });
      if (saved) showToast(`已从 ${fmtShortTime(saved.time)} 继续播放`);
    });

    document.getElementById('btn-hero-restart').addEventListener('click', () => {
      saveProgress(ep.slug, 0, els.audio.duration || 0, true);
      startPlayback(ep, { seekToSec: 0 });
      showToast('已从头开始播放');
    });

    els.root.querySelectorAll('.hero-voice-btn[data-voice-id]').forEach((btn) => {
      btn.addEventListener('click', () => {
        switchEpisodeVoice(ep, btn.dataset.voiceId);
      });
    });

    els.root.querySelectorAll('.tab-btn').forEach((btn) => {
      btn.addEventListener('click', () => switchTab(btn.dataset.tab));
    });

    const logicHeader = document.getElementById('logic-toggle-header');
    const logicBody = document.getElementById('logic-body');
    const logicBtn = document.getElementById('logic-toggle-btn');
    logicHeader.addEventListener('click', () => {
      const collapsed = logicBody.classList.toggle('collapsed');
      logicBtn.textContent = collapsed ? '展开深究' : '收起';
    });

    document.getElementById('btn-autoscroll').addEventListener('click', (e) => {
      state.autoScroll = !state.autoScroll;
      state.userPausedFollow = false;
      e.target.classList.toggle('active', state.autoScroll);
      e.target.textContent = `自动跟随：${state.autoScroll ? '开' : '关'}`;
      updateReturnPill();
    });

    els.root.querySelectorAll('.takeaway-jump-btn').forEach((btn) => {
      btn.addEventListener('click', () => {
        const ms = Number(btn.dataset.jumpMs || 0);
        startPlayback(ep, { seekToSec: ms / 1000 });
        showToast(`已跳至 ${fmtShortTime(ms / 1000)} 播放对应段落`);
      });
    });

    els.root.querySelectorAll('.echo-quick-pill[data-echo-id]').forEach((btn) => {
      btn.addEventListener('click', () => {
        const echo = (ep.time_echoes || []).find((x) => x.id === btn.dataset.echoId);
        if (!echo) return;
        state.timeEchoReturn = null;
        startPlayback(ep, { seekToSec: echo.from_start_ms / 1000 });
        syncTimeEchoPill();
        showToast('正在听 2016 原话，随时点下方「⇄ 听十年后」切换年代', 3200);
      });
    });

    els.root.querySelectorAll('.sub-echo-btn[data-sub-echo-id]').forEach((btn) => {
      btn.addEventListener('click', (e) => {
        e.stopPropagation();
        const echo = (ep.time_echoes || []).find((x) => x.id === btn.dataset.subEchoId);
        if (!echo) return;
        jumpToTimeEcho(ep, echo, echo.from_start_ms / 1000);
      });
    });

    els.root.querySelectorAll('.sub-line').forEach((row) => {
      row.addEventListener('click', () => {
        const ms = Number(row.dataset.start || 0);
        state.userPausedFollow = false;
        updateReturnPill();
        startPlayback(ep, { seekToSec: ms / 1000 });
      });
    });

    document.getElementById('btn-copy-raw').addEventListener('click', async () => {
      const text = (ep.original_transcript || []).join('\n\n');
      try {
        await navigator.clipboard.writeText(text);
        showToast('原文内容已复制到剪贴板');
      } catch (_) {
        showToast('复制失败，请手动选中文本');
      }
    });

    syncHeroPlayButton();
    syncSubtitleHighlight();
  }

  function switchTab(tabName) {
    state.activeTab = tabName;
    els.root.querySelectorAll('.tab-btn').forEach((b) => {
      b.classList.toggle('active', b.dataset.tab === tabName);
    });
    els.root.querySelectorAll('.tab-panel').forEach((p) => {
      p.classList.toggle('active', p.id === `panel-${tabName}`);
    });
    if (state.currentEpisode) {
      try {
        const u = new URL(window.location.href);
        if (tabName === 'summary') {
          u.searchParams.delete('tab');
        } else {
          u.searchParams.set('tab', tabName);
        }
        history.replaceState({ ep: state.currentEpisode.slug, tab: tabName }, '', u.toString());
      } catch (_) {}
    }
    if (tabName === 'subtitles' && state.playingEpisodeId === state.currentEpisode?.slug) {
      state.userPausedFollow = false;
      scrollToActiveSubtitle(false);
    }
    updateReturnPill();
  }

  function updateReturnPill() {
    const shouldShow =
      state.currentEpisode &&
      state.playingEpisodeId === state.currentEpisode.slug &&
      state.activeTab === 'subtitles' &&
      state.userPausedFollow &&
      state.activeLineIndex >= 0;
    els.btnReturnPlaying.classList.toggle('hidden', !shouldShow);
  }

  function scrollToActiveSubtitle(smooth = true) {
    if (state.activeLineIndex < 0) return;
    const row = document.querySelector(`.sub-line[data-idx="${state.activeLineIndex}"]`);
    if (!row) return;
    state.programmaticScrollUntil = Date.now() + 700;
    row.scrollIntoView({ behavior: smooth ? 'smooth' : 'auto', block: 'center' });
  }

  function syncSubtitleHighlight() {
    const playingEp = state.playingEpisode;
    const currEp = state.currentEpisode;
    if (!playingEp) return;
    const lines = getActiveSyncedLines(playingEp);
    const ms = els.audio.currentTime * 1000;
    let found = -1;
    for (let i = 0; i < lines.length; i++) {
      if (ms >= lines[i].start_ms - 80 && ms <= lines[i].end_ms + 220) {
        found = i;
        break;
      }
    }
    if (found === -1 && lines.length > 0 && ms > 0) {
      for (let i = lines.length - 1; i >= 0; i--) {
        if (ms >= lines[i].start_ms) { found = i; break; }
      }
    }

    if (found !== -1) {
      const curr = lines[found];
      els.captionSpeaker.textContent = `${curr.name}：`;
      els.captionText.textContent = curr.text;
    }

    if (!currEp || state.playingEpisodeId !== currEp.slug) return;

    if (found !== state.activeLineIndex) {
      state.activeLineIndex = found;
      const rows = document.querySelectorAll('.sub-line');
      rows.forEach((r) => r.classList.remove('active'));
      if (found >= 0 && rows[found]) {
        rows[found].classList.add('active');
        if (state.autoScroll && !state.userPausedFollow && state.activeTab === 'subtitles' && !els.audio.paused) {
          scrollToActiveSubtitle(true);
        }
      }
    }
  }

  function initManualSubtitleScrollDetection() {
    const pauseFollowOnManualInput = () => {
      if (
        state.currentEpisode &&
        state.playingEpisodeId === state.currentEpisode.slug &&
        state.activeTab === 'subtitles' &&
        !els.audio.paused &&
        Date.now() > state.programmaticScrollUntil
      ) {
        if (!state.userPausedFollow) {
          state.userPausedFollow = true;
          updateReturnPill();
        }
      }
    };

    window.addEventListener('wheel', pauseFollowOnManualInput, { passive: true });
    window.addEventListener('touchmove', pauseFollowOnManualInput, { passive: true });

    els.btnReturnPlaying.addEventListener('click', () => {
      state.userPausedFollow = false;
      updateReturnPill();
      scrollToActiveSubtitle(true);
    });
  }

  function initPlayer() {
    const toggleDrawer = () => setDockExpanded(!state.drawerOpen);
    els.btnToggleDrawer.addEventListener('click', toggleDrawer);
    els.btnExpandChevron.addEventListener('click', toggleDrawer);

    els.btnPlay.addEventListener('click', () => {
      if (!els.audio.src) return;
      state.previewStopAt = null;
      if (els.audio.paused) els.audio.play().catch(() => {});
      else els.audio.pause();
    });

    if (els.btnMiniNext) {
      els.btnMiniNext.addEventListener('click', () => playAdjacentSeriesEpisode(1));
    }
    if (els.btnPrevEp) {
      els.btnPrevEp.addEventListener('click', () => playAdjacentSeriesEpisode(-1));
    }
    if (els.btnNextEp) {
      els.btnNextEp.addEventListener('click', () => playAdjacentSeriesEpisode(1));
    }
    if (els.btnAutoNext) {
      els.btnAutoNext.addEventListener('click', () => {
        state.autoNext = !state.autoNext;
        try { localStorage.setItem(AUTONEXT_KEY, String(state.autoNext)); } catch (_) {}
        syncDockSeriesControls();
        const heroBtn = document.getElementById('btn-hero-autonext');
        if (heroBtn) {
          heroBtn.classList.toggle('active', state.autoNext);
          heroBtn.textContent = `播完自动连播：${state.autoNext ? '开' : '关'}`;
        }
        showToast(state.autoNext ? '已开启：连载播完自动播放下一讲' : '已关闭：播完后停在本讲');
      });
    }

    els.btnBack15.addEventListener('click', () => {
      state.previewStopAt = null;
      els.audio.currentTime = Math.max(0, els.audio.currentTime - 15);
      saveProgress(state.playingEpisodeId, els.audio.currentTime, els.audio.duration, true);
    });

    els.btnFwd15.addEventListener('click', () => {
      state.previewStopAt = null;
      const dur = els.audio.duration || 0;
      els.audio.currentTime = Math.min(dur, els.audio.currentTime + 15);
      saveProgress(state.playingEpisodeId, els.audio.currentTime, dur, true);
    });

    els.btnSpeed.addEventListener('click', () => {
      state.speedIdx = (state.speedIdx + 1) % SPEEDS.length;
      const r = SPEEDS[state.speedIdx];
      els.audio.playbackRate = r;
      els.btnSpeed.textContent = `${r.toFixed(r % 1 === 0 ? 1 : 2)}x`;
    });

    if (els.btnVoiceSwitch) {
      els.btnVoiceSwitch.addEventListener('click', () => {
        const ep = state.playingEpisode;
        const vars = ep?.audio_variants;
        if (!ep || !vars || vars.length < 2) return;
        const curr = getActiveVoiceVariant(ep);
        const currIdx = vars.findIndex((v) => v.id === curr?.id);
        const nextV = vars[(currIdx + 1) % vars.length];
        switchEpisodeVoice(ep, nextV.id);
      });
    }

    els.liveCaption.addEventListener('click', () => {
      setDockExpanded(false);
      if (state.currentEpisode && state.playingEpisodeId === state.currentEpisode.slug) {
        switchTab('subtitles');
      } else if (state.playingEpisodeId) {
        state.activeTab = 'subtitles';
        navigateTo(state.playingEpisodeId);
      }
    });

    els.seekBar.addEventListener('input', () => {
      state.isSeeking = true;
      const dur = els.audio.duration || 0;
      els.timeCurrent.textContent = fmtTime((els.seekBar.value / 1000) * dur);
    });

    els.seekBar.addEventListener('change', () => {
      state.previewStopAt = null;
      const dur = els.audio.duration || 0;
      els.audio.currentTime = (els.seekBar.value / 1000) * dur;
      state.isSeeking = false;
      saveProgress(state.playingEpisodeId, els.audio.currentTime, dur, true);
    });

    if (els.btnTimeEchoAction) {
      els.btnTimeEchoAction.addEventListener('click', () => {
        if (state.timeEchoReturn) {
          returnFromTimeEcho();
        } else if (state.activeTimeEcho && state.playingEpisode) {
          jumpToTimeEcho(state.playingEpisode, state.activeTimeEcho);
        } else if (state.activeFactCheck && state.playingEpisode) {
          openFactCheckCard(state.playingEpisode, state.activeFactCheck);
        }
      });
    }

    if (els.btnTimeEchoClose) {
      els.btnTimeEchoClose.addEventListener('click', () => {
        if (state.activeFactCheck && state.playingEpisode) {
          state.dismissedFactIds.add(`${state.playingEpisode.slug}:${state.activeFactCheck.id}`);
          state.activeFactCheck = null;
        }
        state.timeEchoReturn = null;
        syncTimeEchoPill();
      });
    }

    els.audio.addEventListener('play', () => {
      els.btnPlay.classList.add('playing');
      syncHeroPlayButton();
      syncTimeEchoPill();
    });

    els.audio.addEventListener('pause', () => {
      els.btnPlay.classList.remove('playing');
      if (state.playingEpisodeId && !state.previewStopAt) {
        saveProgress(state.playingEpisodeId, els.audio.currentTime, els.audio.duration, true);
      }
      syncHeroPlayButton();
      syncTimeEchoPill();
    });

    els.audio.addEventListener('ended', () => {
      els.btnPlay.classList.remove('playing');
      const finishedEp = state.playingEpisode;
      if (state.playingEpisodeId) {
        saveProgress(state.playingEpisodeId, 0, els.audio.duration, true);
      }
      syncHeroPlayButton();

      if (state.autoNext && finishedEp?.series?.id) {
        const nextMeta = getAdjacentSeriesEpisode(finishedEp, 1);
        if (nextMeta) {
          playSeriesEpisodeBySlug(nextMeta.slug, {
            seekToSec: 0,
            syncPageIfViewingSlug: finishedEp.slug,
            replaceHistory: true,
            toastPrefix: '本讲播完，自动连播',
          });
        } else {
          showToast('本连载专辑已全部听完 🎉', 3400);
        }
      }
    });

    els.audio.addEventListener('loadedmetadata', () => {
      els.timeTotal.textContent = fmtTime(els.audio.duration);
      els.playerSub.textContent = `${fmtTime(els.audio.currentTime)} / ${fmtTime(els.audio.duration)}`;
    });

    els.audio.addEventListener('timeupdate', () => {
      const dur = els.audio.duration || 0;
      const curr = els.audio.currentTime;

      if (state.previewStopAt && state.previewSlug === state.playingEpisodeId && curr >= state.previewStopAt) {
        state.previewStopAt = null;
        els.audio.pause();
        showToast('30 秒精彩试听结束，点进单集继续听完整版', 3600);
        return;
      }

      if (!state.isSeeking && dur > 0) {
        const pct = Math.min(100, Math.max(0, (curr / dur) * 100));
        els.seekBar.value = Math.round(pct * 10);
        els.miniProgressFill.style.width = `${pct.toFixed(2)}%`;
        els.timeCurrent.textContent = fmtTime(curr);
        els.playerSub.textContent = `${fmtTime(curr)} / ${fmtTime(dur)}`;
      }

      if (!state.previewStopAt && state.playingEpisodeId) {
        saveProgress(state.playingEpisodeId, curr, dur, false);
      }

      syncSubtitleHighlight();
      syncTimeEchoPill();
      if (state.currentEpisode && state.playingEpisodeId === state.currentEpisode.slug) {
        syncHeroPlayButton();
      }
    });

    const flushProgress = () => {
      if (state.playingEpisodeId && els.audio.currentTime > 3 && !state.previewStopAt) {
        saveProgress(state.playingEpisodeId, els.audio.currentTime, els.audio.duration, true);
      }
    };
    window.addEventListener('pagehide', flushProgress);
    document.addEventListener('visibilitychange', () => {
      if (document.visibilityState === 'hidden') flushProgress();
    });
  }

  function renderNotFound() {
    state.currentEpisode = null;
    document.title = '听见逻辑 · InsightCast — 个人知识播客与深度笔记';
    els.root.innerHTML = `
      <div class="loading-state">
        <p>未找到该期内容，请返回首页重试。</p>
        <div style="margin-top:14px">
          <button class="btn-secondary-link" id="btn-notfound-home" type="button">← 返回首页</button>
        </div>
      </div>
    `;
    const btn = document.getElementById('btn-notfound-home');
    if (btn) btn.addEventListener('click', () => navigateTo(null));
  }

  async function renderRoute() {
    const slug = getRouteSlug();
    const routeTab = getRouteTab();
    if (routeTab) state.activeTab = routeTab;
    if (!slug) {
      renderHome();
      return;
    }
    try {
      const ep = await loadEpisodeDetail(slug);
      if (ep?.private && !state.ownerUnlocked) {
        state.episodeCache.delete(slug);
        renderNotFound();
        return;
      }
      renderEpisode(ep);
    } catch (err) {
      renderNotFound();
    }
  }

  async function bootstrap() {
    processOwnerUrlParams();
    initTheme();
    initVoiceLab();
    initOwnerTrigger();
    initPlayer();
    initManualSubtitleScrollDetection();
    els.brandLink.addEventListener('click', (e) => {
      e.preventDefault();
      navigateTo(null);
    });
    window.addEventListener('popstate', renderRoute);
    await loadIndex();
    renderRoute();
    if (state.pendingOwnerToast) {
      showToast(state.pendingOwnerToast, 3200);
      state.pendingOwnerToast = null;
    }
  }

  bootstrap();
})();
