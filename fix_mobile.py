# -*- coding: utf-8 -*-
import re
import sys
import os

with open('index.html', 'r', encoding='utf-8') as f:
    orig = f.read()

# Extract CASES block exactly
cases_match = re.search(r'(\bconst\s+CASES\s*=\s*\[[\s\S]*?\];\s*)const ALL', orig)
if not cases_match:
    print("FATAL: Could not match CASES declaration block")
    sys.exit(1)

cases_block = cases_match.group(1).rstrip()
print(f"Extracted CASES block ({len(cases_block)} chars)")

# Extract FEATURED block exactly
featured_match = re.search(r'(\bconst\s+FEATURED\s*=\s*\{[\s\S]*?\n\s*\};\s*)const CASES', orig)
if not featured_match:
    print("FATAL: Could not match FEATURED declaration block")
    sys.exit(1)

featured_block = featured_match.group(1).rstrip()
print(f"Extracted FEATURED block ({len(featured_block)} chars)")

# Build the complete refactored index.html
refactored_html = f'''<!DOCTYPE html>
<html lang="ckb" dir="rtl" class="bg-ink-950">

<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <link rel="icon" type="image/png" href="images/logo.png" />
  <title>دۆسیە بێوەڵامەکان | Unsolved Archives — نهێنی و دۆسیە ساردەکان</title>
  <meta name="description"
    content="ئەرشیڤێکی تاریک و سەرنجڕاکێش بۆ گەورەترین نهێنییە چارەسەرنەکراوەکانی مێژوو: دی. بی. کوپەر، ڕێڕەوی دیاتلۆڤ، بکوژی زۆدیاک و زیاتر." />
  <meta name="theme-color" content="#07070a" />
  <meta property="og:title" content="دۆسیە بێوەڵامەکان | Unsolved Archives" />
  <meta property="og:description" content="نهێنی و دۆسیە ساردەکان کە کات نەیتوانی دایانبخات." />
  <meta property="og:image" content="images/db-cooper.jpg" />
  <meta property="og:type" content="website" />

  <!-- Tailwind CSS (Play CDN, v3) -->
  <script src="https://cdn.tailwindcss.com"></script>
  <script>
    tailwind.config = {{
      theme: {{
        extend: {{
          colors: {{
            ink: {{ 950: '#07070a', 900: '#0c0c10', 850: '#111116', 800: '#17171e', 700: '#23232c' }},
            blood: {{ 300: '#ff8a90', 400: '#f0525a', 500: '#e11d2e', 600: '#b5121f', 700: '#7f0d16' }},
            ember: {{ 200: '#fde3a7', 300: '#fcd34d', 400: '#f5b041', 500: '#e8962a' }},
          }},
          fontFamily: {{
            sans: ['"Segoe UI"', '"Noto Sans Arabic"', '"SF Arabic"', '"Geeza Pro"', 'Tahoma', 'system-ui', '-apple-system', 'sans-serif'],
            mono: ['ui-monospace', '"Cascadia Code"', '"SF Mono"', 'Consolas', 'monospace'],
          }},
        }},
      }},
    }};
  </script>

  <style type="text/tailwindcss">
    @layer base {{
      /* Root tokens & mobile performance initialization */
      :root {{
        color-scheme: dark;
        -webkit-text-size-adjust: 100%;
        -webkit-tap-highlight-color: transparent;
      }}
      /* Smooth scrolling + overscroll contain to prevent pull-to-refresh conflicts without locking scroll */
      html {{
        scroll-behavior: smooth;
        scroll-padding-top: 5.5rem;
        overscroll-behavior-y: contain;
        -webkit-overflow-scrolling: touch;
      }}
      /* Single scroll root: document grows naturally with min-h-[100dvh], no nested scroll lock */
      body {{
        @apply bg-ink-950 font-sans text-zinc-300 antialiased;
        min-height: 100dvh;
        overscroll-behavior-y: contain;
        -webkit-overflow-scrolling: touch;
        width: 100%;
        position: relative;
      }}
      ::selection {{ background: rgb(225 29 46 / .45); color: #fff; }}
      ::-webkit-scrollbar {{ width: 10px; }}
      ::-webkit-scrollbar-track {{ background: #07070a; }}
      ::-webkit-scrollbar-thumb {{ background: #23232c; border-radius: 10px; border: 2px solid #07070a; }}
      ::-webkit-scrollbar-thumb:hover {{ background: #7f0d16; }}
    }}

    @layer components {{
      .btn-primary {{
        @apply relative inline-flex items-center justify-center gap-2 sm:gap-2.5 overflow-hidden rounded-xl bg-blood-600 px-4 py-3 sm:px-6 sm:py-3.5 text-sm sm:text-base font-bold text-white transition duration-300 hover:-translate-y-0.5 hover:bg-blood-500 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-blood-400 focus-visible:ring-offset-2 focus-visible:ring-offset-ink-950;
        box-shadow: inset 0 1px 0 rgb(255 255 255 / .15), 0 12px 40px -12px rgb(225 29 46 / .8);
        touch-action: manipulation;
      }}
      .btn-primary::after {{
        content: ''; position: absolute; inset: 0;
        background: linear-gradient(100deg, transparent 30%, rgb(255 255 255 / .25) 50%, transparent 70%);
        transform: translateX(120%); transition: transform .8s ease;
      }}
      .btn-primary:hover::after {{ transform: translateX(-120%); }}

      .btn-ghost {{
        @apply inline-flex items-center justify-center gap-2 sm:gap-2.5 rounded-xl border border-white/10 bg-white/[0.03] px-4 py-3 sm:px-6 sm:py-3.5 text-sm sm:text-base font-semibold text-zinc-200 backdrop-blur transition duration-300 hover:border-ember-400/40 hover:bg-ember-400/[0.06] hover:text-ember-200 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ember-400/60;
        touch-action: manipulation;
      }}
      .badge {{
        @apply inline-flex items-center gap-1.5 sm:gap-2 rounded-full border border-white/10 bg-ink-900/70 px-3 py-1 sm:px-3.5 sm:py-1.5 text-xs sm:text-sm text-zinc-300 backdrop-blur-md;
      }}
      .nav-link {{
        @apply relative rounded-lg px-3 py-2 text-[15px] text-zinc-400 transition hover:text-zinc-100 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-blood-500/60;
        touch-action: manipulation;
      }}
      .nav-link::after {{
        content: ''; position: absolute; inset-inline: .75rem; bottom: .2rem; height: 1px;
        background: linear-gradient(90deg, transparent, #e11d2e, transparent);
        transform: scaleX(0); transition: transform .35s ease;
      }}
      .nav-link:hover::after, .nav-link[aria-current="page"]::after {{ transform: scaleX(1); }}
      .nav-link[aria-current="page"] {{ @apply text-zinc-100; }}

      .filter-btn {{
        @apply inline-flex items-center gap-1.5 sm:gap-2 whitespace-nowrap rounded-full border border-white/10 bg-ink-900/60 px-3.5 py-1.5 sm:px-4 sm:py-2 text-xs sm:text-sm font-semibold text-zinc-400 transition duration-300 hover:border-white/20 hover:text-zinc-100 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-blood-500/60;
        touch-action: manipulation;
      }}
      .filter-btn[aria-pressed="true"] {{
        @apply border-blood-500/50 bg-blood-600/15 text-white;
        box-shadow: 0 0 24px -6px rgb(225 29 46 / .6), inset 0 0 12px rgb(225 29 46 / .12);
      }}
      .filter-btn .count {{ @apply rounded-full bg-white/5 px-2 py-0.5 text-xs text-zinc-500 transition; }}
      .filter-btn[aria-pressed="true"] .count {{ @apply bg-blood-500/25 text-blood-300; }}

      .search-input {{
        @apply w-full rounded-xl border border-white/10 bg-ink-900/70 py-2.5 pe-12 ps-10 text-sm text-zinc-100 placeholder:text-zinc-500 transition focus:border-blood-500/50 focus:bg-ink-900 focus:outline-none focus:ring-4 focus:ring-blood-500/10;
        touch-action: manipulation;
      }}
    }}

    /* Global touch optimization: eliminates 300ms tap delay on mobile */
    button, a, input, select, textarea, [role="button"], .case-card {{
      touch-action: manipulation;
    }}

    /* ---------- Atmosphere ---------- */
    /* Mobile perf fix: inset: 0 avoids oversized 200% texture that exhausts mobile GPU memory */
    .grain::before {{
      content: ''; position: fixed; inset: 0; z-index: 70; pointer-events: none !important; opacity: .06;
      background-image: url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='220' height='220'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.85' numOctaves='3' stitchTiles='stitch'/></filter><rect width='100%' height='100%' filter='url(%23n)'/></svg>");
      animation: grain 7s steps(8) infinite;
      touch-action: none;
    }}
    @keyframes grain {{
      0%,100% {{ transform: translate(0,0) }} 20% {{ transform: translate(-3%,2%) }} 40% {{ transform: translate(2%,-3%) }}
      60% {{ transform: translate(-4%,-1%) }} 80% {{ transform: translate(3%,3%) }}
    }}
    .vignette {{ background: radial-gradient(ellipse at center, transparent 45%, rgb(0 0 0 / .65) 100%); }}

    .glow-red   {{ text-shadow: 0 0 22px rgb(225 29 46 / .55), 0 0 2px rgb(255 120 120 / .5); }}
    .glow-amber {{ text-shadow: 0 0 20px rgb(245 176 65 / .45); }}
    .flicker {{ animation: flicker 6s infinite; }}
    @keyframes flicker {{
      0%,19%,21%,23%,54%,56%,100% {{ opacity: 1 }}
      20%,22%,55% {{ opacity: .35 }}
    }}
    .pulse-dot {{ position: relative; }}
    .pulse-dot::after {{
      content: ''; position: absolute; inset: -4px; border-radius: 9999px; border: 1px solid currentColor;
      animation: ping 2s cubic-bezier(0,0,.2,1) infinite;
    }}
    @keyframes ping {{ 75%,100% {{ transform: scale(2.2); opacity: 0 }} }}

    .kenburns {{ animation: kenburns 30s ease-in-out infinite alternate; }}
    @keyframes kenburns {{ from {{ transform: scale(1.04) }} to {{ transform: scale(1.14) translateY(-1.5%) }} }}

    .rain {{
      position: absolute; inset: -25%; transform: rotate(10deg); opacity: .35; pointer-events: none;
      background-image:
        radial-gradient(1px 34px at 50% 50%, rgb(210 220 235 / .55), transparent),
        radial-gradient(1px 24px at 50% 50%, rgb(210 220 235 / .4), transparent),
        radial-gradient(1px 44px at 50% 50%, rgb(210 220 235 / .3), transparent);
      background-size: 97px 130px, 61px 170px, 139px 97px;
      background-position: 0 0, 23px 41px, 57px 13px;
      animation: rain .55s linear infinite;
    }}
    @keyframes rain {{
      to {{ background-position: 0 130px, 23px 211px, 57px 110px; }}
    }}

    .fade-up {{ animation: fadeUp .5s cubic-bezier(.2,.7,.2,1) backwards; animation-delay: var(--d, 0ms); }}
    @keyframes fadeUp {{ from {{ opacity: 0; transform: translateY(16px) }} to {{ opacity: 1; transform: none }} }}

    .reveal {{ opacity: 0; transform: translateY(24px); transition: opacity .8s ease, transform .8s cubic-bezier(.2,.7,.2,1); }}
    .reveal.is-visible {{ opacity: 1; transform: none; }}

    /* ---------- Case cards High-Perf Rendering Engine ---------- */
    /*
     * 1. content-visibility: auto + contain-intrinsic-size allows the browser to skip
     *    rendering off-screen cards entirely, reducing paint/layout cost of 10,000 cards to ~0ms.
     * 2. contain: content isolates DOM tree changes and reflows within each card.
     * 3. transform: translateZ(0) promotes cards to their own composite layers.
     */
    .case-card {{
      --mx: 50%;
      --my: 50%;
      content-visibility: auto;
      contain-intrinsic-size: auto 480px;
      contain: content;
      touch-action: manipulation;
      transform: translateZ(0);
    }}

    /* Mobile perf fix: spotlight masks & heavy blur filters are restricted to fine-pointer mice */
    @media (hover: hover) and (pointer: fine) {{
      .case-card::before {{
        content: ''; position: absolute; inset: 0; border-radius: inherit; padding: 1px; pointer-events: none; z-index: 3;
        background: radial-gradient(420px circle at var(--mx) var(--my), rgb(var(--accent) / .65), transparent 45%);
        -webkit-mask: linear-gradient(#000 0 0) content-box, linear-gradient(#000 0 0);
        -webkit-mask-composite: xor; mask-composite: exclude;
        opacity: 0; transition: opacity .35s ease;
      }}
      .case-card::after {{
        content: ''; position: absolute; inset: 0; border-radius: inherit; pointer-events: none; z-index: 2;
        background: radial-gradient(650px circle at var(--mx) var(--my), rgb(var(--accent) / .07), transparent 45%);
        opacity: 0; transition: opacity .35s ease;
      }}
      .case-card:hover::before, .case-card:hover::after,
      .case-card:focus-within::before, .case-card:focus-within::after {{ opacity: 1; }}
      .case-card:hover {{ box-shadow: 0 20px 40px -20px rgb(var(--accent) / .4); }}
    }}

    .chip-cat {{ color: rgb(var(--accent)); background: rgb(var(--accent) / .12); border: 1px solid rgb(var(--accent) / .3); }}
    .accent-text {{ color: rgb(var(--accent)); }}

    /* Evidence placeholder */
    .ph {{
      background:
        radial-gradient(120% 90% at 75% 15%, rgb(var(--accent) / .2), transparent 60%),
        radial-gradient(80% 80% at 10% 100%, rgb(var(--accent) / .08), transparent 60%),
        linear-gradient(160deg, #16161c, #0a0a0d);
    }}
    .ph-grid {{
      background-image: linear-gradient(rgb(255 255 255 / .04) 1px, transparent 1px), linear-gradient(90deg, rgb(255 255 255 / .04) 1px, transparent 1px);
      background-size: 26px 26px;
      -webkit-mask-image: radial-gradient(ellipse at center, #000 25%, transparent 75%);
              mask-image: radial-gradient(ellipse at center, #000 25%, transparent 75%);
    }}
    .ph-year {{ font-size: clamp(3.5rem, 8vw, 6rem); color: transparent; -webkit-text-stroke: 1px rgb(var(--accent) / .2); letter-spacing: -.02em; }}
    .ph-ring {{
      border: 1px solid rgb(var(--accent) / .4); color: rgb(var(--accent) / .9); background: rgb(var(--accent) / .08);
      box-shadow: 0 0 35px rgb(var(--accent) / .25); animation: breathe 3.2s ease-in-out infinite;
    }}
    @keyframes breathe {{ 50% {{ box-shadow: 0 0 60px rgb(var(--accent) / .45); transform: scale(1.05); }} }}
    .ph-corner {{ position: absolute; width: 16px; height: 16px; border-color: rgb(var(--accent) / .45); }}

    /* ---------- Modal ---------- */
    dialog[open] {{ animation: modalIn .35s cubic-bezier(.2,.8,.2,1); }}
    dialog[open]::backdrop {{ animation: fadeIn .25s ease; }}
    @keyframes modalIn {{ from {{ opacity: 0; transform: translateY(20px) scale(.98) }} to {{ opacity: 1; transform: none }} }}
    @keyframes fadeIn {{ from {{ opacity: 0 }} to {{ opacity: 1 }} }}
    .stamp {{
      border: 2px solid rgb(225 29 46 / .8); color: #ff6b73; transform: rotate(-8deg);
      box-shadow: 0 0 24px rgb(225 29 46 / .35), inset 0 0 14px rgb(225 29 46 / .25);
      background: rgb(7 7 10 / .75);
    }}

    @media (prefers-reduced-motion: reduce) {{
      *, *::before, *::after {{ animation-duration: .01ms !important; animation-iteration-count: 1 !important; transition-duration: .01ms !important; scroll-behavior: auto !important; }}
      .rain {{ display: none; }}
      .reveal {{ opacity: 1; transform: none; }}
      .fade-up {{ animation: none !important; opacity: 1 !important; transform: none !important; }}
    }}
  </style>
</head>

<body class="grain min-h-[100dvh]">
  <!-- Ambient background glow (optimized: pointer-events-none & touch-none to prevent touch interception) -->
  <div aria-hidden="true" class="pointer-events-none fixed inset-0 -z-10 select-none">
    <div class="absolute -top-48 start-1/4 h-[520px] w-[520px] rounded-full bg-blood-700/20 blur-[140px]"></div>
    <div class="absolute bottom-0 end-0 h-[420px] w-[420px] rounded-full bg-ember-500/[0.06] blur-[140px]"></div>
    <div class="vignette absolute inset-0"></div>
  </div>

  <!-- ================= HEADER ================= -->
  <header id="site-header" data-scrolled="false"
    class="fixed inset-x-0 top-0 z-50 border-b border-transparent transition-all duration-500 data-[scrolled=true]:border-white/5 data-[scrolled=true]:bg-ink-950/80 data-[scrolled=true]:backdrop-blur-xl">
    <div class="mx-auto flex h-20 max-w-7xl items-center gap-4 px-4 sm:px-6 lg:px-8">
      <!-- Brand -->
      <a href="#top" id="brand-link" class="group flex shrink-0 items-center gap-2.5 sm:gap-3"
        aria-label="دۆسیە بێوەڵامەکان — سەرەکی">
        <span
          class="relative grid h-10 w-10 sm:h-11 sm:w-11 place-items-center rounded-xl border border-blood-500/30 bg-blood-600/10 shadow-[0_0_30px_-5px_rgb(225_29_46/.6)] transition group-hover:border-blood-500/60 group-hover:shadow-[0_0_40px_-5px_rgb(225_29_46/.8)]">
          <img src="images/logo.png" alt="Logo" width="36" height="36"
            class="h-8 w-8 sm:h-9 sm:w-9 rounded-lg object-contain drop-shadow-[0_0_8px_rgba(225,29,46,0.6)]" />
        </span>
        <span class="leading-tight">
          <h1 class="text-base font-extrabold text-zinc-50 sm:text-xl">دۆسیە <span
              class="text-blood-500 glow-red">بێوەڵامەکان</span></h1>
          <span class="block font-mono text-[9px] sm:text-[10px] uppercase tracking-[0.3em] sm:tracking-[0.35em] text-zinc-500" dir="ltr">Unsolved
            Archives</span>
        </span>
      </a>

      <!-- Desktop nav -->
      <nav aria-label="ڕێڕەوی سەرەکی" class="mx-auto hidden items-center gap-1 lg:flex">
        <a href="#top" id="nav-home" class="nav-link" aria-current="page">سەرەکی</a>
        <a href="#cases" id="nav-archive" class="nav-link" data-nav-filter="all">ئەرشیڤ</a>
        <a href="#cases" id="nav-disappearances" class="nav-link" data-nav-filter="disappearance">ونبوونەکان</a>
        <a href="#cases" id="nav-crimes" class="nav-link" data-nav-filter="crime">تاوانەکان</a>
        <a href="#cases" id="nav-unexplained" class="nav-link" data-nav-filter="paranormal">نەزانراوەکان</a>
      </nav>

      <!-- Desktop search -->
      <div class="relative ms-auto hidden w-72 md:block lg:ms-0">
        <label for="search-desktop" class="sr-only">گەڕان لە دۆسیەکاندا</label>
        <svg class="pointer-events-none absolute start-3.5 top-1/2 h-4 w-4 -translate-y-1/2 text-zinc-500"
          viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"
          aria-hidden="true">
          <circle cx="11" cy="11" r="7" />
          <path d="m21 21-4.3-4.3" />
        </svg>
        <input id="search-desktop" type="search" autocomplete="off" class="search-input js-search"
          placeholder="گەڕان بە ناو، ساڵ یان شوێن..." />
        <kbd
          class="pointer-events-none absolute end-3 top-1/2 -translate-y-1/2 rounded-md border border-white/10 bg-white/5 px-1.5 py-0.5 font-mono text-[11px] text-zinc-500">/</kbd>
      </div>

      <!-- Mobile toggle -->
      <button id="menu-toggle" type="button" aria-expanded="false" aria-controls="mobile-menu"
        aria-label="کردنەوەی لیست"
        class="ms-auto grid h-10 w-10 sm:h-11 sm:w-11 place-items-center rounded-xl border border-white/10 bg-white/[0.03] text-zinc-300 transition hover:text-white md:ms-0 lg:hidden">
        <svg id="menu-icon-open" class="h-5 w-5" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"
          stroke-linecap="round" aria-hidden="true">
          <path d="M4 7h16M4 12h16M10 17h10" />
        </svg>
        <svg id="menu-icon-close" class="hidden h-5 w-5" viewBox="0 0 24 24" fill="none" stroke="currentColor"
          stroke-width="2" stroke-linecap="round" aria-hidden="true">
          <path d="M18 6 6 18M6 6l12 12" />
        </svg>
      </button>
    </div>

    <!-- Mobile menu -->
    <div id="mobile-menu" hidden class="border-t border-white/5 bg-ink-950/95 backdrop-blur-xl lg:hidden">
      <div class="mx-auto max-w-7xl space-y-4 px-4 py-5 sm:px-6 lg:px-8">
        <div class="relative md:hidden">
          <label for="search-mobile" class="sr-only">گەڕان لە دۆسیەکاندا</label>
          <svg class="pointer-events-none absolute start-3.5 top-1/2 h-4 w-4 -translate-y-1/2 text-zinc-500"
            viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"
            aria-hidden="true">
            <circle cx="11" cy="11" r="7" />
            <path d="m21 21-4.3-4.3" />
          </svg>
          <input id="search-mobile" type="search" autocomplete="off" class="search-input js-search"
            placeholder="گەڕان بە ناو، ساڵ یان شوێن..." />
        </div>
        <nav aria-label="ڕێڕەوی مۆبایل" class="grid grid-cols-2 gap-2">
          <a href="#top" id="m-nav-home"
            class="rounded-xl border border-white/5 bg-white/[0.02] px-4 py-3 text-zinc-200">سەرەکی</a>
          <a href="#cases" id="m-nav-archive" data-nav-filter="all"
            class="rounded-xl border border-white/5 bg-white/[0.02] px-4 py-3 text-zinc-200">ئەرشیڤ</a>
          <a href="#cases" id="m-nav-disappearances" data-nav-filter="disappearance"
            class="rounded-xl border border-white/5 bg-white/[0.02] px-4 py-3 text-zinc-200">ونبوونەکان</a>
          <a href="#cases" id="m-nav-crimes" data-nav-filter="crime"
            class="rounded-xl border border-white/5 bg-white/[0.02] px-4 py-3 text-zinc-200">تاوانەکان</a>
          <a href="#cases" id="m-nav-unexplained" data-nav-filter="paranormal"
            class="col-span-2 rounded-xl border border-white/5 bg-white/[0.02] px-4 py-3 text-zinc-200">سەرووسروشتی و
            نەزانراو</a>
        </nav>
      </div>
    </div>
  </header>

  <!-- Main Document Flow (Scroll Container is document root, overflow-x-hidden on wrapper prevents side-scroll) -->
  <main id="top" class="min-h-[100dvh] w-full overflow-x-hidden">
    <!-- ================= HERO ================= -->
    <section aria-labelledby="featured-title"
      class="relative isolate flex min-h-[90dvh] items-end overflow-hidden pb-12 pt-28 sm:min-h-[94dvh] sm:pb-16 sm:pt-32 lg:items-center lg:pb-20">
      <div aria-hidden="true" class="absolute inset-0 -z-10">
        <div class="kenburns absolute inset-0">
          <img src="images/db-cooper.jpg" alt="" fetchpriority="high" decoding="async" onerror="this.remove()"
            class="h-full w-full -scale-x-100 object-cover opacity-75" />
        </div>
        <div class="rain"></div>
        <div class="absolute inset-0 bg-gradient-to-l from-ink-950 via-ink-950/80 to-ink-950/5"></div>
        <div class="absolute inset-0 bg-gradient-to-t from-ink-950 via-ink-950/10 to-ink-950/70"></div>
        <div class="absolute -top-32 end-1/3 h-[420px] w-[420px] rounded-full bg-blood-600/15 blur-[120px]"></div>
      </div>

      <div class="mx-auto grid w-full max-w-7xl items-end gap-8 sm:gap-12 px-4 sm:px-6 lg:px-8 lg:grid-cols-12">
        <div class="lg:col-span-7">
          <div class="fade-up flex flex-wrap items-center gap-2 sm:gap-3" style="--d:80ms">
            <span
              class="inline-flex items-center gap-1.5 sm:gap-2 rounded-full border border-blood-500/30 bg-blood-600/10 px-2.5 py-1 sm:px-3 sm:py-1 text-xs sm:text-sm font-semibold text-blood-300">
              <span class="pulse-dot h-2 w-2 rounded-full bg-blood-500 text-blood-500"></span>
              دۆسیەی تایبەت
            </span>
            <span class="font-mono text-[10px] sm:text-[11px] uppercase tracking-[0.25em] sm:tracking-[0.3em] text-zinc-500" dir="ltr">Case #001 · FBI
              “NORJAK”</span>
          </div>

          <h2 id="featured-title"
            class="fade-up mt-3 text-3xl font-extrabold leading-[1.2] text-zinc-50 sm:mt-6 sm:text-6xl lg:text-7xl"
            style="--d:180ms">
            دی. بی. <span class="text-blood-500 glow-red">کوپەر</span>
          </h2>
          <p class="fade-up mt-2 text-base font-semibold text-ember-300/90 glow-amber sm:mt-3 sm:text-2xl"
            style="--d:260ms">پیاوێک کە لە ئاسماندا ون بوو</p>

          <p class="fade-up mt-3.5 max-w-2xl text-xs sm:text-lg leading-relaxed sm:leading-loose text-zinc-300 sm:mt-6"
            style="--d:340ms">
            ڕۆژی ٢٤ی نۆڤەمبەری ١٩٧١، پیاوێکی ئارام بە چاکەت و بۆینباخی ڕەشەوە نامەیەکی دایە دەستی خزمەتکارێکی فڕۆکە:
            <span class="font-semibold text-zinc-100">«بۆمبم لە جانتاکەمدایە.»</span>
            چەند کاتژمێر دواتر، بە ٢٠٠ هەزار دۆلارەوە، لە شەوێکی بارانیدا خۆی لە فڕۆکەکە هەڵدایە خوارەوە — و ئیتر هەرگیز
            نەبینرایەوە.
          </p>

          <ul class="fade-up mt-4 sm:mt-7 flex flex-wrap gap-2 sm:gap-2.5" style="--d:420ms"
            aria-label="زانیاریی دۆسیە">
            <li class="badge">
              <svg class="h-3.5 w-3.5 sm:h-4 sm:w-4 text-ember-400" viewBox="0 0 24 24" fill="none" stroke="currentColor"
                stroke-width="1.8" stroke-linecap="round" aria-hidden="true">
                <rect x="3" y="4" width="18" height="18" rx="2" />
                <path d="M16 2v4M8 2v4M3 10h18" />
              </svg>
              <span class="text-zinc-500">ڕێکەوت:</span> <time datetime="1971-11-24">٢٤ی نۆڤەمبەری ١٩٧١</time>
            </li>
            <li class="badge">
              <svg class="h-3.5 w-3.5 sm:h-4 sm:w-4 text-ember-400" viewBox="0 0 24 24" fill="none" stroke="currentColor"
                stroke-width="1.8" stroke-linecap="round" aria-hidden="true">
                <path d="M20 10c0 6-8 12-8 12s-8-6-8-12a8 8 0 0 1 16 0Z" />
                <circle cx="12" cy="10" r="3" />
              </svg>
              <span class="text-zinc-500">شوێن:</span> پۆرتلاند — سیاتڵ، ئەمریکا
            </li>
            <li class="badge border-blood-500/40 bg-blood-600/10 text-blood-300">
              <span class="pulse-dot h-2 w-2 rounded-full bg-blood-500 text-blood-500"></span>
              <span class="text-blood-300/70">دۆخ:</span> <strong class="font-bold">چارەسەرنەکراو</strong>
            </li>
          </ul>

          <div class="fade-up mt-6 sm:mt-9 flex flex-col sm:flex-row gap-2.5 sm:gap-3 w-full sm:w-auto" style="--d:500ms">
            <button id="read-investigation-btn" type="button" class="btn-primary group w-full sm:w-auto justify-center"
              data-open-case="cooper">
              خوێندنەوەی دۆسیە
              <svg class="h-4 w-4 sm:h-5 sm:w-5 transition-transform group-hover:-translate-x-1" viewBox="0 0 24 24"
                fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"
                aria-hidden="true">
                <path d="M19 12H5M12 19l-7-7 7-7" />
              </svg>
            </button>
            <a id="browse-archive-btn" href="#cases" class="btn-ghost w-full sm:w-auto justify-center">
              <svg class="h-4 w-4 sm:h-5 sm:w-5" viewBox="0 0 24 24" fill="none" stroke="currentColor"
                stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                <path
                  d="M4 20h16a2 2 0 0 0 2-2V8a2 2 0 0 0-2-2h-7.9a2 2 0 0 1-1.7-.9l-.8-1.2A2 2 0 0 0 7.9 3H4a2 2 0 0 0-2 2v13c0 1.1.9 2 2 2Z" />
              </svg>
              هەموو دۆسیەکان
            </a>
          </div>

          <dl
            class="fade-up mt-8 sm:mt-12 grid max-w-xl grid-cols-3 divide-x divide-x-reverse divide-white/10 border-t border-white/10 pt-5 sm:pt-6"
            style="--d:600ms">
            <div class="pe-2 sm:pe-4">
              <dt class="text-[11px] sm:text-sm text-zinc-500">پارەی داواکراو</dt>
              <dd class="mt-1 text-sm sm:text-2xl font-extrabold text-zinc-100">٢٠٠ هەزار <span
                  class="text-ember-400">$</span></dd>
            </div>
            <div class="px-2 sm:px-4">
              <dt class="text-[11px] sm:text-sm text-zinc-500">گوماناوی</dt>
              <dd class="mt-1 text-sm sm:text-2xl font-extrabold text-zinc-100">زیاتر لە ٨٠٠</dd>
            </div>
            <div class="ps-2 sm:ps-4">
              <dt class="text-[11px] sm:text-sm text-zinc-500">بێ وەڵام</dt>
              <dd class="mt-1 text-sm sm:text-2xl font-extrabold text-blood-400"><span id="years-since">٥٥</span> ساڵ
              </dd>
            </div>
          </dl>
        </div>

        <!-- Evidence log -->
        <aside aria-label="تۆماری ڕووداوەکانی فڕینی ٣٠٥"
          class="fade-up hidden self-end lg:col-span-4 lg:col-start-9 lg:block" style="--d:700ms">
          <div class="rounded-2xl border border-white/10 bg-ink-950/60 p-6 shadow-2xl backdrop-blur-md">
            <div class="flex items-center justify-between border-b border-white/10 pb-4">
              <p class="text-sm font-bold text-zinc-200">تۆماری فڕینی ٣٠٥</p>
              <span class="flicker font-mono text-[10px] tracking-[0.25em] text-blood-400" dir="ltr">● REC
                24.11.1971</span>
            </div>
            <ol class="relative mt-5 space-y-5 border-s border-white/10 ps-5">
              <li class="relative">
                <span class="absolute -start-[25px] top-1.5 h-2 w-2 rounded-full bg-zinc-500"></span>
                <time class="font-mono text-xs text-ember-300" dir="ltr">14:50</time>
                <p class="mt-0.5 text-sm text-zinc-300">فڕۆکەکە لە پۆرتلاندەوە هەستا</p>
              </li>
              <li class="relative">
                <span class="absolute -start-[25px] top-1.5 h-2 w-2 rounded-full bg-zinc-500"></span>
                <time class="font-mono text-xs text-ember-300" dir="ltr">~15:00</time>
                <p class="mt-0.5 text-sm text-zinc-300">نامەکە دەدرێتە دەست خزمەتکار: «بۆمبم پێیە»</p>
              </li>
              <li class="relative">
                <span class="absolute -start-[25px] top-1.5 h-2 w-2 rounded-full bg-ember-400"></span>
                <time class="font-mono text-xs text-ember-300" dir="ltr">17:39</time>
                <p class="mt-0.5 text-sm text-zinc-300">نیشتنەوە لە سیاتڵ — پارە و ٤ پەرەشووت</p>
              </li>
              <li class="relative">
                <span class="absolute -start-[25px] top-1.5 h-2 w-2 rounded-full bg-ember-400"></span>
                <time class="font-mono text-xs text-ember-300" dir="ltr">19:40</time>
                <p class="mt-0.5 text-sm text-zinc-300">هەستانەوە بەرەو مەکسیکۆ</p>
              </li>
              <li class="relative">
                <span
                  class="pulse-dot absolute -start-[25px] top-1.5 h-2 w-2 rounded-full bg-blood-500 text-blood-500"></span>
                <time class="font-mono text-xs text-blood-400" dir="ltr">20:13</time>
                <p class="mt-0.5 text-sm font-semibold text-zinc-100">دەرگای دواوە کرایەوە... بێدەنگی.</p>
              </li>
            </ol>
          </div>
        </aside>
      </div>
    </section>

    <!-- ================= CASE ARCHIVE ================= -->
    <section id="cases" aria-labelledby="cases-title" class="relative py-20 sm:py-28 w-full max-w-full overflow-x-hidden">
      <div class="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
        <div class="reveal flex flex-col gap-4 sm:gap-6 lg:flex-row lg:items-end lg:justify-between">
          <div class="max-w-2xl">
            <p class="font-mono text-[10px] sm:text-[11px] uppercase tracking-[0.3em] sm:tracking-[0.35em] text-blood-400" dir="ltr">Cold Case Archive</p>
            <h2 id="cases-title" class="mt-2.5 sm:mt-3 text-3xl font-extrabold text-zinc-50 sm:text-5xl">ئەرشیڤی دۆسیەکان</h2>
            <p class="mt-2.5 sm:mt-4 text-base sm:text-lg leading-relaxed text-zinc-400">دۆسیە کۆنەکان کە کات نەیتوانی دایانبخات. فلتەر بکە،
              بگەڕێ، و خۆت بڕیار بدە.</p>
          </div>
          <p id="result-count" class="text-sm text-zinc-500" aria-live="polite"></p>
        </div>

        <!-- Filters -->
        <div class="reveal mt-8 sm:mt-10" role="group" aria-label="فلتەری دۆسیەکان">
          <div class="flex flex-wrap gap-2 sm:gap-2.5">
            <button type="button" id="filter-all" class="filter-btn" data-filter="all" aria-pressed="true">
              هەموو دۆسیەکان <span class="count" data-count="all">٠</span>
            </button>
            <button type="button" id="filter-disappearance" class="filter-btn" data-filter="disappearance"
              aria-pressed="false">
              <svg class="h-3.5 w-3.5 sm:h-4 sm:w-4 text-ember-400" viewBox="0 0 24 24" fill="none" stroke="currentColor"
                stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                <circle cx="12" cy="12" r="10" />
                <path d="m16.2 7.8-2.1 6.3-6.3 2.1 2.1-6.3z" />
              </svg>
              ونبوونەکان <span class="count" data-count="disappearance">٠</span>
            </button>
            <button type="button" id="filter-crime" class="filter-btn" data-filter="crime" aria-pressed="false">
              <svg class="h-3.5 w-3.5 sm:h-4 sm:w-4 text-blood-400" viewBox="0 0 24 24" fill="none" stroke="currentColor"
                stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                <circle cx="12" cy="12" r="9" />
                <path d="M12 3v4M12 17v4M3 12h4M17 12h4" />
                <circle cx="12" cy="12" r="1.5" />
              </svg>
              تاوانە چارەسەرنەکراوەکان <span class="count" data-count="crime">٠</span>
            </button>
            <button type="button" id="filter-paranormal" class="filter-btn" data-filter="paranormal"
              aria-pressed="false">
              <svg class="h-3.5 w-3.5 sm:h-4 sm:w-4 text-sky-300" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"
                stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                <path d="M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7S2 12 2 12Z" />
                <circle cx="12" cy="12" r="3" />
              </svg>
              سەرووسروشتی و نەزانراو <span class="count" data-count="paranormal">٠</span>
            </button>
          </div>
        </div>

        <!-- Responsive Grid (Mobile: 1, Tablet: 2, Desktop: 3, Large: 4, min-w-0 prevents track expansion) -->
        <div id="case-grid"
          class="mt-6 grid grid-cols-1 gap-4 sm:mt-10 sm:grid-cols-2 sm:gap-6 lg:grid-cols-3 xl:grid-cols-4 w-full min-w-0"
          aria-live="polite">
          <noscript>
            <p class="text-zinc-400">بۆ بینینی دۆسیەکان تکایە JavaScript چالاک بکە.</p>
          </noscript>
        </div>

        <!-- Empty state -->
        <div id="empty-state" hidden
          class="mt-10 rounded-2xl border border-dashed border-white/10 bg-ink-900/40 px-6 py-16 text-center">
          <div
            class="mx-auto grid h-16 w-16 place-items-center rounded-full border border-blood-500/30 bg-blood-600/10 text-blood-400">
            <svg class="h-7 w-7" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"
              stroke-linecap="round" aria-hidden="true">
              <circle cx="11" cy="11" r="7" />
              <path d="m21 21-4.3-4.3M8.5 8.5l5 5M13.5 8.5l-5 5" />
            </svg>
          </div>
          <h3 class="mt-5 text-xl font-bold text-zinc-100">هیچ شوێنەوارێک نەدۆزرایەوە</h3>
          <p class="mx-auto mt-2 max-w-md text-zinc-400">هیچ دۆسیەیەک لەگەڵ «<span id="empty-query"
              class="text-zinc-200"></span>» ناگونجێت. وشەیەکی تر تاقی بکەرەوە.</p>
          <button id="reset-filters-btn" type="button" class="btn-ghost mt-6">پاککردنەوەی فلتەرەکان</button>
        </div>

        <!-- Load More Cases Button (Single source of truth pagination, theme-consistent dark styling) -->
        <div id="load-more-container" class="mt-10 sm:mt-14 flex flex-col items-center justify-center gap-3">
          <button id="load-more-btn" type="button" aria-controls="case-grid"
            class="group relative inline-flex items-center justify-center gap-2.5 rounded-xl border border-white/10 bg-ink-900/90 px-6 py-3.5 sm:px-8 sm:py-4 text-sm sm:text-base font-bold text-zinc-200 transition duration-300 hover:border-blood-500/50 hover:bg-ink-850 hover:text-white hover:shadow-[0_0_30px_-5px_rgb(225_29_46/.35)] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-blood-500 focus-visible:ring-offset-2 focus-visible:ring-offset-ink-950 disabled:cursor-not-allowed disabled:opacity-50">
            <svg data-spinner class="hidden h-4 w-4 sm:h-5 sm:w-5 animate-spin text-blood-400" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" aria-hidden="true">
              <circle cx="12" cy="12" r="10" stroke-opacity="0.25" stroke="currentColor" fill="none" />
              <path d="M12 2a10 10 0 0 1 10 10" stroke="currentColor" stroke-linecap="round" />
            </svg>
            <svg data-icon class="h-4 w-4 sm:h-5 sm:w-5 text-blood-400 transition-transform duration-300 group-hover:translate-y-0.5" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
              <path d="M12 5v14M19 12l-7 7-7-7"/>
            </svg>
            <span data-label>بارکردنی دۆسیەی زیاتر</span>
            <span data-badge class="rounded-full bg-white/5 px-2 py-0.5 font-mono text-xs text-zinc-400"></span>
          </button>
          <p id="pagination-status" class="font-mono text-xs text-zinc-500"></p>
        </div>

        <!-- Accessible Live Region for Screen Readers (Announces newly loaded cases) -->
        <div id="a11y-announcer" class="sr-only" aria-live="polite" aria-atomic="true"></div>
      </div>
    </section>

    <!-- ================= TIP / NEWSLETTER ================= -->
    <section id="tip" aria-labelledby="tip-title" class="pb-20 sm:pb-24">
      <div class="reveal mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
        <div
          class="relative isolate overflow-hidden rounded-3xl border border-white/10 bg-ink-900/70 px-5 py-10 sm:px-12 sm:py-16">
          <div aria-hidden="true"
            class="absolute -top-24 start-0 -z-10 h-72 w-72 rounded-full bg-blood-600/25 blur-[100px]"></div>
          <div aria-hidden="true"
            class="absolute -bottom-24 end-10 -z-10 h-72 w-72 rounded-full bg-ember-500/10 blur-[100px]"></div>
          <div class="grid items-center gap-8 sm:gap-10 lg:grid-cols-2">
            <div>
              <p class="font-mono text-[10px] sm:text-[11px] uppercase tracking-[0.3em] sm:tracking-[0.35em] text-ember-400" dir="ltr">Tip Line ·
                Confidential</p>
              <h2 id="tip-title" class="mt-2.5 sm:mt-3 text-2xl font-extrabold leading-snug text-zinc-50 sm:text-4xl">هەر نهێنییەک
                چاوەڕێی چاوێکی <span class="text-blood-500 glow-red">وردترە.</span></h2>
              <p class="mt-3 sm:mt-4 text-base sm:text-lg leading-relaxed text-zinc-400">نوێترین دۆسیە، بەڵگەی تازە و تیۆرییەکان ڕاستەوخۆ بۆ
                ئیمەیڵەکەت. بێ سپام — تەنها پرسیاری بێ وەڵام.</p>
            </div>
            <form id="tip-form" class="flex flex-col gap-3 sm:flex-row" novalidate>
              <label for="tip-email" class="sr-only">ئیمەیڵ</label>
              <input id="tip-email" type="email" dir="auto" required autocomplete="email" placeholder="ئیمەیڵەکەت"
                class="w-full flex-1 rounded-xl border border-white/10 bg-ink-950/70 px-4 py-3 sm:px-5 sm:py-3.5 text-zinc-100 placeholder:text-zinc-500 transition focus:border-blood-500/50 focus:outline-none focus:ring-4 focus:ring-blood-500/10" />
              <button id="tip-submit" type="submit" class="btn-primary w-full sm:w-auto">بەشداربوون</button>
            </form>
          </div>
        </div>
      </div>
    </section>
  </main>

  <!-- ================= FOOTER ================= -->
  <footer class="border-t border-white/5 py-8 sm:py-10">
    <div
      class="mx-auto flex max-w-7xl flex-col gap-6 px-4 text-sm text-zinc-500 sm:px-6 lg:px-8 md:flex-row md:items-center md:justify-between">
      <div>
        <p class="font-bold text-zinc-300">دۆسیە <span class="text-blood-500">بێوەڵامەکان</span></p>
        <p class="mt-1 max-w-md text-xs sm:text-sm leading-relaxed">ئەرشیڤێکی سەربەخۆ بۆ دۆسیە نهێنی و ساردەکانی مێژوو. هەموو زانیارییەکان
          بۆ مەبەستی ڕۆشنبیرییە.</p>
      </div>
      <nav aria-label="بەستەرەکانی خوارەوە" class="flex flex-wrap gap-x-5 gap-y-2 text-xs sm:text-sm">
        <a href="#top" id="footer-home" class="transition hover:text-zinc-200">سەرەکی</a>
        <a href="#cases" id="footer-archive" class="transition hover:text-zinc-200">ئەرشیڤ</a>
        <a href="#tip" id="footer-tip" class="transition hover:text-zinc-200">ناردنی زانیاری</a>
      </nav>
      <p class="text-xs sm:text-sm">© <span id="footer-year">٢٠٢٦</span> — <span dir="ltr" class="font-mono text-xs tracking-widest">UNSOLVED
          ARCHIVES</span></p>
    </div>
  </footer>

  <!-- ================= CASE MODAL ================= -->
  <dialog id="case-modal" aria-labelledby="modal-title"
    class="w-[min(56rem,calc(100vw-1.5rem))] max-h-[calc(100dvh-2rem)] rounded-2xl border border-white/10 bg-ink-900 p-0 text-zinc-300 shadow-2xl backdrop:bg-black/80 backdrop:backdrop-blur-sm m-auto">
    <div id="modal-body" class="max-h-[calc(100dvh-2rem)] overflow-y-auto overscroll-contain"></div>
  </dialog>

  <!-- Toast Notification -->
  <div id="toast" role="status" aria-live="polite"
    class="pointer-events-none fixed bottom-6 left-1/2 z-[80] -translate-x-1/2 translate-y-6 rounded-xl border border-white/10 bg-ink-850/95 px-5 py-3 text-sm text-zinc-100 opacity-0 shadow-2xl backdrop-blur transition duration-300">
  </div>

  <script>
    (() => {{
      'use strict';

      /* ---------- Helpers ---------- */
      const $ = (s, r = document) => r.querySelector(s);
      const $$ = (s, r = document) => [...r.querySelectorAll(s)];
      const KU_DIGITS = '٠١٢٣٤٥٦٧٨٩';
      const toKu = (v) => String(v).replace(/\\d/g, (d) => KU_DIGITS[d]);
      const norm = (s) => String(s).toLowerCase()
        .replace(/[٠-٩]/g, (d) => KU_DIGITS.indexOf(d))
        .replace(/[\\u064B-\\u0652\\u0640\\u200c]/g, '')
        .trim();
      const svg = (paths, cls = 'h-4 w-4') =>
        `<svg class="${{cls}}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${{paths}}</svg>`;

      const ICON = {{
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
      }};

      const CATS = {{
        disappearance: {{ label: 'ونبوون', rgb: '245 176 65', icon: ICON.compass }},
        crime: {{ label: 'تاوانی چارەسەرنەکراو', rgb: '240 82 90', icon: ICON.target }},
        paranormal: {{ label: 'سەرووسروشتی و نەزانراو', rgb: '125 211 252', icon: ICON.eye }},
      }};

      /* ---------- Data ---------- */
{featured_block}

{cases_block}

      const ALL = [FEATURED, ...CASES];
      const state = {{ filter: 'all', q: '' }};

      /* ---------- Helper to locate cases even if replaced/expanded at runtime ---------- */
      function findCaseById(id) {{
        if (FEATURED && FEATURED.id === id) return FEATURED;
        const source = (window.CASES && Array.isArray(window.CASES)) ? window.CASES : CASES;
        return source.find((x) => x.id === id);
      }}

      /* ---------- Templates ---------- */
      const placeholder = (c) => `
        <div class="ph absolute inset-0" aria-hidden="true">
          <div class="ph-grid absolute inset-0"></div>
          <span class="ph-year absolute inset-0 grid place-items-center font-mono font-black select-none" dir="ltr">${{c.yearEn}}</span>
          <div class="absolute inset-0 grid place-items-center">
            <span class="ph-ring grid h-16 w-16 place-items-center rounded-full">${{svg(CATS[c.cat]?.icon || ICON.target, 'h-7 w-7')}}</span>
          </div>
          <span class="ph-corner start-3 top-12 border-s border-t"></span>
          <span class="ph-corner end-3 top-12 border-e border-t"></span>
        </div>`;

      // Perf fix: explicit dimensions + loading="lazy" + decoding="async" ensures 0 layout shift (CLS ≈ 0)
      const media = (c, extra = '') => `
        ${{placeholder(c)}}
        ${{c.img ? `<img src="${{c.img}}" alt="${{c.title}}" loading="lazy" decoding="async" width="400" height="250" onerror="this.remove()"
            class="absolute inset-0 h-full w-full object-cover ${{c.flip ? '-scale-x-100' : ''}} ${{extra}}">` : ''}}`;

      /*
       * cardHTML(c, i)
       * Perf fixes:
       * - Stagger delay capped so appended chunks animate immediately without backlog.
       * - min-w-0 on grid child and text blocks guarantees 0 horizontal overflow on 360px screens.
       * - Badges use solid translucent backgrounds (no backdrop-filter) to prevent GPU rasterization churn.
       * - h-full flex flex-col with mt-auto keeps all cards equal height within their grid row.
       */
      const cardHTML = (c, i) => {{
        const cat = CATS[c.cat] || {{ rgb: '240 82 90', label: 'دۆسیە', icon: ICON.target }};
        const animDelay = (i % 12) * 35;
        return `
        <article class="case-card min-w-0 group relative flex flex-col h-full rounded-2xl border border-white/[0.08] bg-ink-900/90 transition duration-300 hover:-translate-y-1 w-full"
                 style="--accent:${{cat.rgb}}; --d:${{animDelay}}ms" data-case="${{c.id}}">
          <div class="relative aspect-[16/10] overflow-hidden bg-ink-950 rounded-t-2xl">
            ${{media(c, 'opacity-85 transition duration-500 group-hover:scale-105 group-hover:opacity-100')}}
            <div class="absolute inset-0 bg-gradient-to-t from-ink-900 via-ink-900/20 to-ink-900/30 pointer-events-none"></div>
            <span class="chip-cat absolute start-3 top-3 z-[1] inline-flex items-center gap-1.5 rounded-full px-2.5 py-1 text-xs font-semibold bg-ink-950/90 border border-white/10">
              ${{svg(cat.icon, 'h-3.5 w-3.5')}} ${{cat.label}}
            </span>
            <span class="absolute end-3 top-3.5 z-[1] font-mono text-[10px] tracking-[0.25em] text-zinc-400" dir="ltr">CASE-${{c.code}}</span>
            <span class="absolute bottom-3 start-3 z-[1] inline-flex items-center gap-1.5 rounded-lg border border-white/10 bg-ink-950/90 px-2.5 py-1 text-xs font-semibold text-zinc-200">
              ${{svg(ICON.clock, 'h-3.5 w-3.5 accent-text')}} ${{c.year}}
            </span>
          </div>

          <div class="relative z-[4] flex flex-1 flex-col p-4 sm:p-5 min-w-0">
            <h3 class="text-base sm:text-lg font-bold text-zinc-50 truncate">${{c.title}}</h3>
            <p class="mt-0.5 text-xs text-zinc-500 truncate"><bdi>${{c.en}}</bdi></p>
            <p class="mt-2.5 sm:mt-3 line-clamp-3 text-xs sm:text-sm leading-relaxed text-zinc-400 break-words">${{c.synopsis}}</p>
            <p class="mb-4 sm:mb-5 mt-3 sm:mt-4 flex items-center gap-1.5 text-xs sm:text-sm text-zinc-500 truncate">${{svg(ICON.pin, 'h-4 w-4 shrink-0')}} ${{c.location}}</p>

            <div class="mt-auto flex items-center justify-between gap-3 border-t border-white/5 pt-3 sm:pt-4">
              <span class="inline-flex items-center gap-1.5 sm:gap-2 text-xs text-zinc-500 shrink-0">
                <span class="h-1.5 w-1.5 rounded-full bg-blood-500 shadow-[0_0_8px_#e11d2e]"></span>${{c.status}}
              </span>
              <button type="button" id="explore-${{c.id}}" data-open-case="${{c.id}}"
                class="group/btn inline-flex items-center gap-1.5 sm:gap-2 rounded-lg px-2.5 py-1.5 sm:px-3 sm:py-2 text-xs sm:text-sm font-bold accent-text transition hover:bg-white/5 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-white/20 shrink-0">
                پشکنینی دۆسیە
                ${{svg(ICON.arrow, 'h-3.5 w-3.5 sm:h-4 sm:w-4 transition-transform group-hover/btn:-translate-x-1')}}
              </button>
            </div>
          </div>
        </article>`;
      }};

      const modalHTML = (c) => {{
        const cat = CATS[c.cat] || {{ rgb: '240 82 90', label: 'دۆسیە', icon: ICON.target }};
        return `
        <div style="--accent:${{cat.rgb}}">
          <div class="relative h-48 overflow-hidden bg-ink-950 sm:h-72">
            ${{media(c)}}
            <div class="absolute inset-0 bg-gradient-to-t from-ink-900 via-ink-900/40 to-transparent"></div>
            <button type="button" data-close-modal id="modal-close-btn" aria-label="داخستن"
              class="absolute end-3 top-3 sm:end-4 sm:top-4 z-[2] grid h-9 w-9 sm:h-10 sm:w-10 place-items-center rounded-full border border-white/10 bg-ink-950/70 text-zinc-300 backdrop-blur transition hover:border-blood-500/50 hover:text-white">
              ${{svg(ICON.close, 'h-4 w-4 sm:h-5 sm:w-5')}}
            </button>
            <div class="stamp absolute start-4 top-4 sm:start-6 sm:top-6 z-[2] rounded-md px-2.5 py-0.5 sm:px-3 sm:py-1 text-sm sm:text-lg font-extrabold">${{c.status}}</div>
          </div>

          <div class="relative -mt-10 sm:-mt-14 px-4 pb-6 sm:px-10 sm:pb-8">
            <div class="flex flex-wrap items-center gap-2 sm:gap-3">
              <span class="chip-cat inline-flex items-center gap-1.5 rounded-full px-2.5 py-1 sm:px-3 sm:py-1 text-xs font-semibold">${{svg(cat.icon, 'h-3.5 w-3.5')}} ${{cat.label}}</span>
              <span class="font-mono text-[10px] tracking-[0.25em] sm:tracking-[0.3em] text-zinc-500" dir="ltr">CASE FILE #${{c.code}}</span>
            </div>
            <h2 id="modal-title" class="mt-2.5 sm:mt-3 text-2xl font-extrabold text-zinc-50 sm:text-4xl">${{c.title}}</h2>
            <p class="mt-1 text-xs sm:text-sm text-zinc-500"><bdi>${{c.en}}</bdi></p>

            <ul class="mt-4 sm:mt-5 flex flex-wrap gap-2">
              <li class="badge">${{svg(ICON.calendar, 'h-3.5 w-3.5 sm:h-4 sm:w-4 accent-text')}}<span class="text-zinc-500">ڕێکەوت:</span> ${{c.date}}</li>
              <li class="badge">${{svg(ICON.pin, 'h-3.5 w-3.5 sm:h-4 sm:w-4 accent-text')}}<span class="text-zinc-500">شوێن:</span> ${{c.location}}</li>
              <li class="badge border-blood-500/40 bg-blood-600/10 text-blood-300"><span class="h-2 w-2 rounded-full bg-blood-500"></span><span class="text-blood-300/70">دۆخ:</span> ${{c.status}}</li>
            </ul>

            <div class="mt-6 sm:mt-7 text-sm sm:text-[17px] leading-relaxed sm:leading-loose text-zinc-300">${{c.details}}</div>

            ${{c.evidenceImage ? `
            <!-- Evidence / Police Sketch Section -->
            <section class="mt-6 sm:mt-8 rounded-2xl border border-blood-700/40 bg-gradient-to-b from-blood-950/20 via-ink-950/70 to-ink-950/90 p-4 sm:p-6 shadow-2xl relative overflow-hidden backdrop-blur-sm">
              <div class="absolute -end-8 -top-8 h-28 w-28 rounded-full bg-blood-600/10 blur-xl pointer-events-none"></div>

              <div class="flex flex-wrap items-center justify-between gap-2.5 border-b border-white/10 pb-3 mb-4 sm:mb-5">
                <div class="flex items-center gap-2">
                  <span class="flex h-2.5 w-2.5 rounded-full bg-blood-500 shadow-[0_0_8px_#e11d2e]"></span>
                  <h3 class="text-xs sm:text-base font-extrabold text-zinc-100 flex items-center gap-1.5 sm:gap-2">
                    ${{svg(ICON.target, 'h-4 w-4 text-blood-400')}}
                    وێنەی گومانلێکراو / بەڵگەی پۆلیس
                  </h3>
                </div>
                <span class="font-mono text-[9px] sm:text-[10px] tracking-[0.2em] sm:tracking-[0.25em] text-blood-400 uppercase px-2 py-0.5 rounded border border-blood-500/30 bg-blood-950/60" dir="ltr">
                  EVIDENCE FILE • #${{c.code}}
                </span>
              </div>

              <div class="flex flex-col sm:flex-row items-center justify-center gap-4 sm:gap-6">
                <!-- Evidence Photo Card -->
                <div class="relative group shrink-0 w-full sm:w-auto">
                  <div class="relative w-44 sm:w-52 mx-auto rounded-lg border-2 border-red-900 bg-ink-950 p-2 shadow-xl transition duration-300 group-hover:border-blood-500/70">
                    <img src="${{c.evidenceImage}}" alt="وێنەی گومانلێکراو / بەڵگەی پۆلیس - ${{c.title}}" loading="lazy" decoding="async"
                         class="w-full h-auto max-h-64 sm:max-h-72 object-contain mx-auto rounded border border-white/10 shadow-inner bg-black/60 transition duration-500 group-hover:scale-[1.02]" />
                    <div class="mt-2 text-center">
                      <span class="inline-block font-mono text-[9px] tracking-[0.2em] text-zinc-400 uppercase bg-ink-900/90 px-2 py-0.5 rounded border border-white/5" dir="ltr">
                        EXHIBIT-${{c.code}}-A
                      </span>
                    </div>
                  </div>
                </div>

                <!-- Evidence Note / Metadata -->
                <div class="text-center sm:text-start flex-1 max-w-full sm:max-w-sm">
                  <div class="inline-flex items-center gap-1.5 text-xs font-bold text-amber-300/90 mb-1.5">
                    ${{svg(ICON.file, 'h-3.5 w-3.5 text-amber-400')}} دۆسیەی لێکۆڵینەوەی فەرمی
                  </div>
                  <p class="text-xs sm:text-sm text-zinc-400 leading-relaxed">
                    وێنەی گومانلێکراو یان بەڵگەنامەی تۆمارکراو لە دۆسیەی لێکۆڵینەوەی پۆلیس و دەزگا هەواڵگرییەکان دەربارەی <strong class="text-zinc-200">${{c.title}}</strong>.
                  </p>
                  <div class="mt-3 flex flex-wrap justify-center sm:justify-start items-center gap-2 font-mono text-[10px] text-zinc-500" dir="ltr">
                    <span class="rounded bg-white/5 px-2 py-0.5">STATUS: LOGGED</span>
                    <span class="rounded bg-white/5 px-2 py-0.5">FORENSIC ARCHIVE</span>
                  </div>
                </div>
              </div>
            </section>` : ''}}

            ${{c.poll ? `
            <!-- Poll Section -->
            <section data-poll class="mt-6 sm:mt-8 rounded-2xl border border-ember-400/20 bg-ink-950/70 p-4 shadow-xl sm:p-6" aria-labelledby="poll-q-${{c.id}}">
              <div class="flex items-center gap-2 font-mono text-[10px] tracking-[0.3em] text-zinc-500" dir="ltr">
                <span class="pulse-dot h-2 w-2 rounded-full bg-ember-400 text-ember-400"></span> PUBLIC POLL
              </div>
              <h3 id="poll-q-${{c.id}}" class="mt-2.5 sm:mt-3 flex items-start gap-2 text-base sm:text-xl font-extrabold leading-snug text-ember-300">
                ${{svg(ICON.bulb, 'mt-0.5 sm:mt-1 h-4 w-4 sm:h-5 sm:w-5 shrink-0 text-blood-400')}}
                <span>${{c.poll.question}}</span>
              </h3>

              <div class="mt-3.5 sm:mt-4 space-y-2 sm:space-y-2.5" role="group" aria-labelledby="poll-q-${{c.id}}">
                ${{c.poll.options.map((o) => `
                <button type="button" data-vote aria-pressed="false"
                  class="relative block w-full overflow-hidden rounded-xl border border-white/10 bg-ink-900/70 px-3.5 py-3 sm:px-4 sm:py-3.5 text-start text-xs sm:text-base text-zinc-200 transition duration-300 enabled:hover:border-blood-500/50 enabled:hover:bg-red-900/60 enabled:active:scale-[0.99] disabled:cursor-default focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ember-400/60">
                  <span data-bar class="absolute inset-y-0 start-0 transition-[width] duration-1000 ease-out" style="width:0%" aria-hidden="true"></span>
                  <span class="relative z-[1] flex items-center justify-between gap-2.5 sm:gap-3">
                    <span class="flex min-w-0 items-center gap-2.5 sm:gap-3">
                      <span data-dot class="h-3.5 w-3.5 sm:h-4 sm:w-4 shrink-0 rounded-full border-2 border-zinc-500 transition" aria-hidden="true"></span>
                      <span class="leading-relaxed">${{o}}</span>
                    </span>
                    <span data-pct class="hidden shrink-0 text-xs sm:text-sm font-extrabold text-ember-300"></span>
                  </span>
                </button>`).join('')}}
              </div>

              <p data-poll-msg role="status" aria-live="polite"
                class="hidden mt-3 sm:mt-4 items-center gap-2 rounded-lg border border-ember-400/20 bg-ember-400/[0.06] px-3.5 py-2.5 sm:px-4 sm:py-3 text-xs sm:text-sm text-ember-200">
                ✓ سوپاس بۆ دەنگدانەکەت، ڕای تۆ تۆمار کرا.
              </p>
            </section>` : ''}}

            <div class="mt-7 sm:mt-9 grid gap-4 sm:gap-5 md:grid-cols-2">
              <section class="rounded-xl border border-white/[0.07] bg-ink-950/50 p-4 sm:p-5">
                <h3 class="flex items-center gap-2 font-bold text-zinc-100">${{svg(ICON.file, 'h-4 w-4 sm:h-5 sm:w-5 accent-text')}} خاڵە سەرەکییەکان</h3>
                <ol class="mt-3.5 sm:mt-4 space-y-2.5 sm:space-y-3">
                  ${{c.facts.map((f, i) => `
                    <li class="flex gap-2.5 sm:gap-3 text-xs sm:text-sm leading-relaxed text-zinc-400">
                      <span class="chip-cat grid h-5 w-5 sm:h-6 sm:w-6 shrink-0 place-items-center rounded-md text-[11px] sm:text-xs font-bold">${{toKu(i + 1)}}</span>
                      <span>${{f}}</span>
                    </li>`).join('')}}
                </ol>
              </section>
              <section class="rounded-xl border border-white/[0.07] bg-ink-950/50 p-4 sm:p-5">
                <h3 class="flex items-center gap-2 font-bold text-zinc-100">${{svg(ICON.bulb, 'h-4 w-4 sm:h-5 sm:w-5 text-ember-400')}} تیۆرییە باوەکان</h3>
                <ul class="mt-3.5 sm:mt-4 space-y-2.5 sm:space-y-3">
                  ${{c.theories.map((t) => `
                    <li class="rounded-lg border border-white/5 bg-white/[0.02] px-3.5 py-2.5 sm:px-4 sm:py-3 text-xs sm:text-sm leading-relaxed text-zinc-300">${{t}}</li>`).join('')}}
                </ul>
              </section>
            </div>

            <div class="mt-7 sm:mt-9 flex flex-col sm:flex-row gap-2.5 sm:gap-3 border-t border-white/10 pt-5 sm:pt-6">
              <a href="#tip" data-close-modal id="modal-tip-btn" class="btn-primary w-full sm:w-auto text-center">زانیاریت هەیە؟</a>
              <button type="button" data-close-modal id="modal-back-btn" class="btn-ghost w-full sm:w-auto">گەڕانەوە بۆ ئەرشیڤ</button>
            </div>
          </div>
        </div>`;
      }};

      /* ---------- Core Performance & Incremental Pagination Engine ---------- */
      const PAGE_SIZE = 12;
      let renderedCount = 0; // Single source of truth for rendered DOM card count
      let isLoading = false;  // Re-entrancy guard against rapid tap race conditions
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

      // Matching filter function
      const matches = (c, q) =>
        !q || norm([c.title, c.en, c.synopsis, c.location, c.year, c.yearEn, c.date, CATS[c.cat]?.label || ''].join(' ')).includes(q);

      // Computes active filtered cases
      function getFilteredCases() {{
        const q = norm(state.q);
        const source = (window.CASES && Array.isArray(window.CASES)) ? window.CASES : CASES;
        return source.filter((c) => (state.filter === 'all' || c.cat === state.filter) && matches(c, q));
      }}

      /**
       * renderChunk(start, size)
       * Renders a contiguous chunk of cases into the DOM.
       * Performance fix: Batches all HTML into a single insertAdjacentHTML call,
       * guaranteeing exactly ONE reflow/layout per chunk rather than per card.
       */
      function renderChunk(start, size) {{
        const chunk = currentFilteredList.slice(start, start + size);
        if (chunk.length === 0) return 0;

        const html = chunk.map((c, idx) => cardHTML(c, start + idx)).join('');
        grid.insertAdjacentHTML('beforeend', html);

        renderedCount += chunk.length;
        return chunk.length;
      }}

      /**
       * setButtonLoading(loading)
       * Toggles button loading visual indicators and disabled state.
       */
      function setButtonLoading(loading) {{
        if (!loadBtn) return;
        loadBtn.disabled = loading;
        if (loading) {{
          spinner.classList.remove('hidden');
          icon.classList.add('hidden');
          label.textContent = 'تکایە چاوەڕوان بە...';
        }} else {{
          spinner.classList.add('hidden');
          icon.classList.remove('hidden');
          label.textContent = 'بارکردنی دۆسیەی زیاتر';
        }}
      }}

      /**
       * updatePaginationUI()
       * Synchronizes button visibility, remaining badge, and disabled states.
       * Handles edge cases: CASES.length === 0, <= 12, or exhausted list.
       */
      function updatePaginationUI() {{
        const total = currentFilteredList.length;
        const remaining = Math.max(0, total - renderedCount);

        if (total === 0 || total <= PAGE_SIZE) {{
          // Under or equal to page size: no pagination button needed
          loadMoreContainer.classList.add('hidden');
        }} else if (renderedCount >= total) {{
          // All cases loaded: show disabled completion indicator
          loadMoreContainer.classList.remove('hidden');
          loadBtn.disabled = true;
          icon.classList.add('hidden');
          spinner.classList.add('hidden');
          label.textContent = 'هەموو دۆسیەکان بارکران';
          badge.textContent = `✓ ${{toKu(total)}}`;
        }} else {{
          // More items available
          loadMoreContainer.classList.remove('hidden');
          loadBtn.disabled = false;
          icon.classList.remove('hidden');
          spinner.classList.add('hidden');
          label.textContent = 'بارکردنی دۆسیەی زیاتر';
          badge.textContent = `${{toKu(remaining)}} مابووە`;
        }}

        if (paginationStatus) {{
          paginationStatus.textContent = total > 0 ? `پیشاندانی ${{toKu(renderedCount)}} لە ${{toKu(total)}} دۆسیە` : '';
        }}
      }}

      /**
       * updateResultCount()
       * Updates the header count indicator.
       */
      function updateResultCount() {{
        const total = currentFilteredList.length;
        countEl.textContent = `پیشاندانی ${{toKu(renderedCount)}} لە ${{toKu(total)}} دۆسیە`;
      }}

      /**
       * updateFilterCounts()
       * Updates badge pill counts for each category based on current search query.
       */
      function updateFilterCounts() {{
        const q = norm(state.q);
        const source = (window.CASES && Array.isArray(window.CASES)) ? window.CASES : CASES;
        $$('[data-count]').forEach((el) => {{
          const key = el.dataset.count;
          const count = source.filter((c) => (key === 'all' || c.cat === key) && matches(c, q)).length;
          el.textContent = toKu(count);
        }});
      }}

      /**
       * announceA11y(message)
       * Screen reader announcement for Core Web Vitals and Accessibility.
       */
      function announceA11y(message) {{
        if (a11yAnnouncer) {{
          a11yAnnouncer.textContent = '';
          setTimeout(() => {{ a11yAnnouncer.textContent = message; }}, 50);
        }}
      }}

      /**
       * loadMore()
       * Incremental rendering trigger with boolean re-entrancy lock.
       * Performance fix:
       * - Guard prevents duplicate card appends upon rapid multi-taps.
       * - requestAnimationFrame defers DOM chunk appending until the browser paints the tap feedback.
       */
      function loadMore() {{
        if (isLoading) return; // Re-entrancy guard
        if (renderedCount >= currentFilteredList.length) {{
          updatePaginationUI();
          return;
        }}

        isLoading = true;
        setButtonLoading(true);

        requestAnimationFrame(() => {{
          const appended = renderChunk(renderedCount, PAGE_SIZE);
          isLoading = false;
          setButtonLoading(false);
          updatePaginationUI();
          updateResultCount();

          if (appended > 0) {{
            announceA11y(`${{toKu(appended)}} دۆسیەی نوێ بارکران. سەرجەم ${{toKu(renderedCount)}} لە ${{toKu(currentFilteredList.length)}} دۆسیە.`);
          }}
        }});
      }}

      /**
       * resetAndRender()
       * Complete filter/search reset & initial chunk render.
       * Performance fix: Resets renderedCount = 0 and paints ONLY the first 12 cards,
       * ensuring DOM node count remains tiny (≤15) and initial page load is sub-second.
       */
      function resetAndRender() {{
        renderedCount = 0;
        grid.innerHTML = '';
        currentFilteredList = getFilteredCases();

        const total = currentFilteredList.length;
        emptyEl.hidden = total > 0;
        $('#empty-query').textContent = state.q || '—';

        if (total > 0) {{
          renderChunk(0, PAGE_SIZE);
        }}

        updatePaginationUI();
        updateResultCount();
        updateFilterCounts();
      }}

      function setFilter(filter) {{
        state.filter = filter;
        $$('.filter-btn').forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.filter === filter)));
        resetAndRender();
      }}

      /* ---------- Event Delegation & Listeners ---------- */
      // Single event listener on filter group
      $$('.filter-btn').forEach((btn) => btn.addEventListener('click', () => setFilter(btn.dataset.filter)));

      $$('[data-nav-filter]').forEach((a) => a.addEventListener('click', () => {{
        setFilter(a.dataset.navFilter);
        closeMenu();
      }}));

      // Debounced search for zero input lag on lower-spec mobile devices
      let searchDebounceTimer = null;
      searchEls.forEach((input) => {{
        input.addEventListener('input', () => {{
          state.q = input.value;
          searchEls.forEach((o) => {{ if (o !== input) o.value = input.value; }});
          clearTimeout(searchDebounceTimer);
          searchDebounceTimer = setTimeout(resetAndRender, 150);
        }});
        input.addEventListener('keydown', (e) => {{
          if (e.key === 'Enter') {{ e.preventDefault(); $('#cases').scrollIntoView({{ behavior: 'smooth' }}); closeMenu(); }}
          if (e.key === 'Escape') {{ input.value = ''; input.dispatchEvent(new Event('input')); input.blur(); }}
        }});
      }});

      // Global "/" key shortcut to focus search input
      document.addEventListener('keydown', (e) => {{
        const typing = /INPUT|TEXTAREA|SELECT/.test(document.activeElement?.tagName || '');
        if (e.key === '/' && !typing && !modal.open) {{
          e.preventDefault();
          const target = window.matchMedia('(min-width: 768px)').matches ? $('#search-desktop') : (openMenu(), $('#search-mobile'));
          target.focus();
        }}
      }});

      $('#reset-filters-btn').addEventListener('click', () => {{
        state.q = '';
        searchEls.forEach((i) => (i.value = ''));
        setFilter('all');
      }});

      // Manual Load More button trigger
      loadBtn.addEventListener('click', loadMore);

      /**
       * Delegated Click Listener on grid container:
       * Performance fix: Exactly ONE delegated listener on #case-grid instead of thousands
       * of individual click listeners on cards/buttons. Saves memory and eliminates touch delays.
       */
      grid.addEventListener('click', (e) => {{
        const cardOrBtn = e.target.closest('[data-open-case], [data-case]');
        if (!cardOrBtn) return;
        const caseId = cardOrBtn.dataset.openCase || cardOrBtn.dataset.case;
        if (caseId) {{
          e.preventDefault();
          openCase(caseId);
        }}
      }});

      /**
       * Desktop Spotlight Mouse Follower:
       * Performance fix: ONLY activated for fine-pointer mice (@media (hover: hover) and (pointer: fine)).
       * NEVER executed on touch devices, preventing touchmove layout thrashing during mobile scroll!
       */
      if (window.matchMedia('(hover: hover) and (pointer: fine)').matches) {{
        grid.addEventListener('pointermove', (e) => {{
          if (e.pointerType === 'touch') return;
          const card = e.target.closest('.case-card');
          if (!card) return;
          const r = card.getBoundingClientRect();
          card.style.setProperty('--mx', `${{e.clientX - r.left}}px`);
          card.style.setProperty('--my', `${{e.clientY - r.top}}px`);
        }}, {{ passive: true }});
      }}

      /* Optional bonus: IntersectionObserver auto-load with manual button fallback */
      if ('IntersectionObserver' in window) {{
        loadObserver = new IntersectionObserver((entries) => {{
          const entry = entries[0];
          if (entry && entry.isIntersecting && !isLoading && renderedCount < currentFilteredList.length) {{
            loadMore();
          }}
        }}, {{ rootMargin: '300px 0px' }});
        loadObserver.observe(loadBtn);
      }}

      /* ---------- Modal ---------- */
      const modal = $('#case-modal');
      const modalBody = $('#modal-body');

      function openCase(id) {{
        const c = findCaseById(id);
        if (!c) return;
        modalBody.innerHTML = modalHTML(c);
        modalBody.scrollTop = 0;
        modal.showModal();
        document.body.style.overflow = 'hidden';
      }}
      function closeModal() {{
        if (modal.open) {{
          modal.close();
          document.body.style.overflow = '';
        }}
      }}
      modal.addEventListener('close', () => {{ document.body.style.overflow = ''; }});
      modal.addEventListener('click', (e) => {{ if (e.target === modal) closeModal(); }});

      /* ---------- Poll (client-side simulation) ---------- */
      function randomShares(n) {{
        const weights = Array.from({{ length: n }}, () => Math.random() + 0.25);
        const sum = weights.reduce((a, b) => a + b, 0);
        const raw = weights.map((w) => (w / sum) * 100);
        const out = raw.map(Math.floor);
        let left = 100 - out.reduce((a, b) => a + b, 0);
        raw.map((r, i) => [r - Math.floor(r), i])
          .sort((a, b) => b[0] - a[0])
          .forEach(([, i]) => {{ if (left-- > 0) out[i]++; }});
        return out;
      }}

      function handleVote(buttonElement) {{
        const poll = buttonElement.closest('[data-poll]');
        if (!poll || poll.dataset.voted === 'true') return;
        poll.dataset.voted = 'true';

        const options = $$('[data-vote]', poll);
        const shares = randomShares(options.length);

        options.forEach((opt, i) => {{
          const chosen = opt === buttonElement;
          opt.disabled = true;
          opt.setAttribute('aria-pressed', String(chosen));
          opt.classList.add(chosen ? 'border-ember-400/60' : 'opacity-75');

          const pct = $('[data-pct]', opt);
          pct.textContent = toKu(shares[i]) + '٪';
          pct.classList.remove('hidden');

          const bar = $('[data-bar]', opt);
          bar.classList.add(chosen ? 'bg-blood-600/45' : 'bg-white/10');
          requestAnimationFrame(() => requestAnimationFrame(() => {{ bar.style.width = shares[i] + '%'; }}));

          if (chosen) $('[data-dot]', opt).classList.add('border-ember-400', 'bg-ember-400');
        }});

        const msg = $('[data-poll-msg]', poll);
        msg.classList.remove('hidden');
        msg.classList.add('flex');
      }}

      // Delegated listener for global/modal buttons outside grid
      document.addEventListener('click', (e) => {{
        const voteBtn = e.target.closest('[data-vote]');
        if (voteBtn) return handleVote(voteBtn);
        const heroOpener = e.target.closest('#read-investigation-btn');
        if (heroOpener && heroOpener.dataset.openCase) return openCase(heroOpener.dataset.openCase);
        if (e.target.closest('[data-close-modal]')) closeModal();
      }});

      /* ---------- Header & mobile menu ---------- */
      const header = $('#site-header');
      const onScroll = () => {{ header.dataset.scrolled = String(window.scrollY > 24); }};
      window.addEventListener('scroll', onScroll, {{ passive: true }});
      onScroll();

      const menuBtn = $('#menu-toggle');
      const menu = $('#mobile-menu');
      function openMenu() {{
        menu.hidden = false; menuBtn.setAttribute('aria-expanded', 'true');
        $('#menu-icon-open').classList.add('hidden'); $('#menu-icon-close').classList.remove('hidden');
      }}
      function closeMenu() {{
        menu.hidden = true; menuBtn.setAttribute('aria-expanded', 'false');
        $('#menu-icon-open').classList.remove('hidden'); $('#menu-icon-close').classList.add('hidden');
      }}
      menuBtn.addEventListener('click', () => (menu.hidden ? openMenu() : closeMenu()));
      $$('#mobile-menu a').forEach((a) => a.addEventListener('click', closeMenu));

      // Active nav link observer
      const navHome = $('#nav-home'), navArchive = $('#nav-archive');
      new IntersectionObserver(([entry]) => {{
        const [on, off] = entry.isIntersecting ? [navArchive, navHome] : [navHome, navArchive];
        on.setAttribute('aria-current', 'page');
        off.removeAttribute('aria-current');
      }}, {{ rootMargin: '-45% 0px -45% 0px' }}).observe($('#cases'));

      /* ---------- Reveal on scroll ---------- */
      const revealer = new IntersectionObserver((entries) => {{
        entries.forEach((en) => {{ if (en.isIntersecting) {{ en.target.classList.add('is-visible'); revealer.unobserve(en.target); }} }});
      }}, {{ threshold: 0.12 }});
      $$('.reveal').forEach((el) => revealer.observe(el));

      /* ---------- Newsletter / tip form ---------- */
      const toast = $('#toast');
      let toastTimer;
      function showToast(msg) {{
        toast.textContent = msg;
        toast.classList.remove('opacity-0', 'translate-y-6');
        clearTimeout(toastTimer);
        toastTimer = setTimeout(() => toast.classList.add('opacity-0', 'translate-y-6'), 3200);
      }}
      $('#tip-form').addEventListener('submit', (e) => {{
        e.preventDefault();
        const email = $('#tip-email');
        if (!email.checkValidity() || !email.value.trim()) {{
          email.focus();
          return showToast('تکایە ئیمەیڵێکی دروست بنووسە.');
        }}
        email.value = '';
        showToast('سوپاس! ناوت لە لیستی لێکۆڵەرەکان تۆمار کرا. 🕯️');
      }});

      /* ---------- Dynamic numbers ---------- */
      const currentYear = new Date().getFullYear();
      $('#years-since').textContent = toKu(currentYear - 1971);
      $('#footer-year').textContent = toKu(currentYear);

      /* ---------- Runtime Re-injection Support ---------- */
      // Expose resetAndRender globally so runtime agents or scripts can re-render immediately
      window.resetAndRender = resetAndRender;
      let _runtimeCases = CASES;
      window.CASES = CASES;
      try {{
        Object.defineProperty(window, 'CASES', {{
          get() {{ return _runtimeCases; }},
          set(newVal) {{
            _runtimeCases = Array.isArray(newVal) ? newVal : [];
            resetAndRender();
          }},
          configurable: true,
        }});
      }} catch (_) {{}}

      /* Initial paint: paints ONLY the first 12 cards */
      resetAndRender();
    }})();
  </script>
</body>

</html>
'''

with open('index.html', 'w', encoding='utf-8') as f:
    f.write(refactored_html)

print("Successfully wrote refactored index.html!")

