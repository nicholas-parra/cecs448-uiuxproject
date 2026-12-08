"""Shared styles: the Aurora Glass look (light pastel canvas, frosted glass, cobalt actions).

Tokens follow the Aurora Glass design reference. Two deliberate changes for this
accessibility-focused app:
- Keyboard focus adds a 2px cobalt outline on top of the soft ring, because the
  reference's pale #e3ebff ring alone is too faint to see on glass.
- Status is always stated in words; color tints only support the text.
"""

# Loaded once for every page (see main.py). Inter falls back to Segoe UI / system fonts offline.
head_html = '''
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap">
'''

# Ambient light orbs behind the glass (decorative)
body_html = '''
<div class="aurora-orbs" aria-hidden="true">
  <div class="orb orb-a"></div><div class="orb orb-b"></div><div class="orb orb-c"></div>
</div>
'''

global_style = '''
:root {
  --ink-900: #18213b; --ink-700: #3a4562; --ink-500: #5d6784; --ink-300: #a3abc2; --ink-100: #e6e9f2;
  --primary-50: #f1f5ff; --primary-100: #e3ebff; --primary-300: #9db6fb; --primary-500: #3563e9; --primary-600: #2a52cc;
  --violet-100: #ece7ff; --violet-300: #c3b4fb; --violet-500: #8b6cf0; --violet-600: #6a4bd6;
  --sky-200: #cfe7fb; --sky-300: #a9d4f7;
  --success-500: #157a4a; --success-100: #dcf6e8;
  --warning-500: #9a5b06; --warning-100: #fff1dc;
  --danger-500: #c0334b;  --danger-100: #ffe4e8;

  --glass-subtle: rgba(255,255,255,.28); --glass-panel: rgba(255,255,255,.46);
  --glass-card: rgba(255,255,255,.64);   --glass-elevated: rgba(255,255,255,.82);
  --glass-tint: rgba(227,235,255,.55);
  --glass-border: rgba(255,255,255,.60); --glass-border-strong: rgba(255,255,255,.90);
  --glass-divider: rgba(24,33,59,.07);

  --shadow-xs: 0 1px 2px rgba(40,56,120,.06);
  --shadow-sm: 0 1px 2px rgba(40,56,120,.05), 0 4px 12px -2px rgba(64,84,170,.10);
  --shadow-md: 0 2px 4px rgba(40,56,120,.04), 0 12px 32px -8px rgba(72,88,180,.16);
  --shadow-lg: 0 4px 8px rgba(40,56,120,.04), 0 32px 64px -16px rgba(92,84,196,.22);
  --shadow-glow: 0 6px 18px -4px rgba(53,99,233,.45);
  --highlight-inset: inset 0 1px 0 rgba(255,255,255,.85), inset 0 0 0 1px rgba(255,255,255,.30);

  --grad-canvas:
    radial-gradient(60% 50% at 0% 0%, #cfe7fb 0%, rgba(207,231,251,0) 70%),
    radial-gradient(50% 50% at 100% 100%, #e7dcfb 0%, rgba(231,220,251,0) 70%),
    radial-gradient(40% 40% at 85% 10%, #dfe3ff 0%, rgba(223,227,255,0) 70%),
    linear-gradient(160deg, #e3f0fc 0%, #ebeafc 55%, #f3ebfa 100%);
  /* Hero banner: the reference's pastel stops, mixed about halfway toward white for a lighter wash */
  --grad-hero: linear-gradient(105deg, #e6e4fd 0%, #ecf4f5 32%, #f3faed 52%, #f7f9ff 78%, #f1f3ff 100%);
  --grad-primary: linear-gradient(180deg, #4874f3 0%, #3563e9 100%);
  --grad-violet: linear-gradient(135deg, #c3b4fb 0%, #8b6cf0 100%);

  --radius-md: 12px; --radius-lg: 16px; --radius-xl: 20px; --radius-2xl: 28px; --radius-pill: 999px;
  --font-sans: "Inter", "SF Pro Text", system-ui, -apple-system, "Segoe UI", sans-serif;
  --font-mono: "JetBrains Mono", ui-monospace, monospace;
  --dur-fast: 150ms;
}

/* ---------- Canvas, orbs, type ---------- */
html, body {
  background: var(--grad-canvas) fixed;
  min-height: 100%;
}
body {
  font: 400 14px/22px var(--font-sans);
  color: var(--ink-900);
  -webkit-font-smoothing: antialiased;
}
body .q-field, body .q-btn, body .q-chip, body .q-item, body .q-radio, body .q-checkbox { font-family: var(--font-sans); }
::selection { background: var(--primary-100); color: var(--ink-900); }

.aurora-orbs { position: fixed; inset: 0; overflow: hidden; pointer-events: none; z-index: 0; }
.orb { position: absolute; border-radius: 50%; filter: blur(60px); opacity: .55; }
.orb-a { width: 420px; height: 420px; left: -80px; top: 50%; background: var(--sky-300); }
.orb-b { width: 360px; height: 360px; right: 6%; top: -120px; background: var(--violet-300); }
.orb-c { width: 300px; height: 300px; right: 24%; bottom: -120px; background: var(--sky-200); }

/* The page content sits in one frosted window */
.q-page-container, .nicegui-layout { position: relative; z-index: 1; background: transparent; }
.nicegui-content {
  max-width: 1240px;
  margin: 16px auto 24px;
  width: calc(100% - 32px);
  padding: 20px 32px 32px;
  gap: 16px;
  border-radius: var(--radius-2xl);
  background: var(--glass-panel);
  -webkit-backdrop-filter: blur(24px) saturate(160%);
  backdrop-filter: blur(24px) saturate(160%);
  border: 1px solid var(--glass-border);
  box-shadow: var(--highlight-inset), var(--shadow-lg);
}
@media (max-width: 1280px) { .nicegui-content { width: calc(100% - 24px); margin-top: 12px; padding-inline: 20px; } }
@media (max-width: 600px)  { .nicegui-content { width: calc(100% - 16px); margin-top: 8px; padding: 16px 12px; gap: 12px; } }

/* Type roles */
.page-title { font: 600 28px/36px var(--font-sans); letter-spacing: -.025em; color: var(--ink-900); }
@media (max-width: 600px) { .page-title { font-size: 20px; line-height: 28px; } }
.section-title { font: 600 20px/28px var(--font-sans); color: var(--ink-900); }
.card-title { font: 600 16px/24px var(--font-sans); color: var(--ink-900); }
.key-number { font: 600 28px/36px var(--font-sans); letter-spacing: -.025em; font-variant-numeric: tabular-nums; }
.eyebrow { font: 600 11px/16px var(--font-sans); letter-spacing: .08em; text-transform: uppercase; color: var(--ink-500); }
.body-text { color: var(--ink-700); }
.small { font-size: 13px; line-height: 20px; }
.muted { color: var(--ink-500); }
.mono { font-family: var(--font-mono); letter-spacing: 0; }
.mono:not(.key-number):not(.page-title) { font-size: .92em; }

/* ---------- Header ---------- */
.q-header.app-header {
  background: transparent;
  color: var(--ink-900);
  box-shadow: none;
  padding: 16px 16px 0;
}
.app-bar {
  max-width: 1240px;
  margin: 0 auto;
  width: 100%;
  padding: 10px 12px 10px 14px;
  border-radius: var(--radius-xl);
  background: var(--glass-card);
  -webkit-backdrop-filter: blur(16px) saturate(160%);
  backdrop-filter: blur(16px) saturate(160%);
  border: 1px solid var(--glass-border);
  box-shadow: var(--highlight-inset), var(--shadow-md);
}
.brand-tile {
  width: 36px; height: 36px; border-radius: var(--radius-md);
  display: inline-flex; align-items: center; justify-content: center;
  background: var(--grad-violet); color: #fff; box-shadow: var(--shadow-sm);
}
.brand-name { font: 700 16px/24px var(--font-sans); color: var(--ink-900); }

/* Segmented navigation */
.segmented {
  display: inline-flex; gap: 4px; padding: 4px;
  border-radius: var(--radius-pill);
  background: var(--glass-subtle);
  box-shadow: inset 0 0 0 1px rgba(255,255,255,.60);
}
.nav-link {
  display: inline-flex; align-items: center; gap: 6px;
  height: 32px; padding: 0 14px;
  border-radius: var(--radius-pill);
  font: 500 13px/22px var(--font-sans);
  color: var(--ink-700);
  text-decoration: none;
  white-space: nowrap;
  transition: background var(--dur-fast), color var(--dur-fast);
}
@media (max-width: 600px) {
  .q-header.app-header { padding: 8px 8px 0; }
  .app-bar { padding: 8px; }
  .nav-link { padding: 0 10px; }
}
.nav-link:hover { color: var(--ink-900); background: rgba(255,255,255,.5); }
.nav-link[aria-current="page"] { background: #fff; color: var(--primary-500); box-shadow: var(--shadow-sm); }
.nav-link .q-icon { font-size: 18px; }

.identity-pill {
  display: inline-flex; align-items: center; gap: 8px;
  height: 36px; padding: 0 14px 0 4px;
  border-radius: var(--radius-pill);
  background: var(--glass-elevated);
  border: 1px solid var(--glass-border-strong);
  box-shadow: var(--shadow-xs);
  font: 500 13px/20px var(--font-sans); color: var(--ink-700);
}
.identity-mark {
  width: 28px; height: 28px; border-radius: 50%;
  display: inline-flex; align-items: center; justify-content: center;
  background: var(--grad-violet); color: #fff; box-shadow: 0 0 0 2px #fff;
}

/* ---------- Glass cards ---------- */
.q-card {
  border-radius: var(--radius-xl);
  padding: 16px 20px;
  background: var(--glass-card);
  -webkit-backdrop-filter: blur(16px) saturate(160%);
  backdrop-filter: blur(16px) saturate(160%);
  border: 1px solid var(--glass-border);
  box-shadow: var(--highlight-inset), var(--shadow-md);
  color: var(--ink-900);
}
/* Nested groups inside a card are soft 12px tiles, not more cards */
.tile {
  border-radius: var(--radius-md);
  padding: 12px 16px;
  background: var(--glass-tint);
  border: 1px solid var(--glass-border);
}
/* Dialogs sit above everything, so they are more opaque */
.q-dialog .q-card {
  background: var(--glass-elevated);
  box-shadow: var(--highlight-inset), var(--shadow-lg);
  padding: 20px 24px;
}
.q-dialog__backdrop { background: rgba(24,33,59,.28); }

/* One pastel hero per view */
.hero {
  position: relative;
  overflow: hidden;
  border-radius: var(--radius-2xl);
  padding: 24px 28px;
  background: var(--grad-hero);
  border: 1px solid var(--glass-border);
  box-shadow: var(--highlight-inset), var(--shadow-md);
}
.hero::before {
  content: ""; position: absolute; inset: 0; pointer-events: none; opacity: .5;
  background: linear-gradient(180deg, rgba(255,255,255,.70) 0%, rgba(255,255,255,0) 100%);
}
.hero > * { position: relative; }
.hero-copy { max-width: 620px; color: var(--ink-700); }
@media (max-width: 600px) { .hero { padding: 16px; } }

.divider { height: 1px; width: 100%; background: var(--glass-divider); }

/* Fact lists: label column + value column with 7% hairlines */
.facts { display: grid; grid-template-columns: max-content minmax(0, 1fr); width: 100%; }
.facts > div { padding: 8px 12px 8px 0; border-bottom: 1px solid var(--glass-divider); }
.facts > div:nth-last-child(-n+2) { border-bottom: 0; }
.facts .fact-label { color: var(--ink-500); font-size: 13px; line-height: 20px; padding-right: 20px; }
.facts .fact-value { color: var(--ink-900); }

/* ---------- Buttons ---------- */
.q-btn {
  border-radius: var(--radius-pill);
  text-transform: none;
  white-space: nowrap;
  font: 500 13px/22px var(--font-sans);
  letter-spacing: 0;
  min-height: 36px;
  padding: 0 16px;
  transition: filter var(--dur-fast), background var(--dur-fast), color var(--dur-fast);
}
.q-btn .q-icon { font-size: 18px; }
.q-btn:before { box-shadow: none; }
/* Primary: blue gradient with glow */

.q-btn.bg-primary:hover { filter: brightness(1.08); }
/* Danger confirmation stays solid red */

/* Neutral / secondary: white glass pill */

.q-btn.btn-lg { min-height: 46px; font-size: 14px; }

.q-btn .q-focus-helper { display: none; }

/* ---------- Inputs ---------- */
.q-field--outlined .q-field__control {
  border-radius: var(--radius-md);
  background: var(--glass-elevated);
  box-shadow: var(--shadow-sm);
}
.q-field--outlined .q-field__control:before { border: 1px solid var(--glass-border-strong); }
.q-field--outlined:hover .q-field__control:before { border-color: var(--primary-300); }
.q-field--outlined.q-field--focused .q-field__control:after { border-width: 1px; border-color: var(--primary-500); }
.q-field__label, .q-field__native, .q-field__input { color: var(--ink-900); }
.q-field__label { color: var(--ink-500); }
.q-field--error .q-field__bottom, .q-field--error .q-field__messages { color: var(--danger-500); }

.field-label { font: 500 13px/20px var(--font-sans); color: var(--ink-700); }
.q-select .q-field__append .q-icon, .date-field .q-field__append .q-icon { font-size: 20px; }
.q-select .q-field__append .q-select__dropdown-icon { color: var(--ink-500); }
.date-field .q-field__native { cursor: pointer; }

/* ---------- Custom dropdown menus and calendar (glass popups) ---------- */
.q-menu.glass-menu {
  margin-top: 4px;
  padding: 6px;
  border-radius: var(--radius-lg);
  background: rgba(255,255,255,.90);
  -webkit-backdrop-filter: blur(24px) saturate(160%);
  backdrop-filter: blur(24px) saturate(160%);
  border: 1px solid var(--glass-border-strong);
  box-shadow: var(--highlight-inset), var(--shadow-lg);
  color: var(--ink-900);
}
.q-menu.glass-menu .q-item {
  min-height: 38px;
  padding: 0 12px;
  margin: 1px 0;
  border-radius: 10px;
  font: 500 14px/22px var(--font-sans);
  color: var(--ink-700);
  transition: background var(--dur-fast), color var(--dur-fast);
}
.q-menu.glass-menu .q-item .q-focus-helper { display: none; }
.q-menu.glass-menu .q-item:hover,
.q-menu.glass-menu .q-item.q-manual-focusable--focused { background: var(--primary-50); color: var(--ink-900); }
.q-menu.glass-menu .q-item--active {
  background: var(--primary-100);
  color: var(--primary-600);
  font-weight: 600;
}
/* Check mark on the chosen option (shape, not only color) */
.q-menu.glass-menu .q-item--active::after {
  content: "check";
  font-family: "Material Symbols Rounded";
  font-size: 18px;
  margin-left: auto;
  padding-left: 12px;
}
.q-menu.glass-menu::-webkit-scrollbar { width: 8px; }
.q-menu.glass-menu::-webkit-scrollbar-thumb { background: var(--ink-100); border-radius: 999px; }

/* Calendar */
.calendar-menu { padding: 8px 8px 4px; }
.q-date.calendar {
  width: 296px;
  min-width: 0;
  background: transparent;
  box-shadow: none;
  border-radius: 0;
  font-family: var(--font-sans);
  color: var(--ink-900);
}
.q-date.calendar .q-date__content, .q-date.calendar .q-date__main { background: transparent; }
.q-date.calendar .q-date__view { padding: 8px 4px 4px; min-height: 0; }
.q-date.calendar .q-date__navigation { height: 40px; }
.q-date.calendar .q-date__navigation .q-btn { min-height: 32px; font: 600 15px/22px var(--font-sans); color: var(--ink-900); padding: 0 8px; }
.q-date.calendar .q-date__arrow .q-btn { color: var(--ink-500); padding: 0; min-width: 32px; }
.q-date.calendar .q-date__arrow .q-btn:hover { color: var(--primary-500); background: var(--primary-50); }
.q-date.calendar .q-date__calendar-weekdays > div { font: 600 11px/16px var(--font-sans); letter-spacing: .06em; color: var(--ink-500); opacity: 1; }
.q-date.calendar .q-date__calendar-item .q-btn {
  width: 34px; height: 34px; min-height: 34px; padding: 0;
  border-radius: 50%;
  font: 500 13px/1 var(--font-sans);
}
.q-date.calendar .q-date__calendar-item--in .q-btn:not(.bg-primary):hover { background: var(--primary-50); color: var(--primary-600); }
.q-date.calendar .q-date__calendar-item--out { opacity: .38; }
.q-date.calendar .q-date__today { box-shadow: inset 0 0 0 1.5px var(--primary-300); }
.q-date.calendar .q-date__years-content .q-btn, .q-date.calendar .q-date__months-item .q-btn { font-family: var(--font-sans); }
.calendar-footer { padding: 2px 4px 2px; border-top: 1px solid var(--glass-divider); }
.calendar-footer .q-btn { min-height: 32px; }

/* ---------- Chips ---------- */

.q-chip .q-icon { font-size: 18px; }

.chip-row { display: flex; flex-wrap: wrap; gap: 8px; }

/* ---------- Status (words first, tint second) ---------- */
.status-box {
  border-radius: var(--radius-xl);
  padding: 16px 20px;
  background: rgba(230,233,242,.70);
  border: 1px solid var(--glass-border);
  box-shadow: var(--highlight-inset), var(--shadow-sm);
  color: var(--ink-700);
}
.status-box .status-title { font: 600 16px/24px var(--font-sans); color: var(--ink-900); }
.status-box-info    { background: var(--primary-100); }
.status-box-info .status-title { color: var(--primary-600); }
.status-box-warning { background: var(--warning-100); }
.status-box-warning .status-title { color: var(--warning-500); }
.status-box-success { background: var(--success-100); }
.status-box-success .status-title { color: var(--success-500); }
.status-box-error   { background: var(--danger-100); }
.status-box-error .status-title { color: var(--danger-500); }

.pill {
  display: inline-flex; align-items: center; gap: 4px;
  height: 24px; padding: 0 10px;
  border-radius: var(--radius-pill);
  font: 500 12px/16px var(--font-sans);
  background: var(--ink-100); color: var(--ink-700);
  white-space: nowrap;
}
.pill .q-icon { font-size: 14px; }
.pill-success { background: var(--success-100); color: var(--success-500); }
.pill-warning { background: var(--warning-100); color: var(--warning-500); }
.pill-danger  { background: var(--danger-100);  color: var(--danger-500); }
.pill-info    { background: var(--primary-100); color: var(--primary-600); }

/* Reviewer-only demo controls: visibly not part of the passenger UI */
.demo-controls {
  border-radius: var(--radius-md);
  padding: 12px 16px;
  background: rgba(230,233,242,.70);
  border: 1.5px dashed rgba(93,103,132,.35);
}
.q-radio__label, .q-checkbox__label { color: var(--ink-700); font-size: 13px; }

/* Trip stage track */
.stage-track { display: flex; flex-wrap: wrap; gap: 4px; padding: 4px; border-radius: var(--radius-pill);
  background: var(--glass-subtle); box-shadow: inset 0 0 0 1px rgba(255,255,255,.60); }
.stage {
  display: inline-flex; align-items: center; gap: 6px;
  height: 32px; padding: 0 12px; border-radius: var(--radius-pill);
  font: 500 12px/22px var(--font-sans); color: var(--ink-500);
}
.stage-current { background: #fff; color: var(--primary-500); box-shadow: var(--shadow-sm); font-weight: 600; }
.stage-done { color: var(--success-500); }

/* ---------- Route preview ---------- */
.route-preview { gap: 12px; }
.map-frame {
  border-radius: var(--radius-md);
  overflow: hidden;
  border: 1px solid var(--glass-border-strong);
  box-shadow: var(--shadow-sm);
  background: #fff;
}
.route-empty { color: var(--ink-500); }

/* ---------- Focus (kept strong for keyboard users) ---------- */

.q-field--focused .q-field__control { box-shadow: 0 0 0 4px var(--primary-100), var(--shadow-sm); }

/* Toasts */
.q-notification { border-radius: var(--radius-md); font-family: var(--font-sans); box-shadow: var(--shadow-md); }

/* ---------- !important overrides ----------
   NiceGUI puts Quasar's !important rules in a cascade layer, and a layered !important beats an
   unlayered one. Rules that must win go in the earliest layer ("theme"), where !important wins over Quasar. */
@layer theme {
body {
  --q-primary: #3563e9 !important; --q-negative: #c0334b !important; --q-positive: #157a4a !important;
  --q-warning: #9a5b06 !important; --q-info: #2a52cc !important;
}

.q-btn.bg-primary {
  background: var(--grad-primary) !important;
  color: #fff !important;
  box-shadow: var(--shadow-glow) !important;
}

.q-btn.bg-negative { background: var(--danger-500) !important; color: #fff !important; box-shadow: var(--shadow-sm) !important; }

.q-btn--outline {
  background: var(--glass-elevated) !important;
  color: var(--ink-700) !important;
  box-shadow: var(--shadow-sm) !important;
}

.q-btn--outline:before { border: 1px solid var(--glass-border-strong) !important; }

.q-btn--outline:hover { background: #fff !important; color: var(--primary-500) !important; }

.q-btn--outline.text-negative { color: var(--danger-500) !important; }

.q-btn--outline.text-negative:hover { color: var(--danger-500) !important; }

.q-btn.disabled, .q-btn[disabled] { opacity: .5 !important; box-shadow: none !important; filter: none !important; }

.q-field--error .q-field__control:after { border-color: var(--danger-500) !important; }

.q-chip {
  height: 32px !important;
  padding: 0 14px !important;
  margin: 0 !important;
  border-radius: var(--radius-pill) !important;
  background: var(--glass-elevated) !important;
  color: var(--ink-700) !important;
  border: 1px solid var(--glass-border-strong) !important;
  box-shadow: var(--shadow-sm) !important;
  font: 500 13px/20px var(--font-sans) !important;
  transition: background var(--dur-fast), color var(--dur-fast) !important;
}

.q-chip--clickable:hover { background: #fff !important; color: var(--primary-500) !important; }

.q-chip.chip-selected { background: var(--primary-100) !important; color: var(--primary-600) !important; border-color: transparent !important; box-shadow: none !important; }

a:focus-visible,
button:focus-visible,
input:focus-visible,
textarea:focus-visible,
[tabindex]:focus-visible {
  outline: 2px solid var(--primary-500) !important;
  outline-offset: 2px !important;
  box-shadow: 0 0 0 6px var(--primary-100) !important;
}

/* Dropdown lists show 9.5 options (40px each + 6px padding) and scroll; the half-cut
   last row shows there is more. Quasar sets max-height inline, hence !important. */
.q-menu.glass-menu:not(.calendar-menu) {
  max-height: 386px !important;
  overflow-y: auto !important;
}

@media (max-width: 600px) {
  .q-btn.icon-only-xs .q-btn__content > span { display: none !important; }
  .q-btn.icon-only-xs .q-icon { margin: 0 !important; }
  .q-btn.icon-only-xs { padding: 0 10px !important; }
}
}
'''

login_page_style = '''
.login-wrap { width: 100%; max-width: 460px; margin: 0 auto; gap: 16px; }
.nicegui-content:has(.login-wrap) { max-width: 560px; margin-top: 48px; }
'''

plan_trip_page_style = ''
help_page_style = ''
