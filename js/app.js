/**
 * Unsolved Archives (دۆسیە بێوەڵامەکان)
 * Core Application Engine & Dynamic Case Renderer
 */

(() => {
  'use strict';

  /* ---------- Helpers ---------- */
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const KU_DIGITS = '٠١٢٣٤٥٦٧٨٩';
  const toKu = (v) => String(v).replace(/\d/g, (d) => KU_DIGITS[d]);
  const norm = (s) => String(s).toLowerCase()
    .replace(/[٠-٩]/g, (d) => KU_DIGITS.indexOf(d))
    .replace(/[\u064B-\u0652\u0640\u200c]/g, '')
    .trim();
  const svg = (paths, cls = 'h-4 w-4') =>
    `<svg class="${cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${paths}</svg>`;

  const ICON = {
    calendar: '<rect x="3" y="4" width="18" height="18" rx="2"/><path d="M16 2v4M8 2v4M3 10h18"/>',
    pin: '<path d="M20 10c0 6-8 12-8 12s-8-6-8-12a8 8 0 0 1 16 0Z"/><circle cx="12" cy="10" r="3"/>',
    clock: '<circle cx="12" cy="12" r="10"/><path d="M12 6v6l4 2"/>',
    arrow: '<path d="M19 12H5M12 19l-7-7 7-7"/>',
    close: '<path d="M18 6 6 18M6 6l12 12"/>',
    compass: '<circle cx="12" cy="12" r="10"/><path d="m16.2 7.8-2.1 6.3-6.3 2.1 2.1-6.3z"/>',
    target: '<circle cx="12" cy="12" r="9"/><path d="M12 3v4M12 17v4M3 12h4M17 12h4"/><circle cx="12" cy="12" r="1.5"/>',
    eye: '<path d="M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7S2 12 2 12Z"/><circle cx="12" cy="12" r="3"/>',
    file: '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><path d="M14 2v6h6M9 13h6M9 17h4"/>',
    bulb: '<path d="M9 18h6M10 22h4M12 2a7 7 0 0 0-4 12.7c.6.5 1 1.3 1 2.3h6c0-1 .4-1.8 1-2.3A7 7 0 0 0 12 2Z"/>',
  };

  const CATS = {
    disappearance: { label: 'ونبوون', rgb: '245 176 65', hex: '#f5b041', icon: ICON.compass },
    crime: { label: 'تاوانی چارەسەرنەکراو', rgb: '240 82 90', hex: '#e11d2e', icon: ICON.target },
    paranormal: { label: 'سەرووسروشتی و نەزانراو', rgb: '125 211 252', hex: '#38bdf8', icon: ICON.eye },
  };

  /* ---------- Data Initialization (Loads from data/cases.js with fallback) ---------- */
  let FEATURED = window.FEATURED || null;
  let CASES = window.CASES || [];
  let ALL = [FEATURED, ...CASES].filter(Boolean);
  const state = { filter: 'all', q: '', mapFilter: 'all', era: 'all' };

  async function loadFreshCasesData() {
    try {
      const res = await fetch('data/cases.json', { cache: 'no-cache' });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const data = await res.json();
      if (data && typeof data === 'object') {
        if (Array.isArray(data)) {
          CASES = data;
        } else {
          if (data.cases && Array.isArray(data.cases)) CASES = data.cases;
          if (data.featured) FEATURED = data.featured;
        }
      }
    } catch (_) {
      // In local file:// or offline mode, preloaded data from data/cases.js is already present
      if (window.CASES && Array.isArray(window.CASES)) CASES = window.CASES;
      if (window.FEATURED) FEATURED = window.FEATURED;
    }
    ALL = [FEATURED, ...CASES].filter(Boolean);
    window.CASES = CASES;
    window.FEATURED = FEATURED;
  }

  /* ---------- Hero Section Dynamic Populator ---------- */
  function renderHero(f) {
    if (!f) return;
    const heroImg = $('#featured-hero-img');
    if (heroImg && f.img) heroImg.src = f.img;

    const heroCode = $('#featured-code');
    if (heroCode) heroCode.textContent = `Case #${f.code || '001'} · FBI “NORJAK”`;

    const heroTitle = $('#featured-title');
    if (heroTitle && f.title) {
      heroTitle.innerHTML = f.title.includes('کوپەر')
        ? f.title.replace('کوپەر', '<span class="text-blood-500 glow-red">کوپەر</span>')
        : f.title;
    }

    const heroSubtitle = $('#featured-subtitle');
    if (heroSubtitle) heroSubtitle.textContent = f.subtitle || f.en || '';

    const heroSynopsis = $('#featured-synopsis');
    if (heroSynopsis) heroSynopsis.textContent = f.synopsis || f.description || '';

    const heroDate = $('#featured-date');
    if (heroDate) {
      heroDate.textContent = toKu(f.date || f.year || '');
      if (f.dateEn) heroDate.setAttribute('datetime', f.dateEn);
    }

    const heroLoc = $('#featured-location');
    if (heroLoc) heroLoc.textContent = f.location || '';

    const heroStatus = $('#featured-status');
    if (heroStatus) heroStatus.textContent = f.status || 'چارەسەرنەکراو';

    const openBtn = $('#read-investigation-btn');
    if (openBtn) openBtn.dataset.openCase = f.id;

    const featAudioBtn = $('#featured-audio-btn');
    const featAudioSrc = f.audio_url || f.narration_audio;
    if (featAudioBtn) {
      if (featAudioSrc) {
        featAudioBtn.classList.remove('hidden');
        featAudioBtn.onclick = () => openCase(f.id);
      } else {
        featAudioBtn.classList.add('hidden');
      }
    }
  }

  /* ---------- Helper to locate cases by ID ---------- */
  function findCaseById(id) {
    if (FEATURED && FEATURED.id === id) return FEATURED;
    const source = (window.CASES && Array.isArray(window.CASES)) ? window.CASES : CASES;
    return source.find((x) => x.id === id);
  }

  /* ---------- Templates ---------- */
  const placeholder = (c) => `
    <div class="ph absolute inset-0" aria-hidden="true">
      <div class="ph-grid absolute inset-0"></div>
      <span class="ph-year absolute inset-0 grid place-items-center font-mono font-black select-none" dir="ltr">${c.yearEn || c.year || ''}</span>
      <div class="absolute inset-0 grid place-items-center">
        <span class="ph-ring grid h-16 w-16 place-items-center rounded-full">${svg(CATS[c.cat]?.icon || ICON.target, 'h-7 w-7')}</span>
      </div>
      <span class="ph-corner start-3 top-12 border-s border-t"></span>
      <span class="ph-corner end-3 top-12 border-e border-t"></span>
    </div>`;

  const media = (c, extra = '', isModal = false) => `
    ${placeholder(c)}
    ${c.img ? `<img src="${c.img}" alt="${c.title}" loading="${isModal ? 'eager' : 'lazy'}" decoding="async" width="400" height="250" onerror="this.remove()"
        class="absolute inset-0 h-full w-full object-cover ${c.flip ? '-scale-x-100' : ''} ${extra}">` : ''}`;

  const cardHTML = (c, i) => {
    const cat = CATS[c.cat] || { rgb: '240 82 90', label: 'دۆسیە', icon: ICON.target };
    const animDelay = (i % 12) * 35;
    const audioSrc = c.audio_url || c.narration_audio;
    const hasAudio = !!(audioSrc && typeof audioSrc === 'string' && audioSrc.trim() && audioSrc !== 'null' && audioSrc !== 'None');
    return `
    <article class="case-card min-w-0 group relative flex flex-col h-full rounded-2xl border border-white/[0.08] bg-ink-900/90 transition duration-300 hover:-translate-y-1 w-full"
             style="--accent:${cat.rgb}; --d:${animDelay}ms" data-case="${c.id}">
      <div class="relative aspect-[16/10] overflow-hidden bg-ink-950 rounded-t-2xl">
        ${media(c, 'opacity-85 transition duration-500 group-hover:scale-105 group-hover:opacity-100', false)}
        <div class="absolute inset-0 bg-gradient-to-t from-ink-900 via-ink-900/20 to-ink-900/30 pointer-events-none"></div>
        <span class="chip-cat absolute start-3 top-3 z-[1] inline-flex items-center gap-1.5 rounded-full px-2.5 py-1 text-xs font-semibold bg-ink-950/90 border border-white/10">
          ${svg(cat.icon, 'h-3.5 w-3.5')} ${cat.label}
        </span>
        <span class="absolute end-3 top-3.5 z-[1] font-mono text-[10px] tracking-[0.25em] text-zinc-400" dir="ltr">CASE-${c.code}</span>
        <span class="absolute bottom-3 start-3 z-[1] inline-flex items-center gap-1.5 rounded-lg border border-white/10 bg-ink-950/90 px-2.5 py-1 text-xs font-semibold text-zinc-200">
          ${svg(ICON.clock, 'h-3.5 w-3.5 accent-text')} ${c.year}
        </span>
      </div>

      <div class="relative z-[4] flex flex-1 flex-col p-4 sm:p-5 min-w-0">
        <h3 class="text-base sm:text-lg font-bold text-zinc-50 truncate">${c.title}</h3>
        <p class="mt-0.5 text-xs text-zinc-500 truncate"><bdi>${c.en}</bdi></p>
        <p class="mt-2.5 sm:mt-3 line-clamp-3 text-xs sm:text-sm leading-relaxed text-zinc-400 break-words">${c.synopsis}</p>
        <p class="mb-3 sm:mb-3.5 mt-3 sm:mt-4 flex items-center gap-1.5 text-xs sm:text-sm text-zinc-500 truncate">${svg(ICON.pin, 'h-4 w-4 shrink-0')} ${c.location || 'نەزانراو'}</p>

        ${hasAudio ? `
        <!-- Sleek Card Audio Player (گوێگرتن لە دۆسیەکە 🎧) -->
        <div class="case-card-audio my-2 rounded-xl border border-amber-500/25 bg-gradient-to-r from-amber-950/30 via-ink-950/80 to-amber-950/25 p-2 sm:p-2.5 shadow-sm transition hover:border-amber-500/50" onclick="event.stopPropagation()">
          <div class="flex items-center justify-between gap-2">
            <button type="button" data-play-card-audio="${c.id}" data-audio-src="${audioSrc}"
              class="card-audio-btn group/audio inline-flex items-center gap-2 rounded-lg bg-amber-500/15 hover:bg-amber-500/25 px-2.5 py-1.5 text-xs font-bold text-amber-300 border border-amber-500/30 transition hover:scale-[1.02] active:scale-[0.98] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-amber-400">
              <span data-play-icon class="grid h-6 w-6 place-items-center rounded-full bg-amber-500 text-ink-950 shadow-[0_0_10px_rgba(245,158,11,0.4)] group-hover/audio:scale-110 transition-transform">
                <svg class="h-3 w-3 translate-x-[-0.5px]" viewBox="0 0 24 24" fill="currentColor"><polygon points="6 3 20 12 6 21 6 3"/></svg>
              </span>
              <span data-play-text class="font-bold">گوێگرتن لە دۆسیەکە 🎧</span>
            </button>
            <div class="flex items-center gap-1.5">
              <span data-audio-wave class="card-audio-wave hidden items-end gap-[2px] h-4 px-1" aria-hidden="true">
                <span class="w-[3px] bg-amber-400 rounded-full" style="animation-delay:0s"></span>
                <span class="w-[3px] bg-amber-400 rounded-full" style="animation-delay:0.2s"></span>
                <span class="w-[3px] bg-amber-400 rounded-full" style="animation-delay:0.4s"></span>
              </span>
              <span class="font-mono text-[9px] text-amber-400/90 tracking-wider bg-amber-950/70 px-2 py-0.5 rounded border border-amber-500/25 uppercase" dir="ltr">دەنگ</span>
            </div>
          </div>
          <audio preload="none" data-card-audio="${c.id}" class="w-full h-8 mt-2 accent-amber-400 outline-none hidden rounded-lg">
            <source src="${audioSrc}" type="audio/mpeg">
            <source src="${audioSrc}" type="audio/wav">
          </audio>
        </div>` : ''}

        <div class="mt-auto flex items-center justify-between gap-3 border-t border-white/5 pt-3 sm:pt-4">
          <span class="inline-flex items-center gap-1.5 sm:gap-2 text-xs text-zinc-500 shrink-0">
            <span class="h-1.5 w-1.5 rounded-full bg-blood-500 shadow-[0_0_8px_#e11d2e]"></span>${c.status}
          </span>
          <button type="button" id="explore-${c.id}" data-open-case="${c.id}"
            class="group/btn inline-flex items-center gap-1.5 sm:gap-2 rounded-lg px-2.5 py-1.5 sm:px-3 sm:py-2 text-xs sm:text-sm font-bold accent-text transition hover:bg-white/5 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-white/20 shrink-0">
            پشکنینی دۆسیە
            ${svg(ICON.arrow, 'h-3.5 w-3.5 sm:h-4 sm:w-4 transition-transform group-hover/btn:-translate-x-1')}
          </button>
        </div>
      </div>
    </article>`;
  };

  /* ---------- Detective Evidence Board Helpers ---------- */
  function extractEvidencePoints(c) {
    if (!c) return [];
    if (Array.isArray(c.facts) && c.facts.length > 0) {
      return c.facts.slice(0, 4);
    }
    const text = c.content || c.details || c.description || c.synopsis || '';
    if (text) {
      const clean = text.replace(/<[^>]*>/g, ' ').replace(/\s+/g, ' ').trim();
      const sentences = clean.split(/(?<=[.!?؟۔\n])\s+/).filter((s) => s.trim().length > 15);
      if (sentences.length > 0) {
        return sentences.slice(0, 3);
      }
    }
    return [
      'بەڵگەی سەرەکی و تۆمارەکانی شوێنی تاوان لەلایەن لێکۆڵەرانەوە پارێزراون.',
      'چەندین نیشانە و ئاسەواری نادیار بەبێ وەڵامی یەکلاکەرەوە ماونەتەوە.',
      'لێکۆڵینەوەکان لەسەر ئاستی بەڵگە مادییەکان بە کراوەیی بەردەوامن.'
    ];
  }

  function renderEvidenceBoardHTML(c) {
    if (!c) return '';
    const points = extractEvidencePoints(c);
    const isVictim = c.suspect_image_type === 'victim' || (c.suspect_image_label && c.suspect_image_label.includes('قوربانی'));
    const photo = c.suspect_image_url || c.evidenceImage || c.img || c.image || 'images/logo.png';
    const photoLabel = isVictim ? (c.suspect_image_label || 'وێنەی قوربانی') : (c.suspect_image_label || 'تۆمەتبار / کەسی گومانلێکراو');
    const stampText = isVictim ? 'VICTIM / قوربانی' : 'SUSPECT / تۆمەتبار';
    const statusText = c.status || 'دۆسیەی هەڵپەسێردراو - COLD CASE';
    const locText = c.location || 'نەزانراو';
    const dateText = c.date || c.year || 'نەزانراو';
    const coords = (c.lat && c.lng) ? `${Number(c.lat).toFixed(2)}°N, ${Number(c.lng).toFixed(2)}°E` : '';

    return `
    <!-- Detective Evidence Board (تەختەی سەرەداوەکانی لێکۆڵەر 📌🕵️) -->
    <section class="corkboard-container my-7 sm:my-9 rounded-2xl p-4 sm:p-6 relative overflow-hidden backdrop-blur-sm" data-evidence-board aria-label="تەختەی سەرەداوەکانی لێکۆڵەر">
      <!-- Board Metal Corner Accents -->
      <div class="absolute top-2.5 start-2.5 w-3.5 h-3.5 border-t-2 border-s-2 border-amber-600/60 pointer-events-none"></div>
      <div class="absolute top-2.5 end-2.5 w-3.5 h-3.5 border-t-2 border-e-2 border-amber-600/60 pointer-events-none"></div>
      <div class="absolute bottom-2.5 start-2.5 w-3.5 h-3.5 border-b-2 border-s-2 border-amber-600/60 pointer-events-none"></div>
      <div class="absolute bottom-2.5 end-2.5 w-3.5 h-3.5 border-b-2 border-e-2 border-amber-600/60 pointer-events-none"></div>

      <!-- Board Title Header -->
      <div class="flex flex-wrap items-center justify-between gap-2.5 border-b border-amber-900/50 pb-3 mb-5">
        <div class="flex items-center gap-2.5">
          <span class="grid h-8 w-8 sm:h-9 sm:w-9 place-items-center rounded-xl bg-amber-500/15 text-amber-400 border border-amber-500/30 shadow-inner text-base sm:text-lg">
            📌
          </span>
          <div>
            <h3 class="text-xs sm:text-base font-extrabold text-zinc-100 flex items-center gap-1.5 sm:gap-2">
              <span>تەختەی سەرەداوەکانی لێکۆڵەر</span>
              <span class="text-base sm:text-lg">🕵️</span>
            </h3>
            <p class="text-[11px] sm:text-xs text-zinc-400">تەختەی بەڵگەنامە و گرێدانی سەرەداوەکانی پۆلیس (Detective Corkboard)</p>
          </div>
        </div>
        <span class="font-mono text-[9px] sm:text-[10px] tracking-wider text-amber-400 uppercase bg-black/60 px-2.5 py-1 rounded border border-amber-700/40" dir="ltr">
          EVIDENCE BOARD • #${c.code || 'CASE'}
        </span>
      </div>

      <!-- Cards Grid (1-2 columns on mobile, 4 columns on desktop) -->
      <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 sm:gap-5 pt-2">
        <!-- Card 1: Material Evidence (بەڵگە مادییە سەرەکییەکان 🔍) -->
        <div class="evidence-card relative cursor-pointer rounded-xl border border-amber-900/50 bg-[#120e0c]/90 p-3.5 sm:p-4 shadow-xl backdrop-blur-sm flex flex-col justify-between"
             data-evidence-card tabindex="0" role="button" aria-label="بەڵگە مادییە سەرەکییەکان">
          <div class="evidence-pin absolute -top-3 left-1/2 -translate-x-1/2 z-20 flex flex-col items-center">
            <span class="w-3.5 h-3.5 rounded-full bg-gradient-to-br from-red-500 via-blood-600 to-red-900 shadow-[0_2px_6px_rgba(0,0,0,0.8),0_0_8px_rgba(239,68,68,0.9)] border border-red-300"></span>
          </div>
          <div>
            <div class="flex items-center justify-between border-b border-amber-900/40 pb-2 mb-2.5">
              <h4 class="text-xs sm:text-sm font-extrabold text-amber-300 flex items-center gap-1.5">
                <span>بەڵگە مادییە سەرەکییەکان</span>
                <span>🔍</span>
              </h4>
              <span class="font-mono text-[9px] text-amber-500/80 uppercase">EXHIBIT • #1</span>
            </div>
            <ul class="space-y-2 text-[11px] sm:text-xs text-zinc-300 leading-relaxed">
              ${points.map((pt) => `
              <li class="flex items-start gap-1.5">
                <span class="text-amber-400 shrink-0 select-none">•</span>
                <span>${pt}</span>
              </li>`).join('')}
            </ul>
          </div>
          <div class="mt-3 pt-2 border-t border-white/5 flex items-center justify-between text-[10px] text-zinc-500 font-mono">
            <span>FORENSIC DATA</span>
            <span class="text-amber-400/80">کلیک بکە بۆ زووم 🔎</span>
          </div>
        </div>

        <!-- Card 2: Person Dossier (پەڕگەی کەسایەتی 👤) -->
        <div class="evidence-card relative cursor-pointer rounded-xl border border-red-900/50 bg-[#120e0c]/90 p-3.5 sm:p-4 shadow-xl backdrop-blur-sm flex flex-col justify-between"
             data-evidence-card tabindex="0" role="button" aria-label="پەڕگەی کەسایەتی">
          <div class="evidence-pin absolute -top-3 left-1/2 -translate-x-1/2 z-20 flex flex-col items-center">
            <span class="w-3.5 h-3.5 rounded-full bg-gradient-to-br from-red-500 via-blood-600 to-red-900 shadow-[0_2px_6px_rgba(0,0,0,0.8),0_0_8px_rgba(239,68,68,0.9)] border border-red-300"></span>
          </div>
          <div>
            <div class="flex items-center justify-between border-b border-red-900/40 pb-2 mb-2.5">
              <h4 class="text-xs sm:text-sm font-extrabold text-red-300 flex items-center gap-1.5">
                <span>پەڕگەی کەسایەتی</span>
                <span>👤</span>
              </h4>
              <span class="font-mono text-[9px] text-red-400/80 uppercase">DOSSIER • #2</span>
            </div>
            <div class="relative overflow-hidden rounded-lg bg-black/80 border border-white/10 aspect-[4/3] flex items-center justify-center mb-2 shadow-inner">
              <img src="${photo}" alt="${photoLabel} - ${c.title || ''}" loading="lazy" onerror="this.onerror=null; this.src='images/logo.png'" class="w-full h-full object-cover object-top filter grayscale contrast-125" />
              <span class="absolute bottom-1.5 start-1.5 px-2 py-0.5 text-[9px] font-mono font-black ${isVictim ? 'bg-amber-950/90 text-amber-300 border border-amber-600' : 'bg-red-950/90 text-red-300 border border-red-600'} rounded shadow">
                ${stampText}
              </span>
            </div>
            <p class="text-xs font-bold text-zinc-100 text-center line-clamp-1">${photoLabel}</p>
            <p class="text-[10px] text-zinc-400 text-center font-mono mt-0.5" dir="ltr">ID: #${c.code || '00'}-PERSON</p>
          </div>
          <div class="mt-3 pt-2 border-t border-white/5 flex items-center justify-between text-[10px] text-zinc-500 font-mono">
            <span>IDENTIFIED</span>
            <span class="text-red-400/80">کلیک بکە بۆ زووم 🔎</span>
          </div>
        </div>

        <!-- Card 3: Location Card (شوێن و دەڤەری ڕووداوەکە 📍) -->
        <div class="evidence-card relative cursor-pointer rounded-xl border border-amber-900/50 bg-[#120e0c]/90 p-3.5 sm:p-4 shadow-xl backdrop-blur-sm flex flex-col justify-between"
             data-evidence-card tabindex="0" role="button" aria-label="شوێن و دەڤەری ڕووداوەکە">
          <div class="evidence-pin absolute -top-3 left-1/2 -translate-x-1/2 z-20 flex flex-col items-center">
            <span class="w-3.5 h-3.5 rounded-full bg-gradient-to-br from-red-500 via-blood-600 to-red-900 shadow-[0_2px_6px_rgba(0,0,0,0.8),0_0_8px_rgba(239,68,68,0.9)] border border-red-300"></span>
          </div>
          <div>
            <div class="flex items-center justify-between border-b border-amber-900/40 pb-2 mb-2.5">
              <h4 class="text-xs sm:text-sm font-extrabold text-amber-300 flex items-center gap-1.5">
                <span>شوێن و دەڤەری ڕووداو</span>
                <span>📍</span>
              </h4>
              <span class="font-mono text-[9px] text-amber-500/80 uppercase">LOCATION • #3</span>
            </div>
            <div class="my-2 p-2.5 rounded-lg bg-black/60 border border-white/5 text-center">
              <p class="text-xs sm:text-sm font-bold text-zinc-100 flex items-center justify-center gap-1.5">
                <span>📍</span>
                <span>${locText}</span>
              </p>
              ${coords ? `<p class="font-mono text-[10px] text-zinc-400 mt-1" dir="ltr">${coords}</p>` : ''}
              <p class="text-[11px] text-zinc-400 mt-1">ڕێکەوت: <span class="text-zinc-200">${dateText}</span></p>
            </div>
          </div>
          <div class="mt-2">
            <a href="map.html?case=${encodeURIComponent(c.id || '')}" onclick="event.stopPropagation();"
               class="inline-flex items-center justify-center gap-1.5 w-full rounded-lg bg-blood-600/20 hover:bg-blood-600 border border-blood-500/40 hover:border-blood-400 text-blood-200 hover:text-white font-bold text-xs py-2 px-3 transition shadow-sm">
              <svg class="h-3.5 w-3.5" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/><path d="m4.93 4.93 4.24 4.24"/><path d="m14.83 9.17 4.24-4.24"/><path d="m14.83 14.83 4.24 4.24"/><path d="m9.17 14.83-4.24 4.24"/></svg>
              <span>پیشاندان لەسەر نەخشە 🗺️</span>
            </a>
          </div>
        </div>

        <!-- Card 4: Official Case Status (ڕەوشی فەرمیی دۆسیەکە ⚖️) -->
        <div class="evidence-card relative cursor-pointer rounded-xl border border-red-900/50 bg-[#120e0c]/90 p-3.5 sm:p-4 shadow-xl backdrop-blur-sm flex flex-col justify-between"
             data-evidence-card tabindex="0" role="button" aria-label="ڕەوشی فەرمیی دۆسیەکە">
          <div class="evidence-pin absolute -top-3 left-1/2 -translate-x-1/2 z-20 flex flex-col items-center">
            <span class="w-3.5 h-3.5 rounded-full bg-gradient-to-br from-red-500 via-blood-600 to-red-900 shadow-[0_2px_6px_rgba(0,0,0,0.8),0_0_8px_rgba(239,68,68,0.9)] border border-red-300"></span>
          </div>
          <div>
            <div class="flex items-center justify-between border-b border-red-900/40 pb-2 mb-2.5">
              <h4 class="text-xs sm:text-sm font-extrabold text-red-300 flex items-center gap-1.5">
                <span>ڕەوشی فەرمیی دۆسیە</span>
                <span>⚖️</span>
              </h4>
              <span class="font-mono text-[9px] text-red-400/80 uppercase">STATUS • #4</span>
            </div>
            <div class="my-3 py-3 px-2 text-center cork-stamp rounded-lg">
              <span class="block text-xs sm:text-sm font-black tracking-wider uppercase">${statusText}</span>
              <span class="block font-mono text-[9px] tracking-widest text-red-400/80 mt-1" dir="ltr">OFFICIAL POLICE ARCHIVE</span>
            </div>
            <ul class="space-y-1 text-[11px] text-zinc-400 font-mono text-center" dir="ltr">
              <li>CASE FILE #${c.code || '00'}</li>
              <li>ERA: ${c.year || 'UNKNOWN'}</li>
            </ul>
          </div>
          <div class="mt-3 pt-2 border-t border-white/5 flex items-center justify-between text-[10px] text-zinc-500 font-mono">
            <span>UNSOLVED</span>
            <span class="text-red-400/80">کلیک بکە بۆ زووم 🔎</span>
          </div>
        </div>
      </div>
    </section>`;
  }

  const modalHTML = (c) => {
    const cat = CATS[c.cat] || { rgb: '240 82 90', label: 'دۆسیە', icon: ICON.target };
    const hasSuspect = !!(c.suspect_image_url && typeof c.suspect_image_url === 'string' && c.suspect_image_url.trim() && c.suspect_image_url !== 'null' && c.suspect_image_url !== 'None');
    const isVictim = c.suspect_image_type === 'victim' || (c.suspect_image_label && c.suspect_image_label.includes('قوربانی'));
    const photoLabel = isVictim ? (c.suspect_image_label || 'وێنەی قوربانی') : (c.suspect_image_label || 'تۆمەتبار');
    const stampText = isVictim ? 'VICTIM / قوربانی' : 'SUSPECT / تۆمەتبار';
    const fileTypeCode = isVictim ? 'V' : 'S';
    const fileTypeName = isVictim ? 'VICTIM ARCHIVE' : 'MUGSHOT';
    const hasScene = !!(c.scene_image_url && typeof c.scene_image_url === 'string' && c.scene_image_url.trim() && c.scene_image_url !== 'null' && c.scene_image_url !== 'None');
    const hasAudio = !!(c.police_audio && typeof c.police_audio === 'string' && c.police_audio.trim() && c.police_audio !== 'null');
    const audioUrl = c.audio_url || c.narration_audio;
    const hasAudioUrl = !!(audioUrl && typeof audioUrl === 'string' && audioUrl.trim() && audioUrl !== 'null' && audioUrl !== 'None');
    const boardFacts = (Array.isArray(c.facts) && c.facts.length > 0)
      ? c.facts.slice(0, 3)
      : [
          'بەڵگە سەرەکی و تۆمارەکانی شوێنی ڕووداو لەلایەن لێکۆڵەرانەوە کۆکراونەتەوە.',
          'چەندین نیشانە و ئاسەواری نادیار بەبێ وەڵامی یەکلاکەرەوە ماونەتەوە.',
          'لێکۆڵینەوەکان لەسەر ئاستی بەڵگە مادییەکان بە کراوەیی ماونەتەوە.'
        ];
    const personPhoto = c.suspect_image_url || c.evidenceImage || c.img || 'images/logo.png';
    const personLabel = isVictim ? (c.suspect_image_label || 'قوربانیی سەرەکی') : (c.suspect_image_label || 'تۆمەتبار / کەسی گومانلێکراو');
    return `
    <div style="--accent:${cat.rgb}">
      <div class="relative h-48 overflow-hidden bg-ink-950 sm:h-72">
        ${media(c, '', true)}
        <div class="absolute inset-0 bg-gradient-to-t from-ink-900 via-ink-900/40 to-transparent"></div>
        <button type="button" data-close-modal id="modal-close-btn" aria-label="داخستن"
          class="absolute end-3 top-3 sm:end-4 sm:top-4 z-[2] grid h-9 w-9 sm:h-10 sm:w-10 place-items-center rounded-full border border-white/10 bg-ink-950/70 text-zinc-300 backdrop-blur transition hover:border-blood-500/50 hover:text-white">
          ${svg(ICON.close, 'h-4 w-4 sm:h-5 sm:w-5')}
        </button>
        <div class="stamp absolute start-4 top-4 sm:start-6 sm:top-6 z-[2] rounded-md px-2.5 py-0.5 sm:px-3 sm:py-1 text-sm sm:text-lg font-extrabold">${c.status}</div>
      </div>

      <div class="relative -mt-10 sm:-mt-14 px-4 pb-6 sm:px-10 sm:pb-8">
        <div class="flex flex-wrap items-center gap-2 sm:gap-3">
          <span class="chip-cat inline-flex items-center gap-1.5 rounded-full px-2.5 py-1 sm:px-3 sm:py-1 text-xs font-semibold">${svg(cat.icon, 'h-3.5 w-3.5')} ${cat.label}</span>
          <span class="font-mono text-[10px] tracking-[0.25em] sm:tracking-[0.3em] text-zinc-500" dir="ltr">CASE FILE #${c.code}</span>
        </div>
        <h2 id="modal-title" class="mt-2.5 sm:mt-3 text-2xl font-extrabold text-zinc-50 sm:text-4xl">${c.title}</h2>
        <p class="mt-1 text-xs sm:text-sm text-zinc-500"><bdi>${c.en}</bdi></p>

        <ul class="mt-4 sm:mt-5 flex flex-wrap gap-2">
          <li class="badge">${svg(ICON.calendar, 'h-3.5 w-3.5 sm:h-4 sm:w-4 accent-text')}<span class="text-zinc-500">ڕێکەوت:</span> ${c.date}</li>
          <li class="badge">${svg(ICON.pin, 'h-3.5 w-3.5 sm:h-4 sm:w-4 accent-text')}<span class="text-zinc-500">شوێن:</span> ${c.location || 'نەزانراو'}</li>
          <li class="badge border-blood-500/40 bg-blood-600/10 text-blood-300"><span class="h-2 w-2 rounded-full bg-blood-500"></span><span class="text-blood-300/70">دۆخ:</span> ${c.status}</li>
        </ul>

        ${hasAudioUrl ? `
        <!-- Audiobook / Narration Player (گوێ لە دۆسیەکە بگرە 🎧) -->
        <div class="narration-player-card my-5 sm:my-6 rounded-2xl border border-amber-500/30 bg-gradient-to-r from-amber-950/25 via-ink-950/90 to-amber-950/25 p-4 sm:p-5 shadow-xl relative overflow-hidden backdrop-blur-sm">
          <div class="flex flex-wrap items-center justify-between gap-2.5 mb-3">
            <div class="flex items-center gap-2.5">
              <span class="grid h-9 w-9 sm:h-10 sm:w-10 place-items-center rounded-xl bg-amber-500/15 text-amber-400 border border-amber-500/30 shadow-inner">
                <svg class="h-5 w-5 sm:h-5 sm:w-5" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                  <path d="M3 18v-6a9 9 0 0 1 18 0v6"></path>
                  <path d="M21 19a2 2 0 0 1-2 2h-1a2 2 0 0 1-2-2v-3a2 2 0 0 1 2-2h3zM3 19a2 2 0 0 0 2 2h1a2 2 0 0 0 2-2v-3a2 2 0 0 0-2-2H3z"></path>
                </svg>
              </span>
              <div>
                <h4 class="text-xs sm:text-base font-extrabold text-zinc-100 flex items-center gap-1.5">
                  <span>Listen to this Case (خوێندنەوەی دەنگی)</span>
                  <span class="text-base sm:text-lg">🎧</span>
                </h4>
                <p class="text-[11px] sm:text-xs text-zinc-400">دەنگی دەستکردی کوردیی سۆرانی (Sorani Neural Voice)</p>
              </div>
            </div>
            <span class="font-mono text-[9px] sm:text-[10px] tracking-wider text-amber-400 uppercase bg-amber-950/60 px-2.5 py-1 rounded-md border border-amber-500/40" dir="ltr">
              AUDIOBOOK • KURDISH AI
            </span>
          </div>
          <div class="rounded-xl bg-black/75 p-2 sm:p-2.5 border border-white/10 shadow-inner">
            <audio controls preload="none" data-narration-audio class="w-full h-9 sm:h-10 accent-amber-400 outline-none">
              <source src="${audioUrl}" type="audio/mpeg">
              <source src="${audioUrl}" type="audio/wav">
              پەپکەژەنەکەت پشتگیری لە لێدانی دەنگ ناکات.
            </audio>
          </div>

          <!-- Ambient Atmosphere Soundscape (کەشوهەوای تەمومژاوی 🌧️) -->
          <div class="ambient-soundscape-box mt-3 pt-3 border-t border-white/10 flex flex-wrap items-center justify-between gap-2.5 text-xs">
            <div class="flex items-center gap-2">
              <button type="button" data-ambient-toggle
                class="ambient-btn inline-flex items-center gap-1.5 rounded-lg px-2.5 sm:px-3 py-1.5 font-semibold text-zinc-300 hover:text-cyan-200 bg-white/5 hover:bg-cyan-950/40 border border-white/10 hover:border-cyan-500/40 transition-all cursor-pointer shadow-sm">
                <span data-ambient-icon class="text-sm">🌧️</span>
                <span class="font-bold">کەشوهەوای تەمومژاوی</span>
                <span data-ambient-status class="text-[10px] font-mono px-1.5 py-0.5 rounded bg-zinc-800 text-zinc-400 border border-white/10">ناچالاک</span>
              </button>
              <span class="hidden sm:inline-block text-[11px] text-zinc-400">دەنگی هێمنی باران و کزەبای شەو بە Loop</span>
            </div>

            <!-- Volume Slider & Percentage -->
            <div class="flex items-center gap-2 ms-auto">
              <span class="text-zinc-400 text-xs select-none" title="قەبارەی دەنگی کەشوهەوا">🌧️🔊</span>
              <input type="range" data-ambient-slider min="0" max="100" value="22"
                class="ambient-slider w-20 sm:w-28 h-1.5 bg-zinc-700 rounded-lg appearance-none cursor-pointer accent-cyan-400 hover:accent-cyan-300 transition-all"
                title="قەبارەی دەنگی کەشوهەوا" aria-label="قەبارەی دەنگی کەشوهەوا">
              <span data-ambient-volume-label class="font-mono text-[11px] text-cyan-300 font-bold min-w-[2.4rem] text-end">22%</span>
            </div>
          </div>
        </div>` : ''}

        <div class="mt-6 sm:mt-7 text-sm sm:text-[17px] leading-relaxed sm:leading-loose text-zinc-300">${c.details || c.content || c.description || c.synopsis || ''}</div>

        ${renderEvidenceBoardHTML(c)}

        ${(c.evidenceImage || hasAudio || hasSuspect || hasScene) ? `
        <!-- Evidence / Police Sketch, Real Photo Dossier & Audio Section -->
        <section class="mt-6 sm:mt-8 rounded-2xl border border-blood-700/40 bg-gradient-to-b from-blood-950/20 via-ink-950/70 to-ink-950/90 p-4 sm:p-6 shadow-2xl relative overflow-hidden backdrop-blur-sm">
          <div class="absolute -end-8 -top-8 h-28 w-28 rounded-full bg-blood-600/10 blur-xl pointer-events-none"></div>

          <div class="flex flex-wrap items-center justify-between gap-2.5 border-b border-white/10 pb-3 mb-4 sm:mb-5">
            <div class="flex items-center gap-2">
              <span class="flex h-2.5 w-2.5 rounded-full bg-blood-500 shadow-[0_0_8px_#e11d2e]"></span>
              <h3 class="text-xs sm:text-base font-extrabold text-zinc-100 flex items-center gap-1.5 sm:gap-2">
                ${svg(ICON.target, 'h-4 w-4 text-blood-400')}
                بەڵگەی پۆلیس و لێکۆڵینەوە (Evidence File)
              </h3>
            </div>
            <span class="font-mono text-[9px] sm:text-[10px] tracking-[0.2em] sm:tracking-[0.25em] text-blood-400 uppercase px-2 py-0.5 rounded border border-blood-500/30 bg-blood-950/60" dir="ltr">
              EVIDENCE FILE • #${c.code}
            </span>
          </div>

          ${(hasSuspect || hasScene) ? `
          <!-- Real Suspect & Crime Scene Evidence Gallery -->
          <div class="${(hasSuspect && hasScene) ? 'grid grid-cols-1 md:grid-cols-2 gap-5 sm:gap-6' : 'flex justify-center'} ${(c.evidenceImage || hasAudio) ? 'mb-6 pb-6 border-b border-white/10' : ''}">
            ${hasSuspect ? `
            <!-- Person of Interest Polaroid Frame: Victim vs Suspect -->
            <div class="evidence-photo-card suspect-polaroid relative group flex flex-col items-center w-full max-w-[270px]">
              <div class="relative w-full bg-neutral-900 border-2 border-neutral-700/80 rounded-sm p-3 pb-4 shadow-2xl transition duration-300 group-hover:scale-[1.02] ${isVictim ? 'group-hover:border-amber-500/80 group-hover:shadow-[0_10px_30px_rgba(245,158,11,0.25)]' : 'group-hover:border-blood-500/80 group-hover:shadow-[0_10px_30px_rgba(225,29,46,0.25)]'} -rotate-1 sm:-rotate-2 hover:rotate-0">
                <div class="absolute -top-3 left-1/2 -translate-x-1/2 w-20 h-5 bg-amber-100/30 border border-amber-300/30 backdrop-blur-sm -rotate-2 pointer-events-none shadow-sm z-20"></div>
                <div class="relative overflow-hidden bg-black aspect-[4/5] rounded-sm border border-neutral-800 flex items-center justify-center">
                  <img src="${c.suspect_image_url}" alt="${photoLabel} - ${c.title}"
                       loading="lazy" decoding="async" referrerpolicy="no-referrer"
                       onerror="this.onerror=null; this.src='assets/placeholder-evidence.jpg'"
                       class="w-full h-full object-cover object-top filter grayscale contrast-125 brightness-95 group-hover:grayscale-0 transition duration-500" />
                  <div class="absolute bottom-2.5 start-2.5 z-10 px-2 py-0.5 border-2 ${isVictim ? 'border-amber-600 bg-amber-950/90 text-amber-400' : 'border-blood-600 bg-blood-950/90 text-blood-400'} text-[10px] sm:text-xs font-mono font-black tracking-widest uppercase rotate-[-6deg] shadow-lg">
                    ${stampText}
                  </div>
                </div>
                <div class="mt-2.5 text-center" dir="rtl">
                  <p class="font-mono text-xs sm:text-sm font-bold text-neutral-200 tracking-wide">${photoLabel}</p>
                  <span class="inline-block mt-0.5 font-mono text-[9px] tracking-widest text-neutral-400 uppercase" dir="ltr">${fileTypeName} • FILE #${c.code}-${fileTypeCode}</span>
                </div>
              </div>
            </div>` : ''}

            ${hasScene ? `
            <!-- Crime Scene Classified Stamped Frame -->
            <div class="evidence-photo-card scene-classified relative group flex flex-col items-center w-full max-w-[270px]">
              <div class="relative w-full bg-stone-950 border-2 border-amber-700/60 rounded-sm p-3 pb-4 shadow-2xl transition duration-300 group-hover:scale-[1.02] group-hover:border-amber-500/80 group-hover:shadow-[0_10px_30px_rgba(245,158,11,0.2)] rotate-1 sm:rotate-2 hover:rotate-0">
                <div class="absolute -top-2.5 end-2 z-20 px-2.5 py-0.5 bg-blood-900 border border-blood-500 text-blood-200 text-[9px] sm:text-[10px] font-mono font-extrabold tracking-widest uppercase rotate-3 shadow-md">
                  CLASSIFIED • شوێنی تاوان
                </div>
                <div class="relative overflow-hidden bg-black aspect-[4/5] rounded-sm border border-stone-800 flex items-center justify-center">
                  <img src="${c.scene_image_url}" alt="شوێنی ڕووداوەکە - ${c.location}"
                       loading="lazy" decoding="async" referrerpolicy="no-referrer"
                       onerror="this.onerror=null; this.src='assets/placeholder-evidence.jpg'"
                       class="w-full h-full object-cover filter contrast-110 brightness-90 group-hover:brightness-100 transition duration-500" />
                  <div class="absolute bottom-0 inset-x-0 bg-yellow-400/95 text-black py-0.5 text-center font-mono text-[8px] sm:text-[9px] font-black tracking-widest uppercase shadow-md" dir="ltr">
                    ⚠ CRIME SCENE EVIDENCE • DO NOT ENTER ⚠
                  </div>
                </div>
                <div class="mt-2.5 text-center" dir="rtl">
                  <p class="font-mono text-xs sm:text-sm font-bold text-amber-200 tracking-wide">شوێنی ڕووداوەکە / پشکنینی ناوچە</p>
                  <span class="inline-block mt-0.5 font-mono text-[9px] tracking-widest text-zinc-400 uppercase" dir="ltr">SITE DOSSIER • #${c.code}-LOC</span>
                </div>
              </div>
            </div>` : ''}
          </div>` : ''}

          ${(c.evidenceImage ? `
          <div class="flex flex-col sm:flex-row items-center justify-center gap-4 sm:gap-6 ${(c.police_audio && typeof c.police_audio === 'string' && c.police_audio.trim()) ? 'mb-6 pb-6 border-b border-white/10' : ''}">
            <div class="relative group shrink-0 w-full sm:w-auto">
              <div class="relative w-44 sm:w-52 mx-auto rounded-lg border-2 border-red-900 bg-ink-950 p-2 shadow-xl transition duration-300 group-hover:border-blood-500/70">
                <img src="${c.evidenceImage}" alt="وێنەی گومانلێکراو / بەڵگەی پۆلیس - ${c.title}" loading="lazy" decoding="async" width="208" height="260"
                     class="w-full h-auto max-h-64 sm:max-h-72 object-contain mx-auto rounded border border-white/10 shadow-inner bg-black/60 transition duration-500 group-hover:scale-[1.02]" />
                <div class="mt-2 text-center">
                  <span class="inline-block font-mono text-[9px] tracking-[0.2em] text-zinc-400 uppercase bg-ink-900/90 px-2 py-0.5 rounded border border-white/5" dir="ltr">
                    EXHIBIT-${c.code}-A
                  </span>
                </div>
              </div>
            </div>
            <div class="text-center sm:text-start flex-1 max-w-full sm:max-w-sm">
              <div class="inline-flex items-center gap-1.5 text-xs font-bold text-amber-300/90 mb-1.5">
                ${svg(ICON.file, 'h-3.5 w-3.5 text-amber-400')} دۆسیەی لێکۆڵینەوەی فەرمی
              </div>
              <p class="text-xs sm:text-sm text-zinc-400 leading-relaxed">
                وێنەی گومانلێکراو یان بەڵگەنامەی تۆمارکراو لە دۆسیەی لێکۆڵینەوەی پۆلیس و دەزگا هەواڵگرییەکان دەربارەی <strong class="text-zinc-200">${c.title}</strong>.
              </p>
              <div class="mt-3 flex flex-wrap justify-center sm:justify-start items-center gap-2 font-mono text-[10px] text-zinc-500" dir="ltr">
                <span class="rounded bg-white/5 px-2 py-0.5">STATUS: LOGGED</span>
                <span class="rounded bg-white/5 px-2 py-0.5">FORENSIC ARCHIVE</span>
              </div>
            </div>
          </div>` : '')}

          ${(c.police_audio && typeof c.police_audio === 'string' && c.police_audio.trim()) ? `
          <!-- Audio Evidence Player & Dynamic Kurdish Subtitles -->
          <div class="police-audio-container rounded-xl border border-blood-500/30 bg-ink-950/80 p-3.5 sm:p-5 shadow-inner">
            <div class="flex flex-wrap items-center justify-between gap-2 mb-3">
              <div class="flex items-center gap-2">
                <span class="relative flex h-2.5 w-2.5">
                  <span class="animate-ping absolute inline-flex h-full w-full rounded-full bg-blood-400 opacity-75"></span>
                  <span class="relative inline-flex rounded-full h-2.5 w-2.5 bg-blood-500"></span>
                </span>
                <span class="text-xs sm:text-sm font-bold text-zinc-200 font-mono flex items-center gap-1.5">
                  ${svg(ICON.target, 'h-3.5 w-3.5 text-blood-400')}
                  تۆماری دەنگیی بەڵگەی پۆلیس (Audio Evidence)
                </span>
              </div>
              <span class="font-mono text-[9px] sm:text-[10px] tracking-[0.2em] text-amber-400 uppercase bg-amber-950/50 px-2.5 py-0.5 rounded border border-amber-500/30" dir="ltr">
                AUDIO ARCHIVE • TAPE-${c.code}
              </span>
            </div>

            <div class="audio-player-wrapper relative rounded-lg bg-black/80 p-2.5 sm:p-3.5 border border-white/10 shadow-lg">
              <audio controls preload="metadata" data-audio-evidence class="w-full h-10 accent-blood-500 outline-none">
                <source src="${c.police_audio}" type="audio/mpeg">
                ${c.police_audio_subtitle ? `<track kind="captions" label="Kurdish" src="${c.police_audio_subtitle}" srclang="ku" default>` : ''}
                پەپکەژەنەکەت پشتگیری لە لێدانی دەنگ ناکات.
              </audio>

              ${c.police_audio_subtitle ? `
              <!-- Closed Captions Monitor / Police Teletype Box -->
              <div data-subtitle-monitor class="subtitle-monitor mt-3 rounded-lg border border-amber-500/30 bg-black/90 p-3 sm:p-4 shadow-inner" dir="rtl">
                <div class="flex items-center justify-between border-b border-white/10 pb-1.5 mb-2 text-[10px] text-zinc-500 font-mono" dir="ltr">
                  <span class="flex items-center gap-1.5 text-amber-400 font-semibold">
                    <span class="inline-block h-2 w-2 rounded-full bg-emerald-400 animate-pulse shadow-[0_0_6px_#34d399]"></span>
                    LIVE CLOSED CAPTIONS [KU]
                  </span>
                  <span class="text-zinc-500 tracking-wider">TELETYPE DECODER</span>
                </div>
                <div class="min-h-[46px] flex items-center justify-center text-center px-2">
                  <p data-caption-text class="police-teletype text-xs sm:text-sm text-amber-300 font-medium leading-relaxed tracking-wide select-none transition-all duration-150">
                    ▶ دوگمەی Play دابگرە بۆ گوێگرتن لە بەڵگە دەنگییەکە و بینینی ژێرنووسە هاوکاتەکان
                  </p>
                </div>
              </div>` : ''}
            </div>
          </div>` : ''}
        </section>` : ''}

        ${c.poll ? `
        <!-- Poll Section -->
        <section data-poll class="mt-6 sm:mt-8 rounded-2xl border border-ember-400/20 bg-ink-950/70 p-4 shadow-xl sm:p-6" aria-labelledby="poll-q-${c.id}">
          <div class="flex items-center gap-2 font-mono text-[10px] tracking-[0.3em] text-zinc-500" dir="ltr">
            <span class="pulse-dot h-2 w-2 rounded-full bg-ember-400 text-ember-400"></span> PUBLIC POLL
          </div>
          <h3 id="poll-q-${c.id}" class="mt-2.5 sm:mt-3 flex items-start gap-2 text-base sm:text-xl font-extrabold leading-snug text-ember-300">
            ${svg(ICON.bulb, 'mt-0.5 sm:mt-1 h-4 w-4 sm:h-5 sm:w-5 shrink-0 text-blood-400')}
            <span>${c.poll.question}</span>
          </h3>

          <div class="mt-3.5 sm:mt-4 space-y-2 sm:space-y-2.5" role="group" aria-labelledby="poll-q-${c.id}">
            ${c.poll.options.map((o) => `
            <button type="button" data-vote aria-pressed="false"
              class="relative block w-full overflow-hidden rounded-xl border border-white/10 bg-ink-900/70 px-3.5 py-3 sm:px-4 sm:py-3.5 text-start text-xs sm:text-base text-zinc-200 transition duration-300 enabled:hover:border-blood-500/50 enabled:hover:bg-red-900/60 enabled:active:scale-[0.99] disabled:cursor-default focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ember-400/60">
              <span data-bar class="absolute inset-y-0 start-0 transition-[width] duration-1000 ease-out" style="width:0%" aria-hidden="true"></span>
              <span class="relative z-[1] flex items-center justify-between gap-2.5 sm:gap-3">
                <span class="flex min-w-0 items-center gap-2.5 sm:gap-3">
                  <span data-dot class="h-3.5 w-3.5 sm:h-4 sm:w-4 shrink-0 rounded-full border-2 border-zinc-500 transition" aria-hidden="true"></span>
                  <span class="leading-relaxed">${o}</span>
                </span>
                <span data-pct class="hidden shrink-0 text-xs sm:text-sm font-extrabold text-ember-300"></span>
              </span>
            </button>`).join('')}
          </div>

          <p data-poll-msg role="status" aria-live="polite"
            class="hidden mt-3 sm:mt-4 items-center gap-2 rounded-lg border border-ember-400/20 bg-ember-400/[0.06] px-3.5 py-2.5 sm:px-4 sm:py-3 text-xs sm:text-sm text-ember-200">
            ✓ سوپاس بۆ دەنگدانەکەت، ڕای تۆ تۆمار کرا.
          </p>
        </section>` : ''}

        <div class="mt-7 sm:mt-9 grid gap-4 sm:gap-5 md:grid-cols-2">
          <section class="rounded-xl border border-white/[0.07] bg-ink-950/50 p-4 sm:p-5">
            <h3 class="flex items-center gap-2 font-bold text-zinc-100">${svg(ICON.file, 'h-4 w-4 sm:h-5 sm:w-5 accent-text')} خاڵە سەرەکییەکان</h3>
            <ol class="mt-3.5 sm:mt-4 space-y-2.5 sm:space-y-3">
              ${c.facts.map((f, i) => `
                <li class="flex gap-2.5 sm:gap-3 text-xs sm:text-sm leading-relaxed text-zinc-400">
                  <span class="chip-cat grid h-5 w-5 sm:h-6 sm:w-6 shrink-0 place-items-center rounded-md text-[11px] sm:text-xs font-bold">${toKu(i + 1)}</span>
                  <span>${f}</span>
                </li>`).join('')}
            </ol>
          </section>
          <section class="rounded-xl border border-white/[0.07] bg-ink-950/50 p-4 sm:p-5">
            <h3 class="flex items-center gap-2 font-bold text-zinc-100">${svg(ICON.bulb, 'h-4 w-4 sm:h-5 sm:w-5 text-ember-400')} تیۆرییە باوەکان</h3>
            <ul class="mt-3.5 sm:mt-4 space-y-2.5 sm:space-y-3">
              ${c.theories.map((t) => `
                <li class="rounded-lg border border-white/5 bg-white/[0.02] px-3.5 py-2.5 sm:px-4 sm:py-3 text-xs sm:text-sm leading-relaxed text-zinc-300">${t}</li>`).join('')}
            </ul>
          </section>
        </div>

        <div class="mt-7 sm:mt-9 flex flex-col sm:flex-row gap-2.5 sm:gap-3 border-t border-white/10 pt-5 sm:pt-6">
          <a href="#tip" data-close-modal id="modal-tip-btn" class="btn-primary w-full sm:w-auto text-center">زانیاریت هەیە؟</a>
          <button type="button" data-close-modal id="modal-back-btn" class="btn-ghost w-full sm:w-auto">گەڕانەوە بۆ ئەرشیڤ</button>
        </div>
      </div>
    </div>`;
  };

  /* ---------- Core Performance & Incremental Pagination Engine ---------- */
  const PAGE_SIZE = 12;
  let renderedCount = 0;
  let isLoading = false;
  let currentFilteredList = [];
  let loadObserver = null;

  const grid = $('#case-grid');
  const emptyEl = $('#empty-state');
  const countEl = $('#result-count');
  const searchEls = $$('.js-search');
  const loadMoreContainer = $('#load-more-container');
  const loadBtn = $('#load-more-btn');
  const spinner = $('[data-spinner]', loadBtn);
  const icon = $('[data-icon]', loadBtn);
  const label = $('[data-label]', loadBtn);
  const badge = $('[data-badge]', loadBtn);
  const paginationStatus = $('#pagination-status');
  const a11yAnnouncer = $('#a11y-announcer');

  function getCaseSearchText(c) {
    if (!c._searchStr) {
      c._searchStr = norm([c.title, c.en, c.synopsis, c.location, c.year, c.yearEn, c.date, CATS[c.cat]?.label || ''].join(' '));
    }
    return c._searchStr;
  }

  const matches = (c, q) => !q || getCaseSearchText(c).includes(q);

  function getFilteredCases() {
    const q = norm(state.q);
    const source = (window.CASES && Array.isArray(window.CASES)) ? window.CASES : CASES;
    return source.filter((c) => (state.filter === 'all' || c.cat === state.filter) && matches(c, q));
  }

  function renderChunk(start, size) {
    const chunk = currentFilteredList.slice(start, start + size);
    if (chunk.length === 0) return 0;

    const html = chunk.map((c, idx) => cardHTML(c, start + idx)).join('');
    grid.insertAdjacentHTML('beforeend', html);

    renderedCount += chunk.length;
    return chunk.length;
  }

  function setButtonLoading(loading) {
    if (!loadBtn) return;
    loadBtn.disabled = loading;
    if (loading) {
      spinner?.classList.remove('hidden');
      icon?.classList.add('hidden');
      if (label) label.textContent = 'تکایە چاوەڕوان بە...';
    } else {
      spinner?.classList.add('hidden');
      icon?.classList.remove('hidden');
      if (label) label.textContent = 'بارکردنی دۆسیەی زیاتر';
    }
  }

  function updatePaginationUI() {
    const total = currentFilteredList.length;
    const remaining = Math.max(0, total - renderedCount);

    if (total === 0 || total <= PAGE_SIZE) {
      loadMoreContainer?.classList.add('hidden');
    } else if (renderedCount >= total) {
      loadMoreContainer?.classList.remove('hidden');
      if (loadBtn) loadBtn.disabled = true;
      icon?.classList.add('hidden');
      spinner?.classList.add('hidden');
      if (label) label.textContent = 'هەموو دۆسیەکان بارکران';
      if (badge) badge.textContent = `✓ ${toKu(total)}`;
    } else {
      loadMoreContainer?.classList.remove('hidden');
      if (loadBtn) loadBtn.disabled = false;
      icon?.classList.remove('hidden');
      spinner?.classList.add('hidden');
      if (label) label.textContent = 'بارکردنی دۆسیەی زیاتر';
      if (badge) badge.textContent = `${toKu(remaining)} مابووە`;
    }

    if (paginationStatus) {
      paginationStatus.textContent = total > 0 ? `پیشاندانی ${toKu(renderedCount)} لە ${toKu(total)} دۆسیە` : '';
    }
  }

  function updateResultCount() {
    const total = currentFilteredList.length;
    if (countEl) countEl.textContent = `پیشاندانی ${toKu(renderedCount)} لە ${toKu(total)} دۆسیە`;
  }

  function updateFilterCounts() {
    const q = norm(state.q);
    const source = (window.CASES && Array.isArray(window.CASES)) ? window.CASES : CASES;
    const matchingCases = q ? source.filter((c) => matches(c, q)) : source;
    const counts = { all: matchingCases.length, disappearance: 0, crime: 0, paranormal: 0 };
    for (let i = 0; i < matchingCases.length; i++) {
      const cat = matchingCases[i].cat;
      if (counts[cat] !== undefined) counts[cat]++;
    }
    $$('[data-count]').forEach((el) => {
      const key = el.dataset.count;
      el.textContent = toKu(counts[key] ?? 0);
    });
  }

  function announceA11y(message) {
    if (a11yAnnouncer) {
      a11yAnnouncer.textContent = '';
      setTimeout(() => { a11yAnnouncer.textContent = message; }, 50);
    }
  }

  function loadMore() {
    if (isLoading) return;
    if (renderedCount >= currentFilteredList.length) {
      updatePaginationUI();
      return;
    }

    isLoading = true;
    setButtonLoading(true);

    requestAnimationFrame(() => {
      const appended = renderChunk(renderedCount, PAGE_SIZE);
      isLoading = false;
      setButtonLoading(false);
      updatePaginationUI();
      updateResultCount();

      if (appended > 0) {
        announceA11y(`${toKu(appended)} دۆسیەی نوێ بارکران. سەرجەم ${toKu(renderedCount)} لە ${toKu(currentFilteredList.length)} دۆسیە.`);
      }
    });
  }

  function resetAndRender() {
    renderedCount = 0;
    if (grid) grid.innerHTML = '';
    currentFilteredList = getFilteredCases();

    const total = currentFilteredList.length;
    if (emptyEl) emptyEl.hidden = total > 0;
    const eq = $('#empty-query');
    if (eq) eq.textContent = state.q || '—';

    if (total > 0) {
      renderChunk(0, PAGE_SIZE);
    }

    updatePaginationUI();
    updateResultCount();
    updateFilterCounts();
  }

  function setFilter(filter) {
    state.filter = filter;
    $$('.filter-btn').forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.filter === filter)));
    resetAndRender();
  }

  /* ---------- Event Delegation & Listeners ---------- */
  $$('.filter-btn').forEach((btn) => btn.addEventListener('click', () => setFilter(btn.dataset.filter)));

  $$('[data-nav-filter]').forEach((a) => a.addEventListener('click', () => {
    setFilter(a.dataset.navFilter);
    closeMenu();
  }));

  let searchDebounceTimer = null;
  searchEls.forEach((input) => {
    input.addEventListener('input', () => {
      state.q = input.value;
      searchEls.forEach((o) => { if (o !== input) o.value = input.value; });
      clearTimeout(searchDebounceTimer);
      searchDebounceTimer = setTimeout(resetAndRender, 150);
    });
    input.addEventListener('keydown', (e) => {
      if (e.key === 'Enter') { e.preventDefault(); $('#cases')?.scrollIntoView({ behavior: 'smooth' }); closeMenu(); }
      if (e.key === 'Escape') { input.value = ''; input.dispatchEvent(new Event('input')); input.blur(); }
    });
  });

  document.addEventListener('keydown', (e) => {
    const typing = /INPUT|TEXTAREA|SELECT/.test(document.activeElement?.tagName || '');
    if (e.key === '/' && !typing && !modal.open) {
      e.preventDefault();
      const target = window.matchMedia('(min-width: 768px)').matches ? $('#search-desktop') : (openMenu(), $('#search-mobile'));
      target?.focus();
    }
  });

  $('#reset-filters-btn')?.addEventListener('click', () => {
    state.q = '';
    searchEls.forEach((i) => (i.value = ''));
    setFilter('all');
  });

  loadBtn?.addEventListener('click', loadMore);

  grid?.addEventListener('click', (e) => {
    if (e.target.closest('[data-play-card-audio], audio, .case-card-audio')) {
      return;
    }
    const cardOrBtn = e.target.closest('[data-open-case], [data-case]');
    if (!cardOrBtn) return;
    const caseId = cardOrBtn.dataset.openCase || cardOrBtn.dataset.case;
    if (caseId) {
      e.preventDefault();
      openCase(caseId);
    }
  });

  /* ---------- Case Card Audio Narration Controller ---------- */
  document.addEventListener('click', (e) => {
    const audioBtn = e.target.closest('[data-play-card-audio]');
    if (!audioBtn) return;
    e.preventDefault();
    e.stopPropagation();

    const caseId = audioBtn.dataset.playCardAudio;
    const card = audioBtn.closest('.case-card');
    if (!card) return;

    const audio = card.querySelector(`audio[data-card-audio="${caseId}"]`);
    if (!audio) return;

    const isPlaying = !audio.paused && !audio.ended && audio.currentTime > 0;

    if (isPlaying) {
      audio.pause();
    } else {
      // Pause any other playing audio on the entire document
      $$('audio').forEach((a) => {
        if (a !== audio && !a.paused) {
          a.pause();
        }
      });

      // Reset all other card audio buttons
      $$('.case-card-audio').forEach((box) => {
        if (box !== audioBtn.closest('.case-card-audio')) {
          const ic = box.querySelector('[data-play-icon]');
          const txt = box.querySelector('[data-play-text]');
          const wv = box.querySelector('[data-audio-wave]');
          if (ic) ic.innerHTML = '<svg class="h-3 w-3 translate-x-[-0.5px]" viewBox="0 0 24 24" fill="currentColor"><polygon points="6 3 20 12 6 21 6 3"/></svg>';
          if (txt) txt.textContent = 'گوێگرتن لە دۆسیەکە 🎧';
          if (wv) wv.classList.add('hidden');
        }
      });

      audio.classList.remove('hidden');
      audio.controls = true;
      audio.play().catch(() => { });
    }
  });

  document.addEventListener('play', (e) => {
    if (e.target.matches('audio[data-card-audio]')) {
      const card = e.target.closest('.case-card');
      if (!card) return;
      const icon = card.querySelector('[data-play-icon]');
      const text = card.querySelector('[data-play-text]');
      const wave = card.querySelector('[data-audio-wave]');
      if (icon) icon.innerHTML = '<svg class="h-3 w-3" viewBox="0 0 24 24" fill="currentColor"><rect x="6" y="4" width="4" height="16"/><rect x="14" y="4" width="4" height="16"/></svg>';
      if (text) text.textContent = 'ڕاگرتنی دەنگ ⏸️';
      if (wave) wave.classList.remove('hidden');
      e.target.classList.remove('hidden');
      e.target.controls = true;
      AmbientAtmosphere.play();
    }
  }, true);

  document.addEventListener('pause', (e) => {
    if (e.target.matches('audio[data-card-audio]')) {
      const card = e.target.closest('.case-card');
      if (!card) return;
      const icon = card.querySelector('[data-play-icon]');
      const text = card.querySelector('[data-play-text]');
      const wave = card.querySelector('[data-audio-wave]');
      if (icon) icon.innerHTML = '<svg class="h-3 w-3 translate-x-[-0.5px]" viewBox="0 0 24 24" fill="currentColor"><polygon points="6 3 20 12 6 21 6 3"/></svg>';
      if (text) text.textContent = 'گوێگرتن لە دۆسیەکە 🎧';
      if (wave) wave.classList.add('hidden');
      AmbientAtmosphere.pause();
    }
  }, true);

  document.addEventListener('ended', (e) => {
    if (e.target.matches('audio[data-card-audio]')) {
      const card = e.target.closest('.case-card');
      if (!card) return;
      const icon = card.querySelector('[data-play-icon]');
      const text = card.querySelector('[data-play-text]');
      const wave = card.querySelector('[data-audio-wave]');
      if (icon) icon.innerHTML = '<svg class="h-3 w-3 translate-x-[-0.5px]" viewBox="0 0 24 24" fill="currentColor"><polygon points="6 3 20 12 6 21 6 3"/></svg>';
      if (text) text.textContent = 'گوێگرتن لە دۆسیەکە 🎧';
      if (wave) wave.classList.add('hidden');
      AmbientAtmosphere.pause();
    }
  }, true);

  if (window.matchMedia('(hover: hover) and (pointer: fine)').matches && grid) {
    let pointerRAF = null;
    grid.addEventListener('pointermove', (e) => {
      if (e.pointerType === 'touch') return;
      const card = e.target.closest('.case-card');
      if (!card) return;
      if (!pointerRAF) {
        pointerRAF = requestAnimationFrame(() => {
          const r = card.getBoundingClientRect();
          card.style.setProperty('--mx', `${e.clientX - r.left}px`);
          card.style.setProperty('--my', `${e.clientY - r.top}px`);
          pointerRAF = null;
        });
      }
    }, { passive: true });
  }

  // Desktop mystery flashlight overlay
  if (window.matchMedia('(hover: hover) and (pointer: fine)').matches) {
    const flashlight = document.getElementById('flashlight-overlay');
    if (flashlight) {
      let flashlightRAF = null;
      let mouseX = window.innerWidth / 2;
      let mouseY = window.innerHeight / 2;

      const updateFlashlightPosition = () => {
        flashlight.style.setProperty('--flashlight-x', `${mouseX}px`);
        flashlight.style.setProperty('--flashlight-y', `${mouseY}px`);
        if (!flashlight.classList.contains('is-active')) {
          flashlight.classList.add('is-active');
        }
        flashlightRAF = null;
      };

      window.addEventListener('mousemove', (e) => {
        mouseX = e.clientX;
        mouseY = e.clientY;
        if (!flashlightRAF) {
          flashlightRAF = requestAnimationFrame(updateFlashlightPosition);
        }
      }, { passive: true });

      document.addEventListener('mouseleave', () => {
        flashlight.classList.remove('is-active');
      });
    }
  }

  if ('IntersectionObserver' in window && loadBtn) {
    loadObserver = new IntersectionObserver((entries) => {
      const entry = entries[0];
      if (entry && entry.isIntersecting && !isLoading && renderedCount < currentFilteredList.length) {
        loadMore();
      }
    }, { rootMargin: '300px 0px' });
    loadObserver.observe(loadBtn);
  }

  /* ==========================================================================
     Ambient Atmosphere Soundscape Controller (کەشوهەوای تەمومژاوی 🌧️)
     ========================================================================== */
  const AmbientAtmosphere = (function () {
    const DEFAULT_VOLUME = 0.22; // 22% cinematic low volume so narration voice is crystal clear
    const AMBIENT_SRC = 'https://assets.mixkit.co/active_storage/sfx/1255/1255-preview.mp3';
    let volume = DEFAULT_VOLUME;
    let isPlaying = false;
    let audioCtx = null;
    let synthGain = null;
    let synthNodes = [];
    let isSynthRunning = false;
    let thunderTimer = null;
    let audioEl = null;

    function ensureAudioContext() {
      try {
        const AudioCtxClass = window.AudioContext || window.webkitAudioContext;
        if (!AudioCtxClass) return null;
        if (!audioCtx) {
          audioCtx = new AudioCtxClass();
        }
        if (audioCtx.state === 'suspended') {
          audioCtx.resume().catch(() => {});
        }
        return audioCtx;
      } catch (e) {
        return null;
      }
    }

    function getAudioEl() {
      if (audioEl) return audioEl;
      let el = document.getElementById('ambient-audio');
      if (!el) {
        el = document.createElement('audio');
        el.id = 'ambient-audio';
        el.className = 'hidden';
        document.body.appendChild(el);
      }
      el.src = AMBIENT_SRC;
      el.loop = true;
      el.setAttribute('crossorigin', 'anonymous');
      el.preload = 'auto';
      audioEl = el;
      return audioEl;
    }

    function startProceduralSynth() {
      try {
        const ctx = ensureAudioContext();
        if (!ctx) return;

        stopProceduralSynth();

        // Master GainNode
        synthGain = ctx.createGain();
        const now = ctx.currentTime;
        synthGain.gain.setValueAtTime(0.001, now);
        synthGain.gain.exponentialRampToValueAtTime(Math.max(0.001, volume), now + 0.35);
        synthGain.connect(ctx.destination);

        // Continuous Pink Noise Generator (5-second stereo buffer for seamless continuous rain)
        const bufferSize = ctx.sampleRate * 5;
        const noiseBuffer = ctx.createBuffer(2, bufferSize, ctx.sampleRate);
        for (let channel = 0; channel < 2; channel++) {
          const output = noiseBuffer.getChannelData(channel);
          let b0 = 0, b1 = 0, b2 = 0, b3 = 0, b4 = 0, b5 = 0, b6 = 0;
          for (let i = 0; i < bufferSize; i++) {
            const white = Math.random() * 2 - 1;
            b0 = 0.99886 * b0 + white * 0.0555179;
            b1 = 0.99332 * b1 + white * 0.0750759;
            b2 = 0.96900 * b2 + white * 0.1538520;
            b3 = 0.86650 * b3 + white * 0.3104856;
            b4 = 0.55000 * b4 + white * 0.5329522;
            b5 = -0.7616 * b5 - white * 0.0168980;
            output[i] = (b0 + b1 + b2 + b3 + b4 + b5 + b6 + white * 0.5362) * 0.085;
            b6 = white * 0.115926;
          }
        }

        // 1. Rain Layer: Filtered pink noise through Lowpass and Highpass BiquadFilters
        const rainSource = ctx.createBufferSource();
        rainSource.buffer = noiseBuffer;
        rainSource.loop = true;

        const rainHighpass = ctx.createBiquadFilter();
        rainHighpass.type = 'highpass';
        rainHighpass.frequency.setValueAtTime(280, now);

        const rainLowpass = ctx.createBiquadFilter();
        rainLowpass.type = 'lowpass';
        rainLowpass.frequency.setValueAtTime(1450, now);
        rainLowpass.Q.setValueAtTime(0.5, now);

        const rainGain = ctx.createGain();
        rainGain.gain.setValueAtTime(0.85, now);

        rainSource.connect(rainHighpass);
        rainHighpass.connect(rainLowpass);
        rainLowpass.connect(rainGain);
        rainGain.connect(synthGain);
        rainSource.start();

        // 2. Night Wind Layer: Modulated low-frequency nocturnal breeze
        const windSource = ctx.createBufferSource();
        windSource.buffer = noiseBuffer;
        windSource.loop = true;

        const windFilter = ctx.createBiquadFilter();
        windFilter.type = 'lowpass';
        windFilter.frequency.setValueAtTime(230, now);

        const windLfo = ctx.createOscillator();
        windLfo.frequency.setValueAtTime(0.08, now); // ~12s wind cycle
        const windLfoGain = ctx.createGain();
        windLfoGain.gain.setValueAtTime(110, now);
        windLfo.connect(windLfoGain);
        windLfoGain.connect(windFilter.frequency);
        windLfo.start();

        const windGain = ctx.createGain();
        windGain.gain.setValueAtTime(0.55, now);

        windSource.connect(windFilter);
        windFilter.connect(windGain);
        windGain.connect(synthGain);
        windSource.start();

        // 3. Distant Thunder Rumble Scheduler (every 20-35s)
        function triggerThunder() {
          if (!isSynthRunning || !audioCtx || !synthGain) return;
          try {
            const thunderOsc = ctx.createOscillator();
            thunderOsc.type = 'sine';
            thunderOsc.frequency.setValueAtTime(48 + Math.random() * 22, ctx.currentTime);

            const tGain = ctx.createGain();
            const tNow = ctx.currentTime;
            tGain.gain.setValueAtTime(0.0001, tNow);
            tGain.gain.linearRampToValueAtTime(0.32, tNow + 1.8);
            tGain.gain.exponentialRampToValueAtTime(0.0001, tNow + 5.2);

            thunderOsc.connect(tGain);
            tGain.connect(synthGain);
            thunderOsc.start(tNow);
            thunderOsc.stop(tNow + 5.3);
          } catch (e) {}

          const nextDelay = (20 + Math.random() * 18) * 1000;
          thunderTimer = setTimeout(triggerThunder, nextDelay);
        }
        thunderTimer = setTimeout(triggerThunder, 8000);

        synthNodes = [rainSource, rainHighpass, rainLowpass, rainGain, windSource, windFilter, windGain, windLfo, windLfoGain];
        isSynthRunning = true;
      } catch (err) {
        console.warn('Web Audio API procedural soundscape error:', err);
      }
    }

    function stopProceduralSynth() {
      if (thunderTimer) {
        clearTimeout(thunderTimer);
        thunderTimer = null;
      }
      if (synthGain && audioCtx) {
        try {
          synthGain.gain.linearRampToValueAtTime(0.0001, audioCtx.currentTime + 0.3);
        } catch (e) {}
      }
      setTimeout(() => {
        synthNodes.forEach((node) => {
          try {
            if (node.stop) node.stop();
            if (node.disconnect) node.disconnect();
          } catch (e) {}
        });
        synthNodes = [];
        isSynthRunning = false;
      }, 350);
    }

    function play() {
      isPlaying = true;
      ensureAudioContext();

      const el = getAudioEl();
      let startedOnline = false;

      if (el) {
        el.volume = volume;
        const playPromise = el.play();
        if (playPromise !== undefined) {
          playPromise
            .then(() => {
              startedOnline = true;
              if (isSynthRunning) {
                stopProceduralSynth();
              }
            })
            .catch(() => {
              // Online play blocked or errored -> start procedural synthesizer immediately
              startProceduralSynth();
            });
        }
      } else {
        startProceduralSynth();
      }

      // Instant Fallback Timer: If audio element isn't actively playing within 300ms, start procedural synth
      setTimeout(() => {
        if (isPlaying && (!el || el.paused || el.readyState < 2) && !isSynthRunning) {
          startProceduralSynth();
        }
      }, 300);

      updateUI();
    }

    function pause() {
      isPlaying = false;
      const el = getAudioEl();
      if (el) {
        try { el.pause(); } catch (e) {}
      }
      stopProceduralSynth();
      updateUI();
    }

    function toggle() {
      ensureAudioContext();
      if (isPlaying) {
        pause();
      } else {
        play();
      }
    }

    function setVolume(newVol) {
      volume = Math.max(0, Math.min(1, newVol));
      const el = getAudioEl();
      if (el) el.volume = volume;
      if (synthGain && audioCtx) {
        try {
          synthGain.gain.linearRampToValueAtTime(Math.max(0.0001, volume), audioCtx.currentTime + 0.05);
        } catch (e) {}
      }
      updateUI();
    }

    function updateUI() {
      const btns = document.querySelectorAll('[data-ambient-toggle]');
      btns.forEach((btn) => {
        const badge = btn.querySelector('[data-ambient-status]');
        const icon = btn.querySelector('[data-ambient-icon]');
        if (isPlaying) {
          btn.classList.add('border-cyan-500/60', 'bg-cyan-950/50', 'text-cyan-200', 'shadow-[0_0_15px_rgba(6,182,212,0.3)]');
          btn.classList.remove('border-white/10', 'bg-white/5', 'text-zinc-300');
          if (badge) {
            badge.textContent = 'چالاکە 🌧️';
            badge.className = 'text-[10px] font-mono px-1.5 py-0.5 rounded bg-cyan-900/80 text-cyan-200 border border-cyan-400/50 shadow-sm animate-pulse';
          }
          if (icon) icon.classList.add('animate-bounce');
        } else {
          btn.classList.remove('border-cyan-500/60', 'bg-cyan-950/50', 'text-cyan-200', 'shadow-[0_0_15px_rgba(6,182,212,0.3)]');
          btn.classList.add('border-white/10', 'bg-white/5', 'text-zinc-300');
          if (badge) {
            badge.textContent = 'ناچالاک';
            badge.className = 'text-[10px] font-mono px-1.5 py-0.5 rounded bg-zinc-800 text-zinc-400 border border-white/10';
          }
          if (icon) icon.classList.remove('animate-bounce');
        }
      });

      const sliders = document.querySelectorAll('[data-ambient-slider]');
      sliders.forEach((slider) => {
        slider.value = Math.round(volume * 100);
      });

      const labels = document.querySelectorAll('[data-ambient-volume-label]');
      labels.forEach((label) => {
        label.textContent = Math.round(volume * 100) + '%';
      });
    }

    return {
      play,
      pause,
      toggle,
      setVolume,
      getVolume: () => volume,
      isPlaying: () => isPlaying,
      ensureAudioContext,
      updateUI,
    };
  })();

  function setupAmbientSoundscape(container) {
    const narrationAudio = container.querySelector('audio[data-narration-audio]');
    const ambientBtn = container.querySelector('[data-ambient-toggle]');
    const ambientSlider = container.querySelector('[data-ambient-slider]');

    if (narrationAudio) {
      narrationAudio.addEventListener('play', () => {
        AmbientAtmosphere.ensureAudioContext();
        AmbientAtmosphere.play();
      });
      narrationAudio.addEventListener('pause', () => {
        AmbientAtmosphere.pause();
      });
      narrationAudio.addEventListener('ended', () => {
        AmbientAtmosphere.pause();
      });
    }

    if (ambientBtn) {
      ambientBtn.addEventListener('click', (e) => {
        e.preventDefault();
        e.stopPropagation();
        AmbientAtmosphere.ensureAudioContext();
        AmbientAtmosphere.toggle();
      });
    }

    if (ambientSlider) {
      ambientSlider.addEventListener('input', (e) => {
        const val = parseFloat(e.target.value) / 100;
        AmbientAtmosphere.setVolume(val);
      });
    }

    AmbientAtmosphere.updateUI();
  }

  /* ---------- Audio Evidence & Closed Captions Controller ---------- */
  function setupAudioCaptions(container, caseData) {
    if (!caseData || !caseData.police_audio || typeof caseData.police_audio !== 'string' || !caseData.police_audio.trim()) return;
    const audio = container.querySelector('audio[data-audio-evidence]');
    if (!audio) return;

    const captionEl = container.querySelector('[data-caption-text]');
    const monitorEl = container.querySelector('[data-subtitle-monitor]');
    if (!captionEl) return;

    let vttCues = [];
    const defaultIdleText = '▶ دوگمەی Play دابگرە بۆ گوێگرتن لە بەڵگە دەنگییەکە و بینینی ژێرنووسە هاوکاتەکان';
    const playingWaitText = '🎙 دەستپێکردنی پەخشی دەنگیی بەڵگەی تاوان...';
    const endedText = '◼ کۆتایی تۆماری دەنگیی بەڵگەی لێکۆڵینەوە.';

    function parseVTTTime(tStr) {
      if (!tStr) return 0;
      const parts = tStr.trim().split(':');
      let h = 0, m = 0, s = 0;
      if (parts.length === 3) {
        h = parseFloat(parts[0]) || 0;
        m = parseFloat(parts[1]) || 0;
        s = parseFloat(parts[2].replace(',', '.')) || 0;
      } else if (parts.length === 2) {
        m = parseFloat(parts[0]) || 0;
        s = parseFloat(parts[1].replace(',', '.')) || 0;
      }
      return (h * 3600) + (m * 60) + s;
    }

    function parseVTT(content) {
      const cues = [];
      const blocks = content.replace(/\r\n/g, '\n').split(/\n\n+/);
      for (const block of blocks) {
        const lines = block.split('\n').map((l) => l.trim()).filter(Boolean);
        for (let i = 0; i < lines.length; i++) {
          const timeMatch = lines[i].match(/((?:\d{2}:)?\d{2}:\d{2}[.,]\d{3})\s*-->\s*((?:\d{2}:)?\d{2}:\d{2}[.,]\d{3})/);
          if (timeMatch) {
            const start = parseVTTTime(timeMatch[1]);
            const end = parseVTTTime(timeMatch[2]);
            const text = lines.slice(i + 1).join(' ');
            if (text) cues.push({ start, end, text });
            break;
          }
        }
      }
      return cues;
    }

    if (caseData.police_audio_subtitle) {
      fetch(caseData.police_audio_subtitle)
        .then((r) => (r.ok ? r.text() : ''))
        .then((txt) => {
          if (txt) vttCues = parseVTT(txt);
        })
        .catch(() => { });
    }

    function updateCaptions() {
      const curTime = audio.currentTime;
      const textTrack = audio.textTracks && audio.textTracks[0];
      if (textTrack && textTrack.activeCues && textTrack.activeCues.length > 0) {
        const activeText = textTrack.activeCues[0].text;
        if (activeText && captionEl.textContent !== activeText) {
          captionEl.textContent = activeText;
          captionEl.classList.add('text-amber-200');
          if (monitorEl) monitorEl.classList.add('border-amber-400/60');
        }
        return;
      }

      if (vttCues.length > 0) {
        const match = vttCues.find((c) => curTime >= c.start && curTime <= c.end);
        if (match) {
          if (captionEl.textContent !== match.text) {
            captionEl.textContent = match.text;
            captionEl.classList.add('text-amber-200');
            if (monitorEl) monitorEl.classList.add('border-amber-400/60');
          }
        } else if (audio.paused && curTime === 0) {
          captionEl.textContent = defaultIdleText;
          captionEl.classList.remove('text-amber-200');
          if (monitorEl) monitorEl.classList.remove('border-amber-400/60');
        } else if (!audio.paused && curTime > 0 && curTime < (vttCues[0]?.start || 0)) {
          captionEl.textContent = playingWaitText;
        }
      }
    }

    audio.addEventListener('timeupdate', updateCaptions);
    audio.addEventListener('play', () => {
      if (monitorEl) monitorEl.classList.add('border-amber-500/50');
      updateCaptions();
      AmbientAtmosphere.pause();
    });
    audio.addEventListener('pause', () => {
      if (monitorEl) monitorEl.classList.remove('border-amber-500/50');
    });
    audio.addEventListener('ended', () => {
      captionEl.textContent = endedText;
      captionEl.classList.remove('text-amber-200');
      if (monitorEl) monitorEl.classList.remove('border-amber-400/60');
    });

    const textTrack = audio.textTracks && audio.textTracks[0];
    if (textTrack) {
      textTrack.mode = 'showing';
      textTrack.oncuechange = updateCaptions;
    }
  }

  /* ---------- Detective Evidence Board Controller ---------- */
  function setupEvidenceBoard(container, caseData) {
    if (!container) return;
    const c = caseData || (container.dataset.caseId ? findCaseById(container.dataset.caseId) : null);

    let board = container.querySelector('.corkboard-container, [data-evidence-board]');
    if (board) {
      board.classList.remove('hidden');
      board.removeAttribute('hidden');
      board.style.display = '';
    } else if (c) {
      const boardHTML = renderEvidenceBoardHTML(c);
      container.insertAdjacentHTML('beforeend', boardHTML);
      board = container.querySelector('.corkboard-container, [data-evidence-board]');
    }

    if (!board) return;

    const cards = board.querySelectorAll('[data-evidence-card]');
    if (!cards || !cards.length) return;

    cards.forEach((card) => {
      const toggleInspection = (e) => {
        if (e.target.closest('a, button')) return;
        const isCurrentActive = card.classList.contains('is-inspected');
        cards.forEach((otherCard) => otherCard.classList.remove('is-inspected'));
        if (!isCurrentActive) {
          card.classList.add('is-inspected');
        }
      };

      card.addEventListener('click', toggleInspection);
      card.addEventListener('keydown', (e) => {
        if (e.key === 'Enter' || e.key === ' ') {
          e.preventDefault();
          toggleInspection(e);
        }
      });
    });

    container.addEventListener('click', (e) => {
      if (!e.target.closest('[data-evidence-card]')) {
        cards.forEach((card) => card.classList.remove('is-inspected'));
      }
    });
  }

  /* ---------- Modal Controller ---------- */
  const modal = $('#case-modal');
  const modalBody = $('#modal-body');
  let prevActiveEl = null;

  function openCase(id) {
    const c = findCaseById(id);
    if (!c || !modal || !modalBody) return;
    prevActiveEl = document.activeElement;
    modalBody.innerHTML = modalHTML(c);
    modalBody.scrollTop = 0;
    setupAudioCaptions(modalBody, c);
    setupAmbientSoundscape(modalBody);
    setupEvidenceBoard(modalBody, c);
    if (!modal.open) {
      modal.showModal();
    }
    document.body.classList.add('modal-open');
    const closeBtn = modal.querySelector('#modal-close-btn');
    if (closeBtn) closeBtn.focus();
  }

  function closeModal() {
    if (!modal) return;
    if (modal.open) {
      modal.close();
    }
    document.body.classList.remove('modal-open');
    const activeAudios = modalBody ? modalBody.querySelectorAll('audio') : [];
    activeAudios.forEach((audio) => {
      audio.pause();
      audio.currentTime = 0;
    });
    AmbientAtmosphere.pause();
    if (prevActiveEl && typeof prevActiveEl.focus === 'function') {
      prevActiveEl.focus();
      prevActiveEl = null;
    }
  }

  if (modal) {
    modal.addEventListener('close', () => {
      document.body.classList.remove('modal-open');
      AmbientAtmosphere.pause();
      if (prevActiveEl && typeof prevActiveEl.focus === 'function') {
        prevActiveEl.focus();
        prevActiveEl = null;
      }
    });
    modal.addEventListener('cancel', () => { closeModal(); });
    modal.addEventListener('click', (e) => { if (e.target === modal) closeModal(); });
  }

  /* ---------- Poll Handling ---------- */
  function randomShares(n) {
    const weights = Array.from({ length: n }, () => Math.random() + 0.25);
    const sum = weights.reduce((a, b) => a + b, 0);
    const raw = weights.map((w) => (w / sum) * 100);
    const out = raw.map(Math.floor);
    let left = 100 - out.reduce((a, b) => a + b, 0);
    raw.map((r, i) => [r - Math.floor(r), i])
      .sort((a, b) => b[0] - a[0])
      .forEach(([, i]) => { if (left-- > 0) out[i]++; });
    return out;
  }

  function handleVote(buttonElement) {
    const poll = buttonElement.closest('[data-poll]');
    if (!poll || poll.dataset.voted === 'true') return;
    poll.dataset.voted = 'true';

    const options = $$('[data-vote]', poll);
    const shares = randomShares(options.length);

    options.forEach((opt, i) => {
      const chosen = opt === buttonElement;
      opt.disabled = true;
      opt.setAttribute('aria-pressed', String(chosen));
      opt.classList.add(chosen ? 'border-ember-400/60' : 'opacity-75');

      const pct = $('[data-pct]', opt);
      if (pct) {
        pct.textContent = toKu(shares[i]) + '٪';
        pct.classList.remove('hidden');
      }

      const bar = $('[data-bar]', opt);
      if (bar) {
        bar.classList.add(chosen ? 'bg-blood-600/45' : 'bg-white/10');
        requestAnimationFrame(() => requestAnimationFrame(() => { bar.style.width = shares[i] + '%'; }));
      }

      if (chosen) {
        $('[data-dot]', opt)?.classList.add('border-ember-400', 'bg-ember-400');
      }
    });

    const msg = $('[data-poll-msg]', poll);
    if (msg) {
      msg.classList.remove('hidden');
      msg.classList.add('flex');
    }
  }

  document.addEventListener('click', (e) => {
    const voteBtn = e.target.closest('[data-vote]');
    if (voteBtn) return handleVote(voteBtn);
    const heroOpener = e.target.closest('#read-investigation-btn');
    if (heroOpener && heroOpener.dataset.openCase) return openCase(heroOpener.dataset.openCase);
    if (e.target.closest('[data-close-modal]')) closeModal();
  });

  /* ---------- Header & Mobile Menu ---------- */
  const header = $('#site-header');
  let lastScrolled = null;
  let scrollTicking = false;
  const onScroll = () => {
    if (!scrollTicking) {
      scrollTicking = true;
      requestAnimationFrame(() => {
        const isScrolled = window.scrollY > 24;
        if (isScrolled !== lastScrolled && header) {
          lastScrolled = isScrolled;
          header.dataset.scrolled = String(isScrolled);
        }
        scrollTicking = false;
      });
    }
  };
  window.addEventListener('scroll', onScroll, { passive: true });
  onScroll();

  const menuBtn = $('#menu-toggle');
  const menu = $('#mobile-menu');
  function openMenu() {
    if (!menu || !menuBtn) return;
    menu.hidden = false;
    menuBtn.setAttribute('aria-expanded', 'true');
    $('#menu-icon-open')?.classList.add('hidden');
    $('#menu-icon-close')?.classList.remove('hidden');
  }
  function closeMenu() {
    if (!menu || !menuBtn) return;
    menu.hidden = true;
    menuBtn.setAttribute('aria-expanded', 'false');
    $('#menu-icon-open')?.classList.remove('hidden');
    $('#menu-icon-close')?.classList.add('hidden');
  }
  menuBtn?.addEventListener('click', () => (menu?.hidden ? openMenu() : closeMenu()));
  $$('#mobile-menu a').forEach((a) => a.addEventListener('click', closeMenu));
  document.addEventListener('click', (e) => {
    if (menu && !menu.hidden && !menu.contains(e.target) && menuBtn && !menuBtn.contains(e.target)) {
      closeMenu();
    }
  });
  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape' && menu && !menu.hidden) closeMenu();
  });

  // Pause CSS animations when tab is hidden
  document.addEventListener('visibilitychange', () => {
    document.body.classList.toggle('page-hidden', document.hidden);
  });

  // Active nav link observer
  const navItems = [
    { el: $('#nav-home'), target: $('#top') },
    { el: $('#nav-archive'), target: $('#cases') }
  ];

  if ('IntersectionObserver' in window) {
    const navObserver = new IntersectionObserver((entries) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          navItems.forEach((item) => {
            if (item.target === entry.target) {
              item.el?.setAttribute('aria-current', 'page');
            } else {
              item.el?.removeAttribute('aria-current');
            }
          });
        }
      });
    }, { rootMargin: '-40% 0px -40% 0px' });
    navItems.forEach((item) => { if (item.target) navObserver.observe(item.target); });

    const revealer = new IntersectionObserver((entries) => {
      entries.forEach((en) => { if (en.isIntersecting) { en.target.classList.add('is-visible'); revealer.unobserve(en.target); } });
    }, { threshold: 0.12 });
    $$('.reveal').forEach((el) => revealer.observe(el));
  }

  /* ---------- Newsletter / Tip Form ---------- */
  const toast = $('#toast');
  let toastTimer;
  function showToast(msg) {
    if (!toast) return;
    toast.textContent = msg;
    toast.classList.remove('opacity-0', 'translate-y-6');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => toast.classList.add('opacity-0', 'translate-y-6'), 3200);
  }
  $('#tip-form')?.addEventListener('submit', (e) => {
    e.preventDefault();
    const email = $('#tip-email');
    if (!email || !email.checkValidity() || !email.value.trim()) {
      email?.focus();
      return showToast('تکایە ئیمەیڵێکی دروست بنووسە.');
    }
    email.value = '';
    showToast('سوپاس! ناوت لە لیستی لێکۆڵەرەکان تۆمار کرا. 🕯️');
  });

  /* ---------- Dynamic Year Calculation ---------- */
  const currentYear = new Date().getFullYear();
  const ys = $('#years-since');
  if (ys) ys.textContent = toKu(currentYear - 1971);
  const fy = $('#footer-year');
  if (fy) fy.textContent = toKu(currentYear);

  /* ---------- Main Dynamic Case Display Function ---------- */
  function loadAndDisplayCases() {
    // 1. Check for URL search param filter (e.g., from map.html or timeline.html links)
    const urlParams = new URLSearchParams(window.location.search);
    const initialFilter = urlParams.get('filter');
    if (initialFilter && (initialFilter === 'all' || CATS[initialFilter])) {
      state.filter = initialFilter;
      $$('.filter-btn').forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.filter === initialFilter)));
    }

    // 2. Render featured hero case
    renderHero(FEATURED);

    // 3. Render case archive grid
    resetAndRender();

    // 4. Asynchronously fetch fresh data if on HTTP server
    loadFreshCasesData().then(() => {
      renderHero(FEATURED);
      resetAndRender();
    });
  }

  // Expose global controller
  window.loadAndDisplayCases = loadAndDisplayCases;
  window.resetAndRender = resetAndRender;
  window.openCase = openCase;

  // Run initial boot
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', loadAndDisplayCases);
  } else {
    loadAndDisplayCases();
  }
})();
