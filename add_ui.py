#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
add_ui.py - Mobile-First Responsive UI/UX Architecture Enhancer for Unsolved Archives.

Enhancements:
1. Responsive Leaflet Popups: Enforces max-width min(280px, 85vw), shrunk mobile images,
   box-sizing safeguards, and autoPan padding so case detail popups never overflow on iOS/Android.
2. Clear Section Separation: Distinct, well-spaced visual blocks with generous padding
   (py-12 sm:py-20 lg:py-24), clean border dividers (border-t border-white/10), and ambient background tints.
3. Scaled-Down Mobile Typography & Layout: Replaced clumsy fixed pixel widths with fluid w-full
   and max-w-7xl containers. Scaled section headers from oversized text-3xl to mobile-friendly text-2xl.
4. Map Viewport Constraints: Constrains map container to h-[50vh] min-h-[320px] on mobile and
   scales up to h-[70vh] on desktop, strictly overflow-hidden.
5. Zero Horizontal Scrolling: Strictly enforces overflow-x-hidden across html, body, and main.
6. Z-Index Hierarchy: Isolates Map at z-5 and controls at z-20, guaranteeing the fixed site header
   (z-[100]) and mobile menu can never be overlapped.
7. Preserves 100% of cases, translations, Esri Dark Gray Base tiles, and lazy-loading logic.
"""

import os
import re
import sys
import shutil
from datetime import datetime

if sys.stdout.encoding != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

TARGET_FILE = 'index.html'

def backup_file(filepath):
    os.makedirs('backups', exist_ok=True)
    timestamp = datetime.now().strftime('%Y%m%d-%H%M%S')
    backup_path = f"backups/index-backup-ui-{timestamp}.html"
    shutil.copy2(filepath, backup_path)
    print(f"[OK] Created backup: {backup_path}")
    return backup_path

def apply_ui_fixes(content):
    modified = content

    # 1. HTML tag: enforce overflow-x-hidden
    modified = re.sub(
        r'<html([^>]*?)class="([^"]*?)"',
        lambda m: f'<html{m.group(1)}class="{m.group(2)} overflow-x-hidden"' if 'overflow-x-hidden' not in m.group(2) else m.group(0),
        modified,
        count=1
    )

    # 2. Viewport Meta: enforce mobile scale safety
    modified = re.sub(
        r'<meta\s+name="viewport"\s+content="[^"]*"',
        '<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=5.0"',
        modified,
        count=1
    )

    # 3. Base styles injection (html, body root scroll constraints)
    base_style_target = ':root {\n        color-scheme: dark;'
    base_style_replacement = ''':root {
        color-scheme: dark;
      }
      html, body {
        overflow-x: hidden !important;
        max-width: 100vw !important;
        width: 100% !important;
        position: relative;
        -webkit-overflow-scrolling: touch;'''
    
    if ':root {\n        color-scheme: dark;' in modified and 'html, body {' not in modified:
        modified = modified.replace(base_style_target, base_style_replacement, 1)

    # 4. Leaflet Map & Responsive Popup CSS Injection
    old_leaflet_css_pattern = r'/\* ---------- Leaflet Map Custom Cinematic Dark Theme ---------- \*/[\s\S]*?(?=/\* ---------- Timeline Custom Theme ---------- \*/)'
    new_leaflet_css = '''/* ---------- Leaflet Map Custom Cinematic Dark Theme ---------- */
    #crime-map {
      isolation: isolate;
      z-index: 5 !important;
      background: #07070a;
    }
    .leaflet-container {
      z-index: 5 !important;
      font-family: inherit !important;
      background-color: #07070a !important;
    }
    .leaflet-pane { z-index: 10 !important; }
    .leaflet-top, .leaflet-bottom { z-index: 20 !important; }

    /* Glowing Red Pulse Marker for Map */
    .map-pulse-marker {
      position: relative;
      width: 28px;
      height: 28px;
      display: flex;
      align-items: center;
      justify-content: center;
      cursor: pointer;
    }
    .map-pulse-marker .pulse-ring {
      position: absolute;
      inset: -4px;
      border-radius: 9999px;
      border: 2px solid var(--dot-color, #e11d2e);
      background: rgba(225, 29, 46, 0.12);
      animation: leafletRadar 2.2s cubic-bezier(0, 0, 0.2, 1) infinite;
      pointer-events: none;
    }
    .map-pulse-marker .core-dot {
      position: relative;
      width: 12px;
      height: 12px;
      border-radius: 9999px;
      background: var(--dot-color, #e11d2e);
      border: 2px solid #ffffff;
      box-shadow: 0 0 12px var(--dot-color, #e11d2e), 0 0 24px var(--dot-color, #e11d2e);
      transition: transform 0.25s ease, box-shadow 0.25s ease;
    }
    .map-pulse-marker:hover .core-dot {
      transform: scale(1.35);
      box-shadow: 0 0 20px var(--dot-color, #e11d2e), 0 0 35px var(--dot-color, #e11d2e);
    }
    @keyframes leafletRadar {
      0% { transform: scale(0.5); opacity: 0.9; }
      70% { transform: scale(1.8); opacity: 0.2; }
      100% { transform: scale(2.4); opacity: 0; }
    }

    /* Responsive Dark Popups (Mobile-First Constraints) */
    .leaflet-popup {
      max-width: min(280px, 85vw) !important;
      width: auto !important;
      margin-bottom: 20px !important;
      pointer-events: auto !important;
    }
    .leaflet-popup-content-wrapper {
      background: #0c0c10 !important;
      border: 1px solid rgba(225, 29, 46, 0.45) !important;
      border-radius: 0.875rem !important;
      box-shadow: 0 20px 45px -10px rgba(0, 0, 0, 0.95), 0 0 25px -5px rgba(225, 29, 46, 0.3) !important;
      padding: 0 !important;
      color: #e4e4e7 !important;
      overflow: hidden !important;
      max-width: min(280px, 85vw) !important;
      box-sizing: border-box !important;
    }
    .leaflet-popup-content {
      margin: 0 !important;
      line-height: 1.4 !important;
      max-width: min(280px, 85vw) !important;
      width: 100% !important;
      box-sizing: border-box !important;
    }
    .leaflet-popup-tip {
      background: #0c0c10 !important;
      border: 1px solid rgba(225, 29, 46, 0.45) !important;
    }
    .leaflet-container a.leaflet-popup-close-button {
      color: #a1a1aa !important;
      top: 8px !important;
      right: 8px !important;
      width: 22px !important;
      height: 22px !important;
      font-size: 16px !important;
      display: flex !important;
      align-items: center !important;
      justify-content: center !important;
      background: rgba(12, 12, 16, 0.7) !important;
      border-radius: 9999px !important;
      transition: color 0.2s, background 0.2s;
    }
    .leaflet-container a.leaflet-popup-close-button:hover {
      color: #ffffff !important;
      background: rgba(225, 29, 46, 0.5) !important;
    }
    .leaflet-control-zoom {
      border: 1px solid rgba(255, 255, 255, 0.1) !important;
      border-radius: 0.75rem !important;
      overflow: hidden !important;
      box-shadow: 0 8px 24px rgba(0, 0, 0, 0.6) !important;
    }
    .leaflet-control-zoom a {
      background-color: #0c0c10 !important;
      color: #e4e4e7 !important;
      border-bottom: 1px solid rgba(255, 255, 255, 0.08) !important;
      transition: background 0.2s, color 0.2s !important;
    }
    .leaflet-control-zoom a:hover {
      background-color: #17171e !important;
      color: #f0525a !important;
    }
    .leaflet-control-attribution {
      background: rgba(7, 7, 10, 0.85) !important;
      color: #71717a !important;
      font-size: 9px !important;
      backdrop-filter: blur(4px) !important;
      max-width: 60vw !important;
      white-space: nowrap !important;
      overflow: hidden !important;
      text-overflow: ellipsis !important;
    }
    .leaflet-control-attribution a { color: #a1a1aa !important; }

    /* Mobile Popups & Map Overrides */
    @media (max-width: 640px) {
      .leaflet-popup {
        max-width: min(270px, 84vw) !important;
      }
      .leaflet-popup-content-wrapper,
      .leaflet-popup-content {
        max-width: min(270px, 84vw) !important;
      }
      .cinematic-popup-card {
        padding: 0.625rem !important;
      }
      .cinematic-popup-img {
        height: 5rem !important;
      }
    }
    
    '''

    modified = re.sub(old_leaflet_css_pattern, new_leaflet_css, modified, count=1)

    # 5. Body tag: enforce overflow-x-hidden and w-full
    modified = re.sub(
        r'<body class="([^"]*?)">',
        lambda m: f'<body class="{m.group(1)} w-full max-w-full overflow-x-hidden">' if 'overflow-x-hidden' not in m.group(1) else m.group(0),
        modified,
        count=1
    )

    # 6. Header: Increase z-index to z-[100] and optimize mobile height h-16 sm:h-20
    modified = modified.replace(
        'class="fixed inset-x-0 top-0 z-50 border-b border-transparent',
        'class="fixed inset-x-0 top-0 z-[100] border-b border-transparent',
        1
    )
    modified = modified.replace(
        '<div class="mx-auto flex h-20 max-w-7xl items-center gap-4 px-4 sm:px-6 lg:px-8">',
        '<div class="mx-auto flex h-16 sm:h-20 max-w-7xl items-center gap-3 sm:gap-4 px-4 sm:px-6 lg:px-8">',
        1
    )

    # 7. Mobile Menu: enhance backdrop and spacing
    modified = modified.replace(
        '<div id="mobile-menu" hidden class="border-t border-white/5 bg-ink-950/95 backdrop-blur-xl lg:hidden">',
        '<div id="mobile-menu" hidden class="border-t border-white/5 bg-ink-950/98 backdrop-blur-2xl lg:hidden">',
        1
    )
    modified = modified.replace(
        '<div class="mx-auto max-w-7xl space-y-4 px-4 py-5 sm:px-6 lg:px-8">',
        '<div class="mx-auto max-w-7xl space-y-3 px-4 py-4 sm:px-6 lg:px-8">',
        1
    )

    # 8. Main tag: enforce w-full max-w-full overflow-x-hidden
    modified = re.sub(
        r'<main id="top" class="([^"]*?)">',
        lambda m: f'<main id="top" class="{m.group(1)} w-full max-w-full overflow-x-hidden">' if 'max-w-full' not in m.group(1) else m.group(0),
        modified,
        count=1
    )

    # 9. Hero Section: clean top padding for 64px header
    modified = modified.replace(
        'class="relative isolate flex min-h-[90dvh] items-end overflow-hidden pb-12 pt-28 sm:min-h-[94dvh] sm:pb-16 sm:pt-32 lg:items-center lg:pb-20"',
        'class="relative isolate flex min-h-[90dvh] items-end overflow-hidden pb-12 pt-24 sm:min-h-[94dvh] sm:pb-16 sm:pt-32 lg:items-center lg:pb-20"',
        1
    )

    # 10. Map Section: Generous vertical padding, clear border, scaled-down typography & constrained height
    modified = re.sub(
        r'<section id="crime-map-section"[^>]*?>',
        '<section id="crime-map-section" aria-labelledby="map-title" class="relative py-12 sm:py-20 lg:py-24 border-t border-white/10 bg-ink-950/70 w-full max-w-full overflow-hidden">',
        modified,
        count=1
    )

    # Section title in Map
    modified = modified.replace(
        '<h2 id="map-title" class="mt-3 text-3xl font-extrabold text-zinc-50 sm:text-5xl leading-tight">',
        '<h2 id="map-title" class="mt-2.5 sm:mt-3 text-2xl sm:text-4xl lg:text-5xl font-extrabold text-zinc-50 leading-tight">',
        1
    )
    modified = modified.replace(
        '<p class="mt-3 text-base sm:text-lg leading-relaxed text-zinc-400">\n              شوێنپێی تاریکی لەسەر نەخشەی جیهان',
        '<p class="mt-2.5 sm:mt-3 text-sm sm:text-base lg:text-lg leading-relaxed text-zinc-400">\n              شوێنپێی تاریکی لەسەر نەخشەی جیهان',
        1
    )

    # Map container frame and canvas: h-[50vh] min-h-[320px] on mobile, expanding to sm:h-[60vh] lg:h-[70vh]
    old_map_canvas = r'<div id="crime-map" class="[^"]*?"></div>'
    new_map_canvas = '<div id="crime-map" class="h-[50vh] min-h-[320px] sm:h-[60vh] lg:h-[70vh] w-full rounded-xl overflow-hidden relative"></div>'
    modified = re.sub(old_map_canvas, new_map_canvas, modified, count=1)

    # 11. Timeline Section: Generous vertical spacing, clear border, scaled typography
    modified = re.sub(
        r'<section id="timeline-section"[^>]*?>',
        '<section id="timeline-section" aria-labelledby="timeline-title" class="relative py-12 sm:py-20 lg:py-24 border-t border-white/10 bg-ink-900/40 w-full max-w-full overflow-hidden">',
        modified,
        count=1
    )
    modified = modified.replace(
        '<h2 id="timeline-title" class="mt-3 text-3xl font-extrabold text-zinc-50 sm:text-5xl leading-tight">',
        '<h2 id="timeline-title" class="mt-2.5 sm:mt-3 text-2xl sm:text-4xl lg:text-5xl font-extrabold text-zinc-50 leading-tight">',
        1
    )
    modified = modified.replace(
        '<p class="mt-3 text-base sm:text-lg leading-relaxed text-zinc-400">\n              گەشتێک بەناو سەدەکاندا',
        '<p class="mt-2.5 sm:mt-3 text-sm sm:text-base lg:text-lg leading-relaxed text-zinc-400">\n              گەشتێک بەناو سەدەکاندا',
        1
    )

    # Timeline track gap and padding adjustments
    modified = modified.replace(
        'class="relative z-10 flex gap-5 sm:gap-6 overflow-x-auto pb-6 pt-2',
        'class="relative z-10 flex gap-4 sm:gap-6 overflow-x-auto pb-5 sm:pb-6 pt-2',
        1
    )

    # 12. Cases Archive Section: Generous vertical spacing, clear border, scaled typography
    modified = re.sub(
        r'<section id="cases"[^>]*?>',
        '<section id="cases" aria-labelledby="cases-title" class="relative py-12 sm:py-20 lg:py-28 border-t border-white/10 bg-ink-950 w-full max-w-full overflow-x-hidden">',
        modified,
        count=1
    )
    modified = modified.replace(
        '<h2 id="cases-title" class="mt-2.5 sm:mt-3 text-3xl font-extrabold text-zinc-50 sm:text-5xl">ئەرشیڤی دۆسیەکان</h2>',
        '<h2 id="cases-title" class="mt-2 sm:mt-3 text-2xl sm:text-4xl lg:text-5xl font-extrabold text-zinc-50">ئەرشیڤی دۆسیەکان</h2>',
        1
    )
    modified = modified.replace(
        '<p class="mt-2.5 sm:mt-4 text-base sm:text-lg leading-relaxed text-zinc-400">دۆسیە کۆنەکان',
        '<p class="mt-2 sm:mt-3 text-sm sm:text-base lg:text-lg leading-relaxed text-zinc-400">دۆسیە کۆنەکان',
        1
    )

    # 13. Tip Section: Generous padding and border
    modified = re.sub(
        r'<section id="tip"[^>]*?>',
        '<section id="tip" aria-labelledby="tip-title" class="relative py-12 sm:py-20 border-t border-white/10 w-full max-w-full overflow-hidden">',
        modified,
        count=1
    )

    # 14. Footer: Clean border and padding
    modified = re.sub(
        r'<footer class="[^"]*?">',
        '<footer class="border-t border-white/10 py-8 sm:py-12 bg-ink-950/90 w-full">',
        modified,
        count=1
    )

    # 15. Case Modal Dialog: Set z-index
    modified = modified.replace(
        '<dialog id="case-modal" aria-labelledby="modal-title"\n    class="w-[min(56rem,calc(100vw-1.5rem))]',
        '<dialog id="case-modal" aria-labelledby="modal-title"\n    class="w-[min(56rem,calc(100vw-1.5rem))] z-[1000]',
        1
    )

    # 16. JavaScript: createMapPopupHTML with responsive classes and shrunk mobile image
    old_popup_fn_pattern = r'function createMapPopupHTML\(c\) \{[\s\S]*?return `[\s\S]*?`;\s*\}'
    new_popup_fn = '''function createMapPopupHTML(c) {
        const cat = CATS[c.cat] || { label: 'دۆسیە', hex: '#e11d2e', icon: ICON.target };
        return `
        <div class="cinematic-popup-card p-2.5 sm:p-3.5 text-start font-sans w-full max-w-[280px] box-border" dir="rtl">
          <div class="flex items-center justify-between gap-2 border-b border-white/10 pb-1.5 mb-2">
            <span class="inline-flex items-center gap-1.5 text-[11px] font-bold" style="color: ${cat.hex};">
              <span class="h-1.5 w-1.5 rounded-full" style="background: ${cat.hex};"></span>
              ${cat.label}
            </span>
            <span class="font-mono text-[9px] tracking-widest text-zinc-400" dir="ltr">CASE-${c.code}</span>
          </div>
          ${c.img ? `
          <div class="cinematic-popup-img relative h-20 sm:h-24 w-full overflow-hidden rounded-lg bg-ink-950 mb-2 border border-white/10">
            <img src="${c.img}" alt="${c.title}" class="h-full w-full object-cover ${c.flip ? '-scale-x-100' : ''}" onerror="this.parentElement.remove()" />
            <span class="absolute bottom-1 start-1 rounded bg-ink-950/90 px-1.5 py-0.5 font-mono text-[9px] text-zinc-300 border border-white/10">${c.year}</span>
          </div>` : ''}
          <h4 class="text-xs sm:text-sm font-bold text-zinc-100 leading-snug line-clamp-2">${c.title}</h4>
          <p class="text-[10px] sm:text-[11px] text-zinc-400 font-mono mt-0.5 truncate" dir="ltr"><bdi>${c.en}</bdi></p>
          <p class="mt-1.5 text-[11px] text-zinc-400 flex items-center gap-1.5 truncate">
            ${svg(ICON.pin, 'h-3 w-3 text-ember-400 shrink-0')}
            <span class="truncate">${c.location}</span>
          </p>
          <button type="button" data-map-open="${c.id}" class="mt-2.5 inline-flex w-full items-center justify-center gap-1.5 rounded-lg bg-blood-600 hover:bg-blood-500 px-2.5 py-1.5 text-[11px] sm:text-xs font-bold text-white shadow-lg transition duration-200">
            پشکنینی دۆسیە
            ${svg(ICON.arrow, 'h-3 w-3')}
          </button>
        </div>`;
      }'''

    modified = re.sub(old_popup_fn_pattern, new_popup_fn, modified, count=1)

    # 17. JavaScript: bindPopup configuration with autoPanPadding
    old_bind_popup = r'marker\.bindPopup\(createMapPopupHTML\(c\),\s*\{[\s\S]*?\}\);'
    new_bind_popup = '''marker.bindPopup(createMapPopupHTML(c), {
            maxWidth: 280,
            minWidth: 190,
            autoPan: true,
            autoPanPadding: [14, 14],
            className: 'cinematic-popup',
          });'''
    modified = re.sub(old_bind_popup, new_bind_popup, modified, count=1)

    # 18. JavaScript: timelineCardHTML width scaled down to w-[250px] sm:w-[300px]
    modified = modified.replace(
        'w-[270px] sm:w-[310px] snap-start flex flex-col rounded-2xl border border-white/10 bg-ink-900/90 p-4 transition',
        'w-[250px] sm:w-[300px] snap-start flex flex-col rounded-2xl border border-white/10 bg-ink-900/90 p-3.5 sm:p-4 transition',
        1
    )

    return modified

def main():
    if not os.path.exists(TARGET_FILE):
        print(f"[!] Error: {TARGET_FILE} not found in current directory.")
        sys.exit(1)

    print(f"[*] Reading {TARGET_FILE}...")
    with open(TARGET_FILE, 'r', encoding='utf-8') as f:
        original_content = f.read()

    backup_file(TARGET_FILE)

    print("[*] Applying mobile-first responsive architecture enhancements...")
    updated_content = apply_ui_fixes(original_content)

    with open(TARGET_FILE, 'w', encoding='utf-8') as f:
        f.write(updated_content)

    print(f"[OK] Successfully updated {TARGET_FILE} with professional responsive UI/UX standards!")

if __name__ == '__main__':
    main()
