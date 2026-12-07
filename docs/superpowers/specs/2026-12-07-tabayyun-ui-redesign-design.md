# Tabayyun UI redesign: design

Date: Mon 7 Dec 2026 · Owner: Nouf (M5) · Branch: `feature/tabayyun-ui-design` · Due: Tue 8 Dec 09:00 (WBS 6.0)

## Intent

The app works but still wears the placeholder "Tali'a" green identity. Re-dress it as Tabayyun:
calm, evidence-led, Ink and Copper on Paper, with the dot-and-baseline language from the brand
guide. Use Cruip's **Mosaic Lite** as the structural reference (admin layout, card grid, density) and
make it feel dynamic and specific to Tabayyun, not a template. Users: forward-deployed engineers,
client decision makers (often Arabic-first), data analysts, operations staff.

Mosaic Lite is itself a 21st.dev community template (cruip), so it satisfies WBS 6.1.3 / 6.2.3's
"use 21st.dev patterns". Sources of truth, in order: `Tabayyun-Brand-Identity-Guide` (PDF/DOCX), then the WBS
(`tabayyun-full-stack-plan-wbs.html`, sections 11, 15 and 6.0), then Mosaic Lite as a visual reference.

## Goals

- Every route, the agent drawer and all shared components use the Tabayyun identity, in light and dark,
  EN (LTR) and AR (RTL), at 375, 768, 1024 and 1280 px.
- A Mosaic-style shell and dashboard: grouped sidebar navigation, sticky header, card grid with
  card headers, clear hierarchy.
- Motion that feels alive but calm: CSS-only entrance and hover transitions, all off under
  `prefers-reduced-motion`.

## Non-goals

- No backend, API, contract, hook, store, service, route, prop or export changes.
- No new npm packages and no edits to `package.json` / lockfile.
- No new features, no changed copy beyond the product name.
- Mock fixtures, backend prompts and generated report text keep the old name (WBS: out of M5 scope).

## Anti-goals (failure even if it "works")

- Any colour, font or visual style not in the brand guide (no gradients, glass, neon, extra hues).
- Touching the logo: recolouring, moving dots, effects, retyping the wordmark, swapping seal and wordmark.
- Copper on Sand; small copper text on light backgrounds; Verdigris anywhere except on Ink.
- A broken test, flow or approval gate.

## Constraints

- Stack stays: Next.js 15, React 19, Tailwind 3.4, Radix (dialog, slot, tabs), lucide-react, Recharts,
  sonner, `tailwindcss-animate`.
- Mosaic Lite is GPL-3 with "don't redistribute": **use it as a visual reference only, copy no code**.
- Brand kit SVGs are unavailable; the only logo files are the 16 PNGs inside the brand guide DOCX.
- Thmanyah Sans must not be embedded; live text uses IBM Plex Sans Arabic.
- About 13 working hours left; plan time limits per WBS 6.x apply. Token-first so every page changes
  even if a page's own polish runs out of time.

## Approaches considered

1. **Mosaic Lite as reference, rebuilt in our components (chosen).** Free, matches the app's admin
   structure; no licence risk because no code is copied; no new deps.
2. Finexy ($29.90): richer dashboard and dark theme, but needs Framer Motion and money.
3. Qronos / Signal ($69): landing pages only, Tailwind 4 / WebGL; would not shape the app.

Implementation approach (my call): **token-first**. Remap the existing CSS variables (names unchanged),
then restyle shared `ui/`, `shared/` and `layout/` components, then polish pages in WBS order. A full
per-page rewrite was rejected: too slow and too risky for behaviour.

## Design

### 1. Tokens (`apps/web/src/styles/tokens.css`, `globals.css`, `tailwind.config.ts`)

Keep every existing token name. New values:

| Token | Light | Dark |
|---|---|---|
| primary (buttons, links, active) | Deep Copper #9A5428 | Verdigris #3CC6B0 |
| primary-dark | Ink #17191C | Paper #F6F1E8 (inverse fill; existing `bg-primary-dark text-primary-foreground` stays readable) |
| on-primary | #FFFFFF | Ink #17191C |
| text | Ink #17191C | Paper #F6F1E8 |
| background | Paper #F6F1E8 | Ink #17191C |
| surface | #FFFFFF | Ink #17191C (cards separated by border, not by a lighter fill) |
| accent / on-accent | Sand #E9DCC6 / Ink | #2B2E33 / Paper |
| muted | #5F5A52 | #A8A196 |
| border | #DDD3C2 | #383B40 |
| warning / error / success | #7A5B00 / #B3261E / #1F7A3D | #E8B84A / #F28B82 / #7BD39A |
| info (semantic only) | #1D5FA0 (kept) | #8CBEF0 (kept) |
| sidebar / on-sidebar | Ink #17191C / Paper | Ink #17191C / Paper (separated by a border-e) |

Light values follow the WBS document's own theme. Dark mode is my call on a literal reading of the
guide ("Verdigris: digital accent on Ink only"): page background and surfaces are exactly Ink, so
Verdigris buttons, links and tabs always sit on Ink. Sand-like accent fills (#2B2E33) never carry
Verdigris text; selected items there use Paper text plus a Verdigris indicator bar.

Add (additive only): `--color-copper` (#C0733F, graphics and large headings only),
`--color-verdigris` (#3CC6B0, only used on sidebar/dark surfaces), `--shadow-card`
(a very soft 1-level card shadow, Mosaic-like; dialogs keep `--shadow-overlay`).
Map them in Tailwind as `copper`, `verdigris`, `shadow-card`.

Both dark blocks (`[data-theme="dark"]` and the `prefers-color-scheme` block) stay identical.

### 2. Typography (`fonts.ts`, `globals.css`)

- Drop Bricolage Grotesque. `--font-display` and `--font-sans` both resolve to IBM Plex Sans Arabic
  (it has Latin glyphs), so EN and AR share one family as the guide asks. Keep the variable names.
- IBM Plex Mono stays for code and numbers.
- `.text-display`: 32/40 700 EN, 28/40 700 AR. Section headings 18–20 px 600.
- Tabular numbers (`font-variant-numeric: tabular-nums`) on metrics and tables.

### 3. Brand assets (`apps/web/public/brand/`, `apps/web/src/components/brand/`)

- Extract the DOCX PNGs and give them clear names: horizontal (colour, reversed, one-colour),
  Latin, stacked, wordmark, symbol (colour, reversed, small cut), divider, pattern light/dark.
  The implementer confirms each by viewing it.
- The PNGs have solid white or Ink backgrounds. Make transparent copies by keying out only the flat
  background colour with anti-aliased edges (format conversion; logo pixels untouched). Keep originals.
- Downscale to the sizes used (2x for retina). Favicon and apple icon from the small-cut symbol.
- `components/brand/`: `BrandLogo` (variant: horizontal | latin | symbol | wordmark; tone: colour |
  reversed; enforces min sizes and 2x clear space via padding), `BrandDivider` (the line-and-two-dots
  image), `BrandPattern` (decorative background, `aria-hidden`, never behind text or logo).
- Where logos go:
  - Sidebar (Ink): reversed symbol + product name as plain UI text when expanded; reversed symbol alone
    in the rail. (No reversed Latin logo exists, and the wordmark must not be retyped, so the name is a
    nav label, not a logo.)
  - Landing navbar (white surface): Latin logo in EN, Arabic horizontal logo in AR.
  - Landing hero / footer on Ink: reversed Arabic horizontal logo.
  - Favicon: small cut.
- Product name: change visible web message values "Tali'a"/"طليعة" to "Tabayyun"/"تبيُّن", the
  `<title>`, and the one test expectation that asserts the old name. Keys unchanged.
- Arabic grammar (decided by Nouf): the old name is feminine, تبيُّن is masculine, and the old name
  often carries attached letters (لطليعة). In the ~15 Arabic strings, adjust verbs, pronouns and
  prefixes so the sentence stays correct (e.g. «يحاورك تبيُّن», «سيفحصها تبيُّن»), changing nothing
  else. List every changed string in the PR description for Nouf's review.

### 4. Shell (Mosaic-style) (`components/layout/**`)

- **Sidebar** (Ink): brand block at top; nav grouped under small uppercase section labels
  (e.g. "Workspace": Dashboard, Projects; "Automate": Watch Me Work; bottom: Settings). Active item:
  slightly lighter Ink background plus a Verdigris indicator bar on the inline-start edge and Paper text;
  hover: subtle fill. Rail and sheet variants and the collapse button keep their behaviour. A faint
  dark pattern strip at the very bottom is allowed (never behind labels).
- **Header**: sticky, surface at ~90% with backdrop blur off (no glass), bottom border, breadcrumbs on
  the start side, language / theme / drawer buttons on the end side as icon buttons with a common style.
- **Content**: max 1280 px, 24–32 px gutters, page title block (title, one-line description, primary
  action) followed by a `BrandDivider`-style hairline with two dots.
- **Agent drawer**: surface sheet, header with symbol + title, events as a vertical timeline (line plus
  diamond markers echoing the dots), status as text + colour.

### 5. Shared components (`components/ui/**`, `components/shared/**`)

Props, exports, roles, labels and test ids unchanged. Visual changes only:

- Buttons: 36 px, radius 8, primary = Deep Copper (light) / Verdigris (dark), focus ring primary,
  hover darkens, press scales 0.98.
- Cards / MetricCard: white surface, 1 px border, radius 12, `shadow-card`, card header row
  (title + optional action), metric number 28 px tabular, small diamond marker in copper before labels.
- Badges / StatusBadge / AiBadge: pill, text + dot, never colour-only; "Simulated" in warning tones,
  "AI-generated" in primary tones.
- Inputs, select, textarea, tabs, dialog, sheet, toast, tables (sticky header, zebra off, row hover),
  progress (thin bar, animated width), stepper (dots on a baseline, the brand metaphor: done = filled
  copper diamond, current = primary, upcoming = outline), skeleton, empty state (small pattern tile +
  message), error state, file dropzone, human approval panel (warning-tinted, clear decision buttons),
  confirm dialog.

### 6. Pages (WBS order and time limits)

Each page gets: page-title block, Mosaic card grid where it fits, consistent spacing, states styled.

- **Landing** (6.3.1): white navbar with logo; Ink hero with reversed logo, tagline "Verify before you
  build", the six-dots story in one line, CTA "Enter workspace", faint dark pattern to one side;
  capability cards; "how it works" as a horizontal baseline with five dots (ask → test → connect →
  diagnose → report); Saudi data rules as a compact table card; footer on Ink.
- **Dashboard** (6.3.2): Mosaic layout. Row 1: 4 metric cards. Row 2: active projects (8 cols) +
  recent activity timeline (4 cols). Row 3: pending reviews + workflows. Same data and actions.
- **Discovery** (6.4.x): interview as two panes (chat 60 / live problem 40), agent vs user bubbles
  distinct by side, tone and label; problem statement as sectioned card; feasibility decision card with
  Go / No-Go / Needs more data distinct by icon + label + colour; report with divider between sections,
  print stylesheet kept.
- **Data** (6.5.x): sources dropzone + file cards with state chips; quality score card + dimension bars;
  cleaning diff with changed cells marked by background + marker glyph; integration (P1).
- **Watch Me Work** (6.6.x): workspace cards, input studio mode toggles as segmented cards, analysis
  timeline on a baseline with diamond markers, lab/results with code blocks kept LTR.
- P1 last: projects + settings (6.3.3), integration (6.5.4), opportunities (6.6.4).

### 7. Motion (CSS only)

- Page content fades and rises 4 px on mount, cards staggered by 40 ms (`tailwindcss-animate`
  utilities plus `animation-delay` via inline style or nth-child).
- Hover: cards raise their shadow slightly; nav items fill; buttons darken.
- Progress bars animate width; the stepper's current dot pulses once.
- The global reduced-motion rule already in `globals.css` disables all of it.

## Verification

- `pnpm --filter @talia/web typecheck`, `lint`, `test`, `build` all pass.
- Demos A, B, C walked in mock mode; a short API-mode check.
- Screenshots before (start) and after (end) of each page, EN light plus AR dark for landing,
  dashboard and interview, into `docs/ui-design/screenshots/`.
- Contrast spot-checks for each token pair used for text.
- `git diff --stat` shows nothing under services, hooks, stores, contracts, `app/**/route`, or `apps/api`.

## Branch

My call, following WBS 6.2.4: merge `origin/feature/deploy` into `feature/tabayyun-ui-design` before
touching `AppShell.tsx`, to avoid the known conflict. Commits use the `style(ui)` / `feat(ui)` scope.

## Left to the builder

Exact spacing values inside cards, which lucide icons accompany statuses, stagger timings, the
precise layout of P1 pages, and the copy of the one-line page descriptions where none exists
(reuse existing message strings; add no new user-facing copy beyond what layout needs, and add new
keys to both `en.json` and `ar.json` if any are needed).
