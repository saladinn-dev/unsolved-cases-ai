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

  /* ---------- Detective Rank & Case Quiz (localStorage only) ---------- */
  const RANK_KEY = 'detectiveRankData';
  const RANKS = [
    { id: 1, min: 0, name: 'لێکۆڵەری سەرەتایی', emoji: '🥉', level: 'پلەی ١' },
    { id: 2, min: 50, name: 'لێکۆڵەری بەڵگەکان', emoji: '🥈', level: 'پلەی ٢' },
    { id: 3, min: 150, name: 'پسپۆڕی سەرەداوەکان', emoji: '🥇', level: 'پلەی ٣' },
    { id: 4, min: 300, name: 'دادوەری باڵای ئەرشیڤ', emoji: '🎖️', level: 'پلەی ٤' },
  ];
  const EVIDENCE_HINT = /بەڵگ|سەرەداو|دۆز|گوڵ|پارە|پەرەشووت|وێن|ئێسک|تۆز|نامە|جەست|شوێنەوار|خون|چەقۆ|تەرم|کون|پاتری/;
  const QUIZ_LETTERS = ['A', 'B', 'C'];
  let rankCache = null;
  let audioCtx = null;
  let rankBannerTimer = null;

  function defaultRankData() {
    return { xp: 0, inspected: [], completed: [], solved: [], answers: {} };
  }

  function loadRank() {
    if (rankCache) return rankCache;
    try {
      const raw = localStorage.getItem(RANK_KEY);
      const parsed = raw ? JSON.parse(raw) : null;
      const data = defaultRankData();
      if (parsed && typeof parsed === 'object') {
        const xp = Number(parsed.xp);
        data.xp = Number.isFinite(xp) ? Math.max(0, Math.floor(xp)) : 0;
        ['inspected', 'completed', 'solved'].forEach((key) => {
          data[key] = Array.isArray(parsed[key]) ? parsed[key].filter((id) => typeof id === 'string') : [];
        });
        data.answers = parsed.answers && typeof parsed.answers === 'object' ? parsed.answers : {};
      }
      rankCache = data;
    } catch (_) {
      rankCache = defaultRankData();
    }
    return rankCache;
  }

  function saveRank(data) {
    rankCache = data;
    try { localStorage.setItem(RANK_KEY, JSON.stringify(data)); } catch (_) {}
  }

  function rankFor(xp) {
    let current = RANKS[0];
    RANKS.forEach((rank) => { if (xp >= rank.min) current = rank; });
    return current;
  }

  function isCaseSolved(id) {
    return loadRank().solved.includes(id);
  }

  function escapeHtml(value) {
    return String(value ?? '').replace(/[&<>"']/g, (ch) => ({
      '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;',
    }[ch]));
  }

  function stripHtml(value) {
    return String(value || '')
      .replace(/<[^>]*>/g, ' ')
      .replace(/&nbsp;/gi, ' ')
      .replace(/&amp;/gi, '&')
      .replace(/&lt;/gi, '<')
      .replace(/&gt;/gi, '>')
      .replace(/&quot;/gi, '"')
      .replace(/&#39;/gi, "'")
      .replace(/\s+/g, ' ')
      .trim();
  }

  function hashString(value) {
    let h = 2166136261;
    const str = String(value);
    for (let i = 0; i < str.length; i++) {
      h ^= str.charCodeAt(i);
      h = Math.imul(h, 16777619);
    }
    return h >>> 0;
  }

  function makeRng(seed) {
    let a = seed >>> 0;
    return () => {
      a = (a + 0x6D2B79F5) | 0;
      let t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }

  function shuffle(list, rng) {
    const arr = list.slice();
    for (let i = arr.length - 1; i > 0; i--) {
      const j = Math.floor(rng() * (i + 1));
      const tmp = arr[i];
      arr[i] = arr[j];
      arr[j] = tmp;
    }
    return arr;
  }

  function uniqueTexts(list) {
    const out = [];
    const seen = new Set();
    (list || []).forEach((item) => {
      const text = stripHtml(item);
      const key = norm(text);
      if (!text || text.length < 2 || seen.has(key)) return;
      seen.add(key);
      out.push(text);
    });
    return out;
  }

  function archiveCases() {
    const map = new Map();
    const push = (c) => { if (c && c.id) map.set(c.id, c); };
    push(FEATURED);
    push(window.FEATURED);
    const source = (window.CASES && Array.isArray(window.CASES)) ? window.CASES : CASES;
    source.forEach(push);
    (CASES || []).forEach(push);
    return [...map.values()];
  }

  function buildMcq(prompt, correctRaw, poolRaw, rng) {
    const correct = stripHtml(correctRaw);
    if (!correct) return null;
    const pool = uniqueTexts(poolRaw).filter((text) => norm(text) !== norm(correct));
    if (pool.length < 2) return null;
    const options = shuffle([correct, ...shuffle(pool, rng).slice(0, 2)], rng);
    return {
      prompt,
      options,
      answer: options.findIndex((option) => norm(option) === norm(correct)),
    };
  }

  function validSnapshot(snap) {
    return Array.isArray(snap) && snap.length === 3 && snap.every((q) => q
      && typeof q.prompt === 'string'
      && Array.isArray(q.options)
      && q.options.length === 3
      && Number.isInteger(q.answer)
      && q.answer >= 0
      && q.answer < 3);
  }

  function buildQuiz(c) {
    const all = archiveCases();
    const id = c.id || '';
    const others = all.filter((item) => item.id !== id);
    const kinds = [
      {
        key: 'year',
        prompt: 'ئەم ڕووداوە لە کام ساڵ تۆمارکراوە؟',
        value: c.year,
        pool: others.map((item) => item.year),
      },
      {
        key: 'date',
        prompt: 'ڕێکەوتی تۆمارکراوی ئەم دۆسیەیە کامەیە؟',
        value: c.date,
        pool: others.map((item) => item.date),
      },
      {
        key: 'location',
        prompt: 'ئەم ڕووداوە لە کام شوێن یان ناوچە تۆمارکراوە؟',
        value: c.location,
        pool: others.map((item) => item.location),
      },
      {
        key: 'country',
        prompt: 'ئەم دۆسیەیە لە کام وڵات یان ناوچە تۆمارکراوە؟',
        value: c.country || c.location,
        pool: others.map((item) => item.country || item.location),
      },
    ];
    const start = hashString(id) % kinds.length;
    let q1 = null;
    for (let i = 0; i < kinds.length && !q1; i++) {
      const kind = kinds[(start + i) % kinds.length];
      q1 = buildMcq(kind.prompt, kind.value, kind.pool, makeRng(hashString(`${id}:q1:${kind.key}`)));
    }

    const facts = uniqueTexts(c.facts || []);
    const evidence = facts.find((fact) => EVIDENCE_HINT.test(fact)) || facts[0] || c.synopsis;
    const factPool = others.flatMap((item) => item.facts || []);
    const q2 = buildMcq(
      'کام بەڵگە یان سەرەداوەی سەیر لەم دۆسیەیەدا تۆمارکراوە؟',
      evidence,
      factPool,
      makeRng(hashString(`${id}:q2`))
    );

    const theories = uniqueTexts(c.theories || []);
    const theoryPool = others.flatMap((item) => item.theories || []);
    let q3 = theories.length
      ? buildMcq(
        'کامە لە تیۆری یان گریمانە سەرەکییەکانی ئەم دۆسیەیەیە؟',
        theories[0],
        theoryPool,
        makeRng(hashString(`${id}:q3`))
      )
      : null;
    if (!q3) {
      const otherFact = facts.find((fact) => norm(fact) !== norm(stripHtml(evidence))) || c.title;
      const aboutPerson = otherFact === c.title;
      q3 = buildMcq(
        aboutPerson
          ? 'ئەم دۆسیەیە بە کام ناو یان کەسی سەرەکی ناسراوە؟'
          : 'کام خاڵ دەربارەی گومانلێکراو، کەسی ونبوو، یان ڕووداوەکە ڕاستە؟',
        otherFact,
        aboutPerson ? others.map((item) => item.title) : factPool,
        makeRng(hashString(`${id}:q3b`))
      );
    }

    const questions = [q1, q2, q3].filter(Boolean);
    const fillers = [
      ['ئەم دۆسیەیە بە کام ناو ناسراوە؟', c.title, others.map((item) => item.title)],
      ['شوێنی تۆمارکراوی ئەم دۆسیەیە کامەیە؟', c.location || c.country, others.map((item) => item.location || item.country)],
      ['ساڵی تۆمارکراوی ئەم دۆسیەیە کامەیە؟', c.year || c.date, others.map((item) => item.year || item.date)],
    ];
    fillers.forEach((filler, index) => {
      if (questions.length >= 3) return;
      const made = buildMcq(filler[0], filler[1], filler[2], makeRng(hashString(`${id}:fill:${index}`)));
      if (made && !questions.some((q) => norm(q.prompt) === norm(made.prompt))) questions.push(made);
    });
    return questions.slice(0, 3);
  }

  function normalizePicks(picks) {
    const out = [null, null, null];
    if (!Array.isArray(picks)) return out;
    for (let i = 0; i < 3; i++) {
      const value = picks[i];
      out[i] = (value === 0 || value === 1 || value === 2) ? value : null;
    }
    return out;
  }

  function ensureQuizEntry(c) {
    const data = loadRank();
    const current = data.answers[c.id];
    if (current && validSnapshot(current.snapshot)) {
      current.picks = normalizePicks(current.picks);
      return current;
    }
    const snapshot = buildQuiz(c);
    const entry = { picks: [null, null, null], snapshot };
    if (validSnapshot(snapshot)) {
      data.answers[c.id] = entry;
      saveRank(data);
    }
    return entry;
  }

  function solvedTagHTML() {
    return `<div class="detective-solved-badge" data-solved-tag>
      <span class="detective-solved-gold">دۆسیەی پشکنراو - Case Solved ⭐</span>
      <span class="detective-solved-check">پشکنراو ✓</span>
    </div>`;
  }

  function quizResultHTML(quiz, picks) {
    const answered = picks.filter((pick) => pick !== null).length;
    if (answered < 3 || !validSnapshot(quiz)) return '';
    const score = picks.reduce((sum, pick, index) => sum + (pick === quiz[index].answer ? 1 : 0), 0);
    if (score === 3) {
      return `<div class="rounded-xl border border-amber-300/50 bg-gradient-to-l from-amber-900/40 to-ink-950 px-4 py-3 text-center">
        <p class="text-sm font-extrabold text-amber-200 sm:text-base">دۆسیەی پشکنراو - Case Solved ⭐</p>
        <p class="mt-1 text-xs text-amber-100/80">ئەنجام: ${toKu(score)} لە ${toKu(3)}</p>
      </div>`;
    }
    return `<div class="rounded-xl border border-white/10 bg-ink-950/70 px-4 py-3 text-center">
      <p class="text-sm font-bold text-zinc-100">ئەنجام: ${toKu(score)} لە ${toKu(3)}</p>
      <p class="mt-1 text-xs leading-relaxed text-zinc-400">سەرەداوەکان هێشتا کراوەن. خاڵی وەڵامە دروستەکان پارێزراون.</p>
    </div>`;
  }

  function quizSectionHTML(c) {
    const entry = ensureQuizEntry(c);
    const quiz = entry.snapshot;
    if (!validSnapshot(quiz)) return '';
    const picks = entry.picks;
    const answered = picks.filter((pick) => pick !== null).length;
    const cards = quiz.map((question, index) => {
      const pick = picks[index];
      const answeredQ = pick !== null;
      const correct = answeredQ && pick === question.answer;
      const cardClass = answeredQ ? (correct ? 'is-correct is-static' : 'is-wrong is-static') : '';
      const feedback = !answeredQ ? '' : (correct
        ? `<p data-q-feedback class="quiz-feedback is-ok mt-3 rounded-lg px-3 py-2.5 text-xs font-bold leading-relaxed sm:text-sm" role="status">وەڵامی دروستە! بەڵگەکە پشتڕاستکرایەوە 🎯</p>`
        : `<p data-q-feedback class="quiz-feedback is-bad mt-3 rounded-lg px-3 py-2.5 text-xs font-bold leading-relaxed sm:text-sm" role="status">وەڵامەکەت تەواو نییە، سەرەداوەکە دووبارە بپشکنەوە 🔍<span class="mt-1 block font-semibold text-emerald-200">وەڵامی دروست: ${escapeHtml(question.options[question.answer])}</span></p>`);
      const options = question.options.map((option, optionIndex) => {
        const classes = ['quiz-opt flex min-h-11 w-full items-start gap-3 rounded-xl border border-white/10 bg-ink-950/75 px-3 py-3 text-start text-xs leading-relaxed text-zinc-200 transition enabled:hover:border-emerald-400/45 enabled:active:scale-[0.99] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-emerald-400/70 sm:text-sm'];
        if (answeredQ && optionIndex === question.answer) classes.push('is-answer');
        if (answeredQ && optionIndex === pick && optionIndex !== question.answer) classes.push('is-picked-wrong');
        return `<button type="button" data-quiz-option data-q="${index}" data-i="${optionIndex}" ${answeredQ ? 'disabled' : ''}
          class="${classes.join(' ')}">
          <span class="grid h-7 w-7 shrink-0 place-items-center rounded-lg border border-white/10 bg-white/5 font-mono text-[11px] font-extrabold text-amber-200" dir="ltr">${QUIZ_LETTERS[optionIndex]}</span>
          <span>${escapeHtml(option)}</span>
        </button>`;
      }).join('');
      return `<article class="quiz-card rounded-xl border border-white/10 bg-zinc-900/70 p-3.5 sm:p-4 ${cardClass}" data-q-card="${index}">
        <p class="text-[11px] font-extrabold text-emerald-300">پرسیاری ${toKu(index + 1)} لە ${toKu(3)}</p>
        <h4 class="mt-1 text-sm font-bold leading-relaxed text-zinc-50 sm:text-base">${escapeHtml(question.prompt)}</h4>
        <div class="mt-3 grid gap-2">${options}</div>
        ${feedback}
      </article>`;
    }).join('');

    return `<section class="detective-quiz mt-6 rounded-2xl border border-emerald-500/25 bg-gradient-to-b from-zinc-900/90 via-ink-950 to-ink-950 p-4 shadow-2xl sm:mt-8 sm:p-6" data-quiz="${escapeHtml(c.id)}" aria-labelledby="quiz-title-${escapeHtml(c.id)}">
      <div class="flex flex-wrap items-start justify-between gap-3">
        <h3 id="quiz-title-${escapeHtml(c.id)}" class="max-w-xl text-base font-extrabold leading-snug text-zinc-50 sm:text-lg">تاقیکردنەوەی لێکۆڵەر: ئایا لە سەرەداوەکانی ئەم دۆسیەیە گەیشتی؟ 🕵️‍♂️🎯</h3>
        <span class="inline-flex min-h-9 items-center rounded-full border border-white/10 bg-white/5 px-3 py-1 text-xs font-bold text-emerald-200">وەڵامدراو: <span data-quiz-progress>${toKu(answered)} لە ${toKu(3)}</span></span>
      </div>
      <p class="mt-2 text-xs leading-relaxed text-zinc-400 sm:text-sm">هەر وەڵامێکی دروست ١٠ خاڵ زیاد دەکات. وەڵامی هەڵە سزا نییە و وەڵامی مێژوویی پیشان دەدرێت.</p>
      <div class="mt-4 space-y-3">${cards}</div>
      <div data-quiz-result class="mt-4 ${answered === 3 ? '' : 'hidden'}">${quizResultHTML(quiz, picks)}</div>
    </section>`;
  }

  function renderRankChrome() {
    const data = loadRank();
    const rank = rankFor(data.xp);
    const btn = $('#detective-rank-btn');
    const level = $('#detective-rank-level');
    const label = $('#detective-rank-label');
    const xp = $('#detective-rank-xp');
    const full = `${rank.level}: ${rank.name} ${rank.emoji}`;
    if (btn) {
      btn.dataset.rank = String(rank.id);
      btn.setAttribute('aria-label', `${full}، ${toKu(data.xp)} خاڵ`);
    }
    if (level) level.textContent = `${rank.level} ${rank.emoji}`;
    if (label) label.textContent = rank.name;
    if (xp) xp.textContent = `⭐ ${toKu(data.xp)} خاڵ`;
  }

  function renderRankPanel() {
    const host = $('#rank-modal-body');
    if (!host) return;
    const data = loadRank();
    const rank = rankFor(data.xp);
    const next = RANKS.find((item) => item.min > data.xp);
    const span = next ? next.min - rank.min : 1;
    const pct = next ? Math.max(0, Math.min(100, Math.round(((data.xp - rank.min) / span) * 100))) : 100;
    const nextLine = next
      ? `${toKu(next.min - data.xp)} خاڵ ماوە بۆ ${next.name} ${next.emoji}`
      : 'گەیشتوویتە بەرزترین پلەی ئەرشیڤ';
    host.innerHTML = `
      <div class="rounded-2xl border border-white/10 bg-ink-950/70 p-4">
        <p class="text-xs font-bold text-emerald-300">${rank.level}</p>
        <p class="mt-1 text-lg font-extrabold text-zinc-50">${rank.name} ${rank.emoji}</p>
        <p class="mt-1 text-sm font-bold text-amber-300">⭐ ${toKu(data.xp)} خاڵ</p>
        <div class="mt-3 h-2 overflow-hidden rounded-full bg-white/10" aria-hidden="true">
          <div class="h-full rounded-full bg-gradient-to-l from-emerald-400 to-amber-300" style="width:${pct}%"></div>
        </div>
        <p class="mt-2 text-xs leading-relaxed text-zinc-400">${nextLine}</p>
      </div>
      <div class="mt-3 grid gap-2">
        <div class="rank-stat"><span class="text-sm text-zinc-300">دۆسیەی پشکنراو</span><strong class="text-base text-zinc-50">${toKu(data.inspected.length)}</strong></div>
        <div class="rank-stat"><span class="text-sm text-zinc-300">تاقیکردنەوەی تەواوکراو</span><strong class="text-base text-zinc-50">${toKu(data.completed.length)}</strong></div>
        <div class="rank-stat"><span class="text-sm text-zinc-300">دۆسیەی سەرکەوتوو</span><strong class="text-base text-amber-200">${toKu(data.solved.length)}</strong></div>
      </div>
      <button type="button" id="rank-reset-btn" class="mt-4 inline-flex w-full items-center justify-center rounded-xl border border-blood-500/40 bg-blood-600/15 px-4 py-3 text-sm font-extrabold text-blood-200 transition hover:bg-blood-600/25 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-blood-400">دەستپێکردنەوە</button>`;
  }

  function syncModalLock() {
    const rankModal = $('#rank-modal');
    const locked = !!(modal && modal.open) || !!(rankModal && rankModal.open);
    document.body.classList.toggle('modal-open', locked);
  }

  function openRankModal() {
    const dlg = $('#rank-modal');
    if (!dlg) return;
    renderRankPanel();
    if (!dlg.open) dlg.showModal();
    syncModalLock();
  }

  function closeRankModal() {
    const dlg = $('#rank-modal');
    if (dlg && dlg.open) dlg.close();
    syncModalLock();
  }

  function markInspected(id) {
    if (!id) return;
    const data = loadRank();
    if (data.inspected.includes(id)) return;
    data.inspected.push(id);
    saveRank(data);
    if ($('#rank-modal')?.open) renderRankPanel();
  }

  function applySolvedTag(caseId) {
    $$('.case-card').forEach((card) => {
      if (card.dataset.case !== caseId || card.querySelector('[data-solved-tag]')) return;
      const title = card.querySelector('h3');
      if (title) title.insertAdjacentHTML('afterend', solvedTagHTML());
    });
  }

  function clearSolvedTags() {
    $$('[data-solved-tag]').forEach((el) => el.remove());
  }

  function playCue(kind) {
    try {
      const AC = window.AudioContext || window.webkitAudioContext;
      if (!AC) return;
      if (!audioCtx) audioCtx = new AC();
      if (audioCtx.state === 'suspended') audioCtx.resume();
      const now = audioCtx.currentTime;
      const notes = kind === 'ok' ? [523.25, 784] : (kind === 'up' ? [392, 523.25, 784] : [196, 146]);
      notes.forEach((freq, index) => {
        const osc = audioCtx.createOscillator();
        const gain = audioCtx.createGain();
        osc.type = kind === 'bad' ? 'sine' : 'triangle';
        osc.frequency.value = freq;
        const start = now + index * 0.08;
        gain.gain.setValueAtTime(0.0001, start);
        gain.gain.exponentialRampToValueAtTime(0.045, start + 0.02);
        gain.gain.exponentialRampToValueAtTime(0.0001, start + 0.18);
        osc.connect(gain);
        gain.connect(audioCtx.destination);
        osc.start(start);
        osc.stop(start + 0.2);
      });
    } catch (_) {}
  }

  function showLayer(el) {
    if (!el || typeof el.showPopover !== 'function') return;
    try { if (!el.matches(':popover-open')) el.showPopover(); } catch (_) {}
  }

  function hideLayer(el) {
    if (!el || typeof el.hidePopover !== 'function') return;
    try { if (el.matches(':popover-open')) el.hidePopover(); } catch (_) {}
  }

  function burstConfetti() {
    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    const layer = $('#confetti-layer');
    if (!layer) return;
    showLayer(layer);
    const colors = ['#fcd34d', '#34d399', '#e11d2e', '#fde68a', '#a7f3d0', '#fb7185'];
    for (let i = 0; i < 42; i++) {
      const bit = document.createElement('i');
      bit.className = 'confetti-bit';
      bit.style.left = `${Math.random() * 100}%`;
      bit.style.background = colors[i % colors.length];
      bit.style.animationDelay = `${Math.random() * 0.18}s`;
      bit.style.animationDuration = `${1.05 + Math.random() * 0.9}s`;
      layer.appendChild(bit);
      setTimeout(() => {
        bit.remove();
        if (!layer.childElementCount) hideLayer(layer);
      }, 2200);
    }
  }

  function hideRankCelebration() {
    const banner = $('#rank-up-banner');
    if (banner) banner.classList.remove('is-on');
    hideLayer(banner);
    const layer = $('#confetti-layer');
    if (layer) layer.replaceChildren();
    hideLayer(layer);
    clearTimeout(rankBannerTimer);
  }

  function showRankUp(rank) {
    const banner = $('#rank-up-banner');
    if (!banner) return;
    banner.textContent = `پیرۆزە! بەرزبوویتەوە بۆ ${rank.name} ${rank.emoji}`;
    showLayer(banner);
    requestAnimationFrame(() => banner.classList.add('is-on'));
    burstConfetti();
    playCue('up');
    const live = $('#detective-live');
    if (live) live.textContent = banner.textContent;
    clearTimeout(rankBannerTimer);
    rankBannerTimer = setTimeout(() => {
      banner.classList.remove('is-on');
      setTimeout(() => hideLayer(banner), 400);
    }, 4200);
  }

  function paintAnswer(card, question, pick, animate) {
    if (!card) return;
    const correct = pick === question.answer;
    card.classList.toggle('is-static', !animate);
    card.classList.add(correct ? 'is-correct' : 'is-wrong');
    $$('[data-quiz-option]', card).forEach((button) => {
      button.disabled = true;
      const optionIndex = Number(button.dataset.i);
      if (optionIndex === question.answer) button.classList.add('is-answer');
      if (optionIndex === pick && optionIndex !== question.answer) button.classList.add('is-picked-wrong');
    });
    let feedback = card.querySelector('[data-q-feedback]');
    if (!feedback) {
      feedback = document.createElement('p');
      feedback.dataset.qFeedback = '';
      feedback.setAttribute('role', 'status');
      feedback.className = 'quiz-feedback mt-3 rounded-lg px-3 py-2.5 text-xs font-bold leading-relaxed sm:text-sm';
      card.appendChild(feedback);
    }
    feedback.classList.remove('hidden', 'is-ok', 'is-bad');
    feedback.classList.add(correct ? 'is-ok' : 'is-bad');
    if (correct) {
      const bonus = animate ? `<span class="mt-1 block text-amber-200">+${toKu(10)} خاڵ</span>` : '';
      feedback.innerHTML = `وەڵامی دروستە! بەڵگەکە پشتڕاستکرایەوە 🎯${bonus}`;
    } else {
      feedback.innerHTML = `وەڵامەکەت تەواو نییە، سەرەداوەکە دووبارە بپشکنەوە 🔍<span class="mt-1 block font-semibold text-emerald-200">وەڵامی دروست: ${escapeHtml(question.options[question.answer])}</span>`;
    }
  }

  function refreshQuizResult(section, quiz, picks) {
    const answered = picks.filter((pick) => pick !== null).length;
    const progress = section.querySelector('[data-quiz-progress]');
    if (progress) progress.textContent = `${toKu(answered)} لە ${toKu(3)}`;
    const box = section.querySelector('[data-quiz-result]');
    if (!box) return;
    if (answered < 3) {
      box.classList.add('hidden');
      box.innerHTML = '';
      return;
    }
    box.classList.remove('hidden');
    box.innerHTML = quizResultHTML(quiz, picks);
  }

  function handleQuizAnswer(button) {
    const section = button.closest('[data-quiz]');
    const card = button.closest('[data-q-card]');
    if (!section || !card || button.disabled) return;
    const caseId = section.dataset.quiz;
    const qIndex = Number(button.dataset.q);
    const pick = Number(button.dataset.i);
    if (!caseId || Number.isNaN(qIndex) || Number.isNaN(pick)) return;
    const data = loadRank();
    const entry = data.answers[caseId];
    if (!entry || !validSnapshot(entry.snapshot)) return;
    entry.picks = normalizePicks(entry.picks);
    if (entry.picks[qIndex] !== null) return;
    const question = entry.snapshot[qIndex];
    const correct = pick === question.answer;
    const prevRank = rankFor(data.xp);
    entry.picks[qIndex] = pick;
    if (correct) data.xp += 10;
    const done = entry.picks.every((value) => value !== null);
    if (done && !data.completed.includes(caseId)) data.completed.push(caseId);
    const perfect = done && entry.picks.every((value, index) => value === entry.snapshot[index].answer);
    if (perfect && !data.solved.includes(caseId)) data.solved.push(caseId);
    saveRank(data);
    paintAnswer(card, question, pick, true);
    refreshQuizResult(section, entry.snapshot, entry.picks);
    renderRankChrome();
    if ($('#rank-modal')?.open) renderRankPanel();
    const live = $('#detective-live');
    if (correct) {
      playCue('ok');
      const rankBtn = $('#detective-rank-btn');
      if (rankBtn) {
        rankBtn.classList.remove('is-xp');
        void rankBtn.offsetWidth;
        rankBtn.classList.add('is-xp');
      }
      if (live) live.textContent = `وەڵامی دروستە. ${toKu(data.xp)} خاڵ`;
    } else {
      playCue('bad');
      if (live) live.textContent = 'وەڵامەکەت تەواو نییە';
    }
    const nextRank = rankFor(data.xp);
    if (nextRank.id > prevRank.id) {
      showRankUp(nextRank);
      const feedback = card.querySelector('[data-q-feedback]');
      if (feedback) {
        feedback.insertAdjacentHTML('beforeend', `<span class="mt-1 block text-amber-200">پیرۆزە! بەرزبوویتەوە بۆ ${escapeHtml(nextRank.name)} ${nextRank.emoji}</span>`);
      }
    }
    if (perfect) applySolvedTag(caseId);
  }

  function resetDetectiveProgress() {
    saveRank(defaultRankData());
    hideRankCelebration();
    clearSolvedTags();
    renderRankChrome();
    renderRankPanel();
    const live = $('#detective-live');
    if (live) live.textContent = 'پێشکەوتنی لێکۆڵەر سڕایەوە';
    const openId = modalBody && modal && modal.open ? modalBody.querySelector('[data-quiz]')?.dataset.quiz : '';
    if (openId) openCase(openId);
  }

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
        ${isCaseSolved(c.id) ? solvedTagHTML() : ''}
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
</div>` : ''}

        <div class="mt-6 sm:mt-7 text-sm sm:text-[17px] leading-relaxed sm:leading-loose text-zinc-300">${c.details || c.content || c.description || c.synopsis || ''}</div>

        ${quizSectionHTML(c)}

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

        <div class="mt-7 sm:mt-9 flex flex-col sm:flex-row flex-wrap gap-2.5 sm:gap-3 border-t border-white/10 pt-5 sm:pt-6">
          <a href="#tip" data-close-modal id="modal-tip-btn" class="btn-primary w-full sm:w-auto text-center">زانیاریت هەیە؟</a>
          <button type="button" data-close-modal id="modal-back-btn" class="btn-ghost w-full sm:w-auto">گەڕانەوە بۆ ئەرشیڤ</button>
          <button type="button" id="modal-story-card-btn" data-generate-story="${c.id}"
            class="inline-flex items-center justify-center gap-2 rounded-xl border border-pink-500/40 bg-gradient-to-r from-purple-950/70 via-pink-950/70 to-rose-950/70 hover:from-purple-900/90 hover:via-pink-900/90 hover:to-rose-900/90 px-4 py-3 sm:px-5 sm:py-3.5 text-xs sm:text-sm font-bold text-pink-200 hover:text-white transition duration-300 shadow-lg hover:shadow-pink-500/25 w-full sm:w-auto cursor-pointer focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-pink-400">
            <span class="text-base sm:text-lg">📱✨</span>
            <span>هاوبەشکردنی ستۆری</span>
          </button>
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

  /* ---------- Instagram & TikTok Story Card Generator (1080x1920 • 9:16) ---------- */
  function drawRoundRect(ctx, x, y, w, h, r) {
    if (typeof ctx.roundRect === 'function') {
      ctx.beginPath();
      ctx.roundRect(x, y, w, h, r);
      return;
    }
    const radius = Math.min(r, w / 2, h / 2);
    ctx.beginPath();
    ctx.moveTo(x + radius, y);
    ctx.lineTo(x + w - radius, y);
    ctx.quadraticCurveTo(x + w, y, x + w, y + radius);
    ctx.lineTo(x + w, y + h - radius);
    ctx.quadraticCurveTo(x + w, y + h, x + w - radius, y + h);
    ctx.lineTo(x + radius, y + h);
    ctx.quadraticCurveTo(x, y + h, x, y + h - radius);
    ctx.lineTo(x, y + radius);
    ctx.quadraticCurveTo(x, y, x + radius, y);
    ctx.closePath();
  }

  function wrapCanvasText(ctx, text, maxWidth, maxLines = 2) {
    if (!text) return [];
    const words = String(text).trim().split(/\s+/);
    const lines = [];
    let currentLine = '';

    for (let i = 0; i < words.length; i++) {
      const word = words[i];
      const testLine = currentLine ? `${currentLine} ${word}` : word;
      const metrics = ctx.measureText(testLine);
      if (metrics.width > maxWidth && currentLine) {
        lines.push(currentLine);
        currentLine = word;
        if (lines.length === maxLines) break;
      } else {
        currentLine = testLine;
      }
    }

    if (currentLine && lines.length < maxLines) {
      lines.push(currentLine);
    } else if (lines.length === maxLines && currentLine) {
      let lastLine = lines[lines.length - 1];
      while (ctx.measureText(lastLine + '...').width > maxWidth && lastLine.length > 3) {
        lastLine = lastLine.slice(0, -1).trim();
      }
      lines[lines.length - 1] = lastLine + '...';
    }

    return lines;
  }

  function loadStoryImage(src) {
    return new Promise((resolve) => {
      if (!src || typeof src !== 'string' || !src.trim() || src === 'null' || src === 'None') {
        return resolve(null);
      }
      const img = new Image();
      img.crossOrigin = 'anonymous';
      let done = false;
      const finish = (result) => {
        if (!done) {
          done = true;
          resolve(result);
        }
      };
      img.onload = () => finish(img);
      img.onerror = () => finish(null);
      setTimeout(() => finish(null), 3000);
      img.src = src;
    });
  }

  function renderStoryCard(canvas, c, img) {
    canvas.width = 1080;
    canvas.height = 1920;
    const ctx = canvas.getContext('2d');

    // 1. Base Dark & Misty Crimson Background
    ctx.fillStyle = '#060609';
    ctx.fillRect(0, 0, 1080, 1920);

    // Fog gradient in center-top
    const fog1 = ctx.createRadialGradient(540, 620, 80, 540, 620, 780);
    fog1.addColorStop(0, 'rgba(181, 18, 31, 0.42)');
    fog1.addColorStop(0.55, 'rgba(127, 13, 22, 0.22)');
    fog1.addColorStop(1, 'rgba(6, 6, 9, 0)');
    ctx.fillStyle = fog1;
    ctx.fillRect(0, 0, 1080, 1920);

    // Deep ember fog near bottom
    const fog2 = ctx.createRadialGradient(540, 1420, 60, 540, 1420, 650);
    fog2.addColorStop(0, 'rgba(154, 52, 18, 0.28)');
    fog2.addColorStop(0.7, 'rgba(127, 13, 22, 0.12)');
    fog2.addColorStop(1, 'rgba(6, 6, 9, 0)');
    ctx.fillStyle = fog2;
    ctx.fillRect(0, 0, 1080, 1920);

    // Cinematic vignette across full canvas
    const vignette = ctx.createRadialGradient(540, 960, 420, 540, 960, 1100);
    vignette.addColorStop(0, 'rgba(0, 0, 0, 0)');
    vignette.addColorStop(0.65, 'rgba(0, 0, 0, 0.45)');
    vignette.addColorStop(1, 'rgba(0, 0, 0, 0.90)');
    ctx.fillStyle = vignette;
    ctx.fillRect(0, 0, 1080, 1920);

    // Outer subtle border
    ctx.strokeStyle = 'rgba(255, 255, 255, 0.08)';
    ctx.lineWidth = 2;
    drawRoundRect(ctx, 42, 42, 996, 1836, 28);
    ctx.stroke();

    // Corner bracket accents (crimson neon)
    const cornerLen = 42;
    ctx.strokeStyle = '#e11d2e';
    ctx.lineWidth = 4;
    ctx.lineCap = 'round';
    // Top-left
    ctx.beginPath();
    ctx.moveTo(42, 42 + cornerLen);
    ctx.lineTo(42, 42);
    ctx.lineTo(42 + cornerLen, 42);
    ctx.stroke();
    // Top-right
    ctx.beginPath();
    ctx.moveTo(1038 - cornerLen, 42);
    ctx.lineTo(1038, 42);
    ctx.lineTo(1038, 42 + cornerLen);
    ctx.stroke();
    // Bottom-left
    ctx.beginPath();
    ctx.moveTo(42, 1878 - cornerLen);
    ctx.lineTo(42, 1878);
    ctx.lineTo(42 + cornerLen, 1878);
    ctx.stroke();
    // Bottom-right
    ctx.beginPath();
    ctx.moveTo(1038 - cornerLen, 1878);
    ctx.lineTo(1038, 1878);
    ctx.lineTo(1038, 1878 - cornerLen);
    ctx.stroke();

    // 2. Top Header & Official Title
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';

    ctx.fillStyle = '#ff8a90';
    ctx.font = '900 24px -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif';
    ctx.fillText('KURDISH MYSTERIES • UNSOLVED ARCHIVES', 540, 108);

    ctx.fillStyle = '#9ca3af';
    ctx.font = '700 20px "Segoe UI", "Noto Sans Arabic", Tahoma, sans-serif';
    ctx.fillText('ئەرشیڤی تاوان و نهێنییە چارەسەرنەکراوەکان', 540, 146);

    // Case Info Tag (Number & Location)
    const codeNum = c.code ? `#${c.code}` : `#${c.id}`;
    const locStr = c.location || 'کوردستان / جیهان';
    const tagStr = `دۆسیەی فەرمی ${codeNum}  •  ${locStr}`;

    ctx.font = '700 22px "Segoe UI", "Noto Sans Arabic", Tahoma, sans-serif';
    const tagW = Math.min(840, Math.max(380, ctx.measureText(tagStr).width + 64));
    const tagX = 540 - tagW / 2;
    const tagY = 184;
    const tagH = 50;

    ctx.fillStyle = 'rgba(225, 29, 46, 0.16)';
    drawRoundRect(ctx, tagX, tagY, tagW, tagH, 25);
    ctx.fill();

    ctx.strokeStyle = 'rgba(240, 82, 90, 0.5)';
    ctx.lineWidth = 1.5;
    drawRoundRect(ctx, tagX, tagY, tagW, tagH, 25);
    ctx.stroke();

    ctx.fillStyle = '#fecaca';
    ctx.fillText(tagStr, 540, tagY + 25);

    // 3. Center Main Image with Neon Glowing Frame
    const imgX = 80;
    const imgY = 270;
    const imgW = 920;
    const imgH = 750;
    const imgR = 30;

    // Glowing Neon Border
    ctx.save();
    ctx.shadowColor = 'rgba(225, 29, 46, 0.7)';
    ctx.shadowBlur = 35;
    ctx.strokeStyle = '#e11d2e';
    ctx.lineWidth = 3.5;
    drawRoundRect(ctx, imgX, imgY, imgW, imgH, imgR);
    ctx.stroke();
    ctx.restore();

    // Clip to rounded rect
    ctx.save();
    drawRoundRect(ctx, imgX, imgY, imgW, imgH, imgR);
    ctx.clip();

    if (img && img.width > 0 && img.height > 0) {
      const scale = Math.max(imgW / img.width, imgH / img.height);
      const sw = imgW / scale;
      const sh = imgH / scale;
      const sx = Math.max(0, (img.width - sw) / 2);
      const sy = Math.max(0, (img.height - sh) / 2);
      ctx.drawImage(img, sx, sy, sw, sh, imgX, imgY, imgW, imgH);
    } else {
      ctx.fillStyle = '#111116';
      ctx.fillRect(imgX, imgY, imgW, imgH);

      ctx.strokeStyle = 'rgba(255, 255, 255, 0.04)';
      ctx.lineWidth = 2;
      for (let x = imgX; x <= imgX + imgW; x += 40) {
        ctx.beginPath();
        ctx.moveTo(x, imgY);
        ctx.lineTo(x, imgY + imgH);
        ctx.stroke();
      }
      for (let y = imgY; y <= imgY + imgH; y += 40) {
        ctx.beginPath();
        ctx.moveTo(imgX, y);
        ctx.lineTo(imgX + imgW, y);
        ctx.stroke();
      }

      ctx.fillStyle = '#ff8a90';
      ctx.font = '900 48px -apple-system, sans-serif';
      ctx.fillText('UNSOLVED CASE FILE', 540, imgY + imgH / 2 - 25);

      ctx.fillStyle = '#9ca3af';
      ctx.font = '700 28px "Segoe UI", "Noto Sans Arabic", Tahoma, sans-serif';
      ctx.fillText('پەڕگەی نهێنی لێکۆڵینەوە', 540, imgY + imgH / 2 + 30);
    }

    // Smooth gradient fade at the bottom of the image
    const fadeGrad = ctx.createLinearGradient(0, imgY + imgH - 260, 0, imgY + imgH);
    fadeGrad.addColorStop(0, 'rgba(6, 6, 9, 0)');
    fadeGrad.addColorStop(0.7, 'rgba(6, 6, 9, 0.65)');
    fadeGrad.addColorStop(1, 'rgba(6, 6, 9, 0.98)');
    ctx.fillStyle = fadeGrad;
    ctx.fillRect(imgX, imgY + imgH - 260, imgW, 260);

    // Status Chip on image top-right
    const statusLabel = c.status || 'چارەسەرنەکراو';
    ctx.font = '700 20px "Segoe UI", "Noto Sans Arabic", Tahoma, sans-serif';
    const stW = ctx.measureText(statusLabel).width + 54;
    const stX = imgX + imgW - stW - 24;
    const stY = imgY + 24;
    ctx.fillStyle = 'rgba(7, 7, 10, 0.88)';
    drawRoundRect(ctx, stX, stY, stW, 42, 21);
    ctx.fill();
    ctx.strokeStyle = 'rgba(255, 255, 255, 0.15)';
    ctx.lineWidth = 1;
    drawRoundRect(ctx, stX, stY, stW, 42, 21);
    ctx.stroke();

    ctx.fillStyle = '#e11d2e';
    ctx.beginPath();
    ctx.arc(stX + stW - 22, stY + 21, 6, 0, Math.PI * 2);
    ctx.fill();

    ctx.fillStyle = '#f3f4f6';
    ctx.textAlign = 'right';
    ctx.fillText(statusLabel, stX + stW - 36, stY + 21);

    // Year Chip on image top-left
    if (c.year) {
      const yrStr = String(c.year);
      ctx.font = '800 20px -apple-system, monospace';
      const yrW = ctx.measureText(yrStr).width + 36;
      const yrX = imgX + 24;
      const yrY = imgY + 24;
      ctx.fillStyle = 'rgba(7, 7, 10, 0.88)';
      drawRoundRect(ctx, yrX, yrY, yrW, 42, 21);
      ctx.fill();
      ctx.strokeStyle = 'rgba(255, 255, 255, 0.15)';
      ctx.lineWidth = 1;
      drawRoundRect(ctx, yrX, yrY, yrW, 42, 21);
      ctx.stroke();

      ctx.fillStyle = '#f5b041';
      ctx.textAlign = 'center';
      ctx.fillText(yrStr, yrX + yrW / 2, yrY + 21);
    }

    ctx.restore(); // Restore image clip

    // 4. Category Tag
    ctx.textAlign = 'center';
    const catLabel = CATS[c.cat]?.label || 'تاوانی چارەسەرنەکراو';
    ctx.font = '800 24px "Segoe UI", "Noto Sans Arabic", Tahoma, sans-serif';
    ctx.fillStyle = '#f59e0b';
    ctx.fillText(`• ${catLabel} •`, 540, 1070);

    // 5. Large Bright Kurdish Title
    ctx.font = '900 52px "Segoe UI", "Noto Sans Arabic", Tahoma, sans-serif';
    const titleLines = wrapCanvasText(ctx, c.title, 900, 2);

    let currentY = 1130;
    ctx.save();
    ctx.shadowColor = 'rgba(0, 0, 0, 0.9)';
    ctx.shadowBlur = 16;
    ctx.fillStyle = '#ffffff';

    titleLines.forEach((tLine) => {
      ctx.fillText(tLine, 540, currentY);
      currentY += 68;
    });
    ctx.restore();

    if (c.en && typeof c.en === 'string') {
      ctx.font = '600 25px -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif';
      ctx.fillStyle = '#94a3b8';
      ctx.fillText(c.en, 540, currentY - 8);
      currentY += 46;
    } else {
      currentY += 12;
    }

    // 6. Intriguing 2-line Synopsis
    const cleanSynopsis = (c.synopsis || c.description || c.content || '')
      .replace(/<[^>]+>/g, '')
      .replace(/[\r\n]+/g, ' ')
      .trim();

    ctx.font = '400 30px "Segoe UI", "Noto Sans Arabic", Tahoma, sans-serif';
    const synLines = wrapCanvasText(ctx, cleanSynopsis, 880, 2);

    ctx.fillStyle = '#d1d5db';
    synLines.forEach((sLine, idx) => {
      ctx.fillText(sLine, 540, currentY + (idx * 48));
    });

    // Glowing divider line
    const divY = Math.max(currentY + (synLines.length * 48) + 35, 1590);
    const divGrad = ctx.createLinearGradient(160, divY, 920, divY);
    divGrad.addColorStop(0, 'rgba(225, 29, 46, 0)');
    divGrad.addColorStop(0.3, 'rgba(225, 29, 46, 0.6)');
    divGrad.addColorStop(0.5, 'rgba(245, 176, 65, 0.85)');
    divGrad.addColorStop(0.7, 'rgba(225, 29, 46, 0.6)');
    divGrad.addColorStop(1, 'rgba(225, 29, 46, 0)');
    ctx.fillStyle = divGrad;
    ctx.fillRect(160, divY, 760, 2);

    // Glowing center diamond on divider
    ctx.fillStyle = '#f5b041';
    ctx.beginPath();
    ctx.moveTo(540, divY - 6);
    ctx.lineTo(546, divY);
    ctx.lineTo(540, divY + 6);
    ctx.lineTo(534, divY);
    ctx.closePath();
    ctx.fill();

    // 7. Bottom Call-To-Action Banner
    const bannerX = 75;
    const bannerY = 1655;
    const bannerW = 930;
    const bannerH = 175;
    const bannerR = 26;

    ctx.fillStyle = 'rgba(14, 14, 20, 0.88)';
    drawRoundRect(ctx, bannerX, bannerY, bannerW, bannerH, bannerR);
    ctx.fill();

    ctx.strokeStyle = 'rgba(245, 158, 11, 0.45)';
    ctx.lineWidth = 2;
    drawRoundRect(ctx, bannerX, bannerY, bannerW, bannerH, bannerR);
    ctx.stroke();

    ctx.font = '700 24px "Segoe UI", "Noto Sans Arabic", Tahoma, sans-serif';
    ctx.fillStyle = '#f3f4f6';
    ctx.fillText('بۆ خوێندنەوە و گوێگرتن لە تەواوی چیرۆکەکە سەردانی ماڵپەڕ بکە: 🎧🔍', 540, bannerY + 56);

    ctx.font = '900 36px ui-monospace, "Cascadia Code", "SF Mono", monospace, sans-serif';
    ctx.fillStyle = '#fbbf24';
    ctx.fillText('kurdish-mysteries.vercel.app', 540, bannerY + 116);
  }

  async function generateAndShareStoryCard(caseId, btn) {
    const c = findCaseById(caseId);
    if (!c) return;

    const originalHTML = btn ? btn.innerHTML : '';
    if (btn) {
      btn.disabled = true;
      btn.innerHTML = '<span>⏳</span><span>خەریکی دروستکردن...</span>';
    }

    try {
      showToast('⏳ خەریکی ئامادەکردنی کارتی ستۆری... 📱✨');

      const canvas = document.createElement('canvas');
      canvas.width = 1080;
      canvas.height = 1920;

      const imgSrc = c.evidenceImage || c.img || c.suspect_image_url || '';
      const img = await loadStoryImage(imgSrc);

      renderStoryCard(canvas, c, img);

      let blob = null;
      try {
        blob = await new Promise((resolve, reject) => {
          canvas.toBlob((b) => {
            if (b) resolve(b);
            else reject(new Error('Canvas toBlob failed'));
          }, 'image/png', 0.95);
        });
      } catch (taintErr) {
        console.warn('Canvas tainted by cross-origin image, re-rendering with fallback card:', taintErr);
        renderStoryCard(canvas, c, null);
        blob = await new Promise((resolve, reject) => {
          canvas.toBlob((b) => {
            if (b) resolve(b);
            else reject(new Error('Canvas fallback failed'));
          }, 'image/png', 0.95);
        });
      }

      if (!blob) {
        throw new Error('Failed to generate image blob');
      }

      const fileName = `story_${c.id || 'case'}.png`;
      const file = new File([blob], fileName, { type: 'image/png' });
      let sharedSuccessfully = false;

      // Try Native Web Share API (Mobile Instagram / TikTok / System Share Sheet)
      if (navigator.canShare && navigator.canShare({ files: [file] })) {
        try {
          await navigator.share({
            files: [file],
            title: c.title,
            text: `دۆسیەی نهێنی: ${c.title}\nسەردانی ماڵپەڕ بکە: kurdish-mysteries.vercel.app`
          });
          sharedSuccessfully = true;
          showToast('✓ کارتی ستۆری بە سەرکەوتوویی هاوبەش کرا ✨');
        } catch (shareErr) {
          if (shareErr.name === 'AbortError') {
            return;
          }
          console.warn('Native share failed or dismissed, fallback to download:', shareErr);
        }
      }

      // Fallback to direct download
      if (!sharedSuccessfully) {
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = fileName;
        document.body.appendChild(a);
        a.click();
        setTimeout(() => {
          document.body.removeChild(a);
          URL.revokeObjectURL(url);
        }, 3000);
        showToast('✓ وێنەی ستۆری (PNG) بە سەرکەوتوویی دابەزی 📱✨');
      }
    } catch (err) {
      console.error('Story card generation error:', err);
      showToast('❌ کێشەیەک لە دروستکردنی کارتی ستۆری ڕوویدا');
    } finally {
      if (btn) {
        btn.disabled = false;
        btn.innerHTML = originalHTML;
      }
    }
  }

  /* ---------- Modal Controller ---------- */
  const modal = $('#case-modal');
  const modalBody = $('#modal-body');
  let prevActiveEl = null;

  function openCase(id) {
    const c = findCaseById(id);
    if (!c || !modal || !modalBody) return;
    prevActiveEl = document.activeElement;
    markInspected(c.id);
    modalBody.innerHTML = modalHTML(c);
    modalBody.scrollTop = 0;
    setupAudioCaptions(modalBody, c);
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
    syncModalLock();
    const activeAudios = modalBody ? modalBody.querySelectorAll('audio') : [];
    activeAudios.forEach((audio) => {
      audio.pause();
      audio.currentTime = 0;
    });
    if (prevActiveEl && typeof prevActiveEl.focus === 'function') {
      prevActiveEl.focus();
      prevActiveEl = null;
    }
  }

  if (modal) {
    modal.addEventListener('close', () => {
      syncModalLock();
      if (prevActiveEl && typeof prevActiveEl.focus === 'function') {
        prevActiveEl.focus();
        prevActiveEl = null;
      }
    });
    modal.addEventListener('cancel', () => { closeModal(); });
    modal.addEventListener('click', (e) => { if (e.target === modal) closeModal(); });
  }

  const rankModal = $('#rank-modal');
  if (rankModal) {
    rankModal.addEventListener('close', () => syncModalLock());
    rankModal.addEventListener('click', (e) => { if (e.target === rankModal) closeRankModal(); });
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
    const quizOpt = e.target.closest('[data-quiz-option]');
    if (quizOpt) {
      handleQuizAnswer(quizOpt);
      return;
    }
    if (e.target.closest('#detective-rank-btn')) {
      openRankModal();
      return;
    }
    if (e.target.closest('[data-close-rank]')) {
      closeRankModal();
      return;
    }
    const resetBtn = e.target.closest('#rank-reset-btn');
    if (resetBtn) {
      if (resetBtn.dataset.confirm !== 'yes') {
        resetBtn.dataset.confirm = 'yes';
        resetBtn.textContent = 'دڵنیایت؟ دووبارە دایگرە بۆ سڕینەوە';
        return;
      }
      resetDetectiveProgress();
      return;
    }
    const storyBtn = e.target.closest('[data-generate-story]');
    if (storyBtn && storyBtn.dataset.generateStory) {
      e.preventDefault();
      generateAndShareStoryCard(storyBtn.dataset.generateStory, storyBtn);
      return;
    }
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

    renderRankChrome();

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
