# Tabayyun UI Redesign Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Re-dress the working Tabayyun web app in the Tabayyun brand with a Mosaic Lite–style layout, presentation layer only.

**Architecture:** Token-first. Remap the existing CSS variables (names kept), add brand assets and three small brand components, restyle shared `ui/`, `shared/` and `layout/` components, then polish pages in WBS order. Existing tests are the behaviour gate; new tests cover tokens, brand components, the rename and the new sidebar groups.

**Tech Stack:** Next.js 15, React 19, Tailwind 3.4, next-intl, Radix, lucide-react, Recharts, Vitest + Testing Library, Playwright (screenshots only).

**Spec:** `docs/superpowers/specs/2026-12-07-tabayyun-ui-redesign-design.md`

All commands run from `apps/web` unless stated. "Gate" means: `pnpm typecheck && pnpm lint && pnpm test` all pass.

## Global Constraints

- No changes in `apps/api`, `src/contracts`, `src/lib`, any `services/`, `hooks/`, `store/`, `mocks/`, route paths, component props or exports.
- No edits to `package.json` or `pnpm-lock.yaml`; no new packages.
- Token names in `tokens.css` and `tailwind.config.ts` are never renamed or removed; only values change and new tokens are added.
- Colours allowed: Ink #17191C, Copper #C0733F, Deep Copper #9A5428, Paper #F6F1E8, Sand #E9DCC6, Verdigris #3CC6B0, white, the spec's neutral/status values. Nothing else.
- Copper only for graphics and text ≥ 18 pt; never Copper on Sand; Verdigris only on Ink (dark theme background and surface are exactly #17191C).
- Fonts: IBM Plex Sans Arabic for all live text (EN and AR), IBM Plex Mono for code. No Bricolage, no Thmanyah files.
- Logos: only the PNGs from the brand guide DOCX (transparent copies allowed); never recolour, crop, add effects or retype; 2x clear space; symbol ≥ 32 px, horizontal/Latin ≥ 160 px wide, small cut below 32 px.
- Layout components keep logical utilities only (`ms-`, `pe-`, `start-`, `end-`); the shell test enforces it.
- Mosaic Lite is a visual reference only: copy no code from it.
- Motion is CSS only and stops under `prefers-reduced-motion`.
- Commit messages: `style(ui): …` / `feat(ui): …`, ending with `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.
- Hard stop: PR open before Tue 8 Dec 09:00. If behind, drop Task 10 (P1 pages) first; never skip Task 11.

## Review Focus

1. **RTL:** every restyled component must mirror correctly in Arabic (indicator bars on inline-start, chevrons flipped, drawer from the left). Covered by the existing shell RTL test plus Task 5's new assertion.
2. **Dark mode via OS preference** (no `data-theme` set) must look identical to explicit dark: Task 1's test asserts both dark blocks are identical.
3. **Report print output** (`@media print`) must stay 3–5 A4 pages and readable without dark backgrounds: Task 7 checks print preview in EN and AR.
4. **375 px width:** no page-level horizontal scroll, tables scroll inside their frame: Task 11 checks every route at 375.
5. **Long Arabic strings and diacritics** (e.g. تبيُّن) must not clip in buttons, badges and the sidebar: Task 3's test renders the Arabic app name; Task 11 checks visually.

---

### Task 0: Branch prep and "before" screenshots (WBS 6.1.2)

**Files:**
- Create: `docs/ui-design/screenshots/before/*.png`, `docs/ui-design/audit.md`
- Scratch (not committed): `<scratchpad>/shots.mjs`

- [ ] **Step 1:** From the repo root, `git merge origin/feature/deploy` into `feature/tabayyun-ui-design`. Expected: clean merge, or conflicts only outside `apps/web/src/components` (resolve by taking `feature/deploy`).
- [ ] **Step 2:** Run the gate. Expected: all pass. Record any failure that already exists before the redesign in `audit.md`, so it isn't blamed on the redesign.
- [ ] **Step 3:** Write `shots.mjs` (Playwright, already installed): start from `pnpm dev` in mock mode, visit every route in the spec's sitemap (use the demo project/workflow ids from the dashboard links), and save `<route-slug>.en-light.png` at 1280×800. Also save `ar-dark` for `/`, `/dashboard` and the interview route. Set the language with the app's existing locale cookie and the theme with its `data-theme` preference. Read the cookie and storage names from `LanguageSwitch.tsx` and `ThemeSwitch.tsx`.
- [ ] **Step 4:** Run it into `docs/ui-design/screenshots/before/`. Expected: one PNG per route plus the 3 AR-dark extras.
- [ ] **Step 5:** Write `audit.md`: one line per page (finding or "no change") and an "Outside M5 scope" list.
- [ ] **Step 6:** Commit `docs(ui): UI audit and before screenshots`.

### Task 1: Tokens, fonts, Tailwind (WBS 6.2.1)

**Files:**
- Modify: `src/styles/tokens.css`, `src/styles/fonts.ts`, `src/styles/globals.css`, `tailwind.config.ts`
- Test: `src/styles/tokens.test.ts` (new)

**Interfaces:**
- Produces: Tailwind colours `copper`, `verdigris`; shadow `shadow-card`; all existing token names unchanged.

- [ ] **Step 1: Write the failing test** `tokens.test.ts`. It reads `tokens.css` as text and parses each `--color-*: R G B` inside `:root`, `[data-theme="dark"]` and the `prefers-color-scheme` block:
  - `light['--color-background'] === '246 241 232'`, `light['--color-primary'] === '154 84 40'`, `light['--color-text'] === '23 25 28'`, `light['--color-surface'] === '255 255 255'`, `light['--color-accent'] === '233 220 198'`, `light['--color-sidebar'] === '23 25 28'`.
  - `dark['--color-primary'] === '60 198 176'`, `dark['--color-background'] === '23 25 28'`, `dark['--color-surface'] === '23 25 28'`, `dark['--color-primary-dark'] === '246 241 232'`, `dark['--color-sidebar'] === '23 25 28'`.
  - The media-query dark block deep-equals the `[data-theme="dark"]` block.
  - The set of token names in each block equals the set before this task: hard-code the 16 current names.
  - `--color-copper` and `--color-verdigris` exist in `:root`.
  - Add a `contrast(a, b)` helper using the WCAG relative-luminance formula, and assert ≥ 4.5 for `text/background`, `text/surface`, `muted/background`, `muted/surface`, `on-primary/primary`, `primary/surface`, `on-sidebar/sidebar`, `error/surface`, `warning/surface` and `success/surface`, in both light and dark.
- [ ] **Step 2:** `pnpm vitest run src/styles/tokens.test.ts`. Expected: FAIL (values are still green).
- [ ] **Step 3:** Put the spec §1 table values into all three blocks. Add `--color-copper: 192 115 63`, `--color-verdigris: 60 198 176` and `--shadow-card: 0 1px 2px rgb(23 25 28 / 0.06), 0 1px 3px rgb(23 25 28 / 0.04)` (dark: `0 1px 2px rgb(0 0 0 / 0.4)`). In `tailwind.config.ts`, add `copper: token("copper")`, `verdigris: token("verdigris")` and `boxShadow.card: "var(--shadow-card)"`. In `fonts.ts`, remove `Bricolage_Grotesque`. Point `--font-display` and `--font-sans` at the IBM Plex Sans Arabic instance, keeping both variable names (one `IBM_Plex_Sans_Arabic` call with `variable: "--font-sans"`, plus `--font-display` and `--font-arabic` aliased to it in `globals.css` `:root`). Keep the export names unchanged. In `globals.css`, set `.text-display` to weight 700 and add `.tabular { font-variant-numeric: tabular-nums }`. If any pair fails contrast, adjust only `muted`, `border` or status values, and note it in the commit.
- [ ] **Step 4:** Run the test. Expected: PASS. Then run the gate. Expected: PASS.
- [ ] **Step 5:** Commit `style(ui): Tabayyun design tokens and typography`.

### Task 2: Brand assets and components (WBS 6.2.2)

**Files:**
- Create: `public/brand/*.png`, `public/brand/favicon-32.png`, `public/brand/apple-touch-icon.png`
- Create: `src/components/brand/BrandLogo.tsx`, `BrandDivider.tsx`, `BrandPattern.tsx`, `index.ts`
- Modify: `src/app/layout.tsx` (only `metadata.title` and `metadata.icons`)
- Test: `src/components/brand/brand.test.tsx`
- Scratch: `<scratchpad>/brand.py` (Pillow is available)

**Interfaces:**
- Produces:
  - `BrandLogo({ variant: "horizontal" | "latin" | "symbol" | "wordmark"; tone?: "colour" | "reversed"; size?: number /* rendered width px */; className?: string; decorative?: boolean })`. It renders `next/image` with `src="/brand/<variant>-<tone>.png"` and alt "Tabayyun تبيُّن" (empty if `decorative`). It clamps `size` up to the minimum (symbol 32, horizontal/latin 160, wordmark 96) and uses `/brand/symbol-small.png` when the symbol is under 32. A 2x clear-space padding wrapper (0.1 × width each side, from dot width ≈ 5% of logo width).
  - `BrandDivider({ className?: string })`: a decorative image of the divider, `aria-hidden`.
  - `BrandPattern({ tone: "light" | "dark"; className?: string })`: an `aria-hidden` absolutely positioned background div using `/brand/pattern-<tone>.png`, `background-size: 800px auto`, `pointer-events-none`.

- [ ] **Step 1:** `brand.py` takes the DOCX path and an output dir. It extracts `word/media/*.png` into a fresh scratch dir. View each image and map it to a name: `horizontal-colour`, `horizontal-reversed`, `horizontal-mono`, `latin-colour`, `stacked-colour`, `wordmark-colour`, `symbol-colour`, `symbol-reversed`, `symbol-small`, `divider`, `pattern-light`, `pattern-dark`. Skip the clear-space diagram and the in-use board. Hints: the 1400×610 images are the horizontal logos, 1400×368 is Latin, 554×900 stacked, 1400×33 divider, 1600×534 the patterns, 600×600 the symbols.
- [ ] **Step 2:** For every logo (not the patterns), write a transparent copy: compute alpha from the distance to the flat background colour (white or Ink 23,25,28), un-premultiply the edge pixels, and leave fully-logo pixels untouched. Resize to ≤ 2× the largest rendered size (horizontal 640 w, Latin 640 w, symbol 128, small 64). Favicon: 32 px and 180 px from `symbol-small`. Save into `public/brand/`. Keep the originals out of the repo.
- [ ] **Step 3: Write the failing test** `brand.test.tsx`:
  - `BrandLogo variant="symbol" tone="reversed" size={40}` gives an img whose src contains `symbol-reversed`, whose alt contains "Tabayyun", and whose width is 40.
  - `size={20}` gives a src containing `symbol-small`.
  - `variant="horizontal" size={100}` gives a width of 160 (clamped).
  - `decorative` gives `alt=""`.
  - `BrandPattern` has `aria-hidden="true"`.
- [ ] **Step 4:** Run the test. Expected: FAIL (module missing).
- [ ] **Step 5:** Implement the components to the interfaces. In `layout.tsx`, set `metadata.title = "Tabayyun | تبيُّن"` and `metadata.icons = { icon: "/brand/favicon-32.png", apple: "/brand/apple-touch-icon.png" }`.
- [ ] **Step 6:** Run the test (PASS), then the gate (PASS).
- [ ] **Step 7:** Commit `feat(ui): Tabayyun brand assets and brand components`.

### Task 3: Product name and Arabic grammar

**Files:**
- Modify: `src/messages/platform/{en,ar}.json`, `src/features/{data-intelligence,discovery,watch-me-work}/messages/{en,ar}.json` (values only)
- Modify: `src/features/platform/tests/dashboard.test.tsx:239` (expected heading becomes "Welcome to Tabayyun")
- Test: `src/messages/brand-name.test.ts` (new)

- [ ] **Step 1: Write the failing test:** it globs every `messages/**/*.json` and `features/*/messages/*.json` under `src`, and asserts no value contains `Tali'a`, `Talia` or `طليعة`. It also asserts `platform.app.name` is `"Tabayyun"` in EN and `"تبيُّن"` in AR.
- [ ] **Step 2:** Run it. Expected: FAIL, listing about 15 EN and 15 AR strings.
- [ ] **Step 3:** EN: replace the name, and rephrase only where "Tabayyun" needs no article change. AR: replace and fix agreement to masculine, and drop or replace attached letters. Use «تبيُّن» as a masculine subject (يحاور، يفحص، يكتب، يتنبأ). For example, «تحاور طليعة فريقك» → «يحاور تبيُّن فريقك», «الصفحة الرئيسية لطليعة» → «الصفحة الرئيسية لتبيُّن», and «ستفحصها «طليعة»» → «سيفحصها تبيُّن». Change no other words. Keep a list of every AR string with its before and after for the PR.
- [ ] **Step 4:** Update `dashboard.test.tsx:239`. Run the new test and the gate. Expected: PASS.
- [ ] **Step 5:** Commit `style(ui): rename product to Tabayyun in UI strings`.

### Task 4: Shared components restyle (WBS 6.2.3)

**Files:**
- Modify (presentation only): `src/components/ui/{button,badge,input,select,textarea,tabs,dialog,sheet,sonner}.tsx`, `src/components/shared/*.tsx`

**Interfaces:**
- Consumes: Task 1 tokens (`shadow-card`, `copper`, `verdigris`).
- Produces: unchanged component APIs. A new class convention for later tasks: cards use `rounded-lg border border-border bg-surface shadow-card`; card header row uses `flex items-center justify-between gap-3 border-b border-border px-5 py-4`.

- [ ] **Step 1:** Restyle in this order, checking the gate after each group: (a) button, badge, input/select/textarea; (b) MetricCard, StatusBadge, AiBadge, SimulatedBanner, ProgressBar, Skeleton; (c) DataTable, EmptyState (small `BrandPattern tone="light"` tile at 40% opacity behind the icon, not behind text), ErrorState, FileDropzone; (d) Stepper (baseline line with diamond markers: done = filled `bg-copper` rotated square, current = `bg-primary` with a single `animate-in zoom-in` pulse, upcoming = border only; label text stays below), HumanApprovalPanel, ConfirmDialog, dialog, sheet, tabs, sonner.
- [ ] **Step 2:** Rules for every edit: keep the props, the exported names, ARIA roles, labels and test ids; keep every class the tests assert (`text-error`, `border-error`, `text-warning`, `end-0`, `rtl:slide-in-from-left`, `text-right` in DataTable numeric cells); add `tabular` to numbers; MetricCard value `text-[28px] font-semibold tabular`; button `h-9 rounded-md active:scale-[0.98] transition`.
- [ ] **Step 3:** Run the gate. Expected: PASS (the report snapshot tests may change only if a shared component used inside the report changed markup; review the diff, then `pnpm vitest -u src/features/discovery/tests/report.test.tsx` only if the change is purely classes).
- [ ] **Step 4:** Commit `style(ui): restyle shared components`.

### Task 5: App shell, Mosaic-style (WBS 6.2.4)

**Files:**
- Modify: `src/components/layout/{Sidebar,Header,AppShell,ModuleShell,Breadcrumbs,MobileNav,LanguageSwitch,ThemeSwitch}.tsx`, `src/components/shared/{AgentActivityDrawer,AgentEventItem}.tsx`
- Modify: `src/messages/platform/{en,ar}.json` (add `nav.groups.workspace` "Workspace" / «مساحة العمل», `nav.groups.automate` "Automate" / «الأتمتة»)
- Test: `src/features/platform/tests/shell.test.tsx` (add cases)

**Interfaces:**
- Consumes: `BrandLogo` (Task 2).
- Keeps: `navItems` export, `isActivePath`, `SidebarProps`, `SidebarVariant` unchanged. Grouping is done in render: `dashboard` and `projects` go under the workspace group, `automations` under automate, and `settings` is pinned to the bottom.

- [ ] **Step 1: Write the failing tests:**
  - The sheet-variant Sidebar shows the texts "Workspace" and "Automate".
  - The sidebar contains an img with alt containing "Tabayyun" whose src contains `symbol-reversed`.
  - The active link has a child element with class `bg-verdigris`, the indicator.
- [ ] **Step 2:** Run them. Expected: FAIL.
- [ ] **Step 3:** Implement the spec's §4 design:
  - **Sidebar.** Brand block with `BrandLogo variant="symbol" tone="reversed" size={36}` and the app name as text (`label` classes). Group labels `text-[11px] font-semibold uppercase tracking-wider text-sidebar-foreground/50`, `sr-only` in the rail. Active item `bg-sidebar-foreground/10 text-sidebar-foreground` with an `absolute inset-y-1 start-0 w-1 rounded-full bg-verdigris` indicator. Settings goes in a bottom block above the collapse button.
  - **Header.** `sticky top-0 z-30 border-b border-border bg-surface/95`; icon buttons share `size-9 rounded-md hover:bg-accent`.
  - **ModuleShell.** Page title block (h1 `text-display`, description `text-muted`, actions at the end) followed by a hairline: `h-px bg-border` with two `size-1.5 rotate-45 bg-copper` diamonds at the end.
  - **Content.** Wrapper `mx-auto max-w-content px-4 tablet:px-6 desktop:px-8 py-6`, with `animate-in fade-in slide-in-from-bottom-1 duration-300`.
  - **Drawer.** Header with the symbol, and events on a timeline (`border-s border-border`, diamond marker per event in the status colour). The status text stays.
- [ ] **Step 4:** Run the new tests and the gate. Expected: PASS (including the RTL physical-utility test).
- [ ] **Step 5:** Commit `feat(ui): Mosaic-style app shell with Tabayyun branding`.

### Task 6: Landing and dashboard (WBS 6.3.1, 6.3.2)

**Files:**
- Modify (presentation only): `src/features/platform/components/landing/*.tsx`, `src/app/page.tsx`, `src/features/platform/components/dashboard/*.tsx`, `src/app/dashboard/page.tsx`

- [ ] **Step 1: Landing.**
  - **Navbar.** White surface with `BrandLogo variant="latin"` in EN and `variant="horizontal"` in AR (read the locale with `useLocale`), size 160.
  - **Hero.** Section `bg-sidebar text-sidebar-foreground` (Ink in both themes) with the reversed horizontal logo at 200 and the headline in Paper. The tagline uses `text-copper` (large text on Ink is allowed). `BrandPattern tone="dark"` fills the end-side 40%, never behind the text. The CTA uses `bg-verdigris text-[#17191C]` in both themes (on Ink).
  - **Feature blocks.** Cards.
  - **HowItWorks.** A horizontal baseline (`h-0.5 bg-text`) with five numbered diamond stops, vertical at < 768 px.
  - **Saudi rules.** A table card.
  - **Footer.** On Ink.
- [ ] **Step 2: Dashboard.** A 12-column grid:
  - `DashboardMetrics`: 4 cards spanning 3 columns each (6 at tablet, 12 at mobile).
  - `ProjectList`: spans 8. `RecentActivity`: spans 4, as a timeline.
  - `PendingReviews` and `WorkflowsTile`: span 6 each.
  - Every card gets a header row. Cards stagger in with `style={{ animationDelay: \`${i*40}ms\` }}`.
- [ ] **Step 3:** Gate (landing and dashboard tests must pass unchanged). Expected: PASS.
- [ ] **Step 4:** Commit `style(ui): landing and dashboard redesign`.

### Task 7: Discovery pages (WBS 6.4.1–6.4.4)

**Files:** `src/features/discovery/components/{new-project,interview,problem,feasibility,report,shared}/**` (presentation only)

- [ ] **Step 1: Interview.**
  - Two panes, `desktop:grid-cols-[3fr_2fr]`.
  - Agent bubbles: `bg-accent text-accent-foreground rounded-lg rounded-ss-sm`, aligned start, with a small symbol avatar.
  - User bubbles: `bg-primary text-primary-foreground rounded-lg rounded-se-sm`, aligned end.
  - The live problem panel is a sticky card. The AiBadge stays visible.
- [ ] **Step 2: Problem.** Sectioned card with the approval panel at the bottom. Use the `ProblemScreen.tsx` `bg-primary-dark` block as it is, now Ink/Paper.
- [ ] **Step 3: Feasibility.** The decision card shows an icon (`CheckCircle2` / `XCircle` / `HelpCircle`) plus a label plus a tinted border (success, error, warning). Baseline rows in the metrics table are marked with a "Baseline" badge.
- [ ] **Step 4: Report.** Put `BrandDivider` between sections. Keep the print stylesheet, and use plain white with Ink text inside `@media print`. Check the print preview in EN and AR (3–5 A4 pages).
- [ ] **Step 5:** Run the gate. Review the report snapshot diff: it must contain markup and class changes only, no text changes. Then update with `-u` for that file.
- [ ] **Step 6:** Commit `style(ui): discovery pages redesign`.

### Task 8: Data Intelligence pages (WBS 6.5.1–6.5.3)

**Files:** `src/features/data-intelligence/components/{sources,shell,quality,cleaning}/**`, `src/app/projects/[id]/cleaning/page.tsx` (presentation only; skip the unused placeholder quality files listed in `audit.md`)

- [ ] **Step 1: Sources.** File cards with a state chip (queued, uploading, uploaded, failed), each with an icon and text.
- [ ] **Step 2: Quality.** The score card has a large tabular number, the prototype label and the formula. Dimension bars are thin primary bars. Severity is shown as text plus colour.
- [ ] **Step 3: Cleaning.** Changed cells get `bg-warning/10` plus a leading `◆` glyph (`aria-hidden`; there's a cell `title` and an sr-only "changed" text if not already present). The script viewer stays LTR mono.
- [ ] **Step 4:** Run the gate. Expected: PASS.
- [ ] **Step 5:** Commit `style(ui): data intelligence pages redesign`.

### Task 9: Watch Me Work pages (WBS 6.6.1, 6.6.2, 6.6.3, 6.6.5)

**Files:** `src/features/watch-me-work/components/{workspace,new,input,analysis,lab,results}/**`, `states.tsx` (presentation only)

- [ ] **Step 1: Workspace.** Cards. In the input studio, the mode toggles become selectable cards with `aria-pressed` kept, a `ring-2 ring-primary` selected state and the privacy notice in warning style.
- [ ] **Step 2: Analysis.** The step list is a vertical baseline with diamond markers. Certainty is shown as both a marker style and text: observed = filled, inferred = outline plus "Inferred" text, confirmed = filled plus a check icon. The repetition badge has a count.
- [ ] **Step 3: Lab and results.** Code and logs use `bg-sidebar text-sidebar-foreground` mono, LTR. Measured and estimated values stay in separate labelled cards.
- [ ] **Step 4:** Run the gate (input-combos, input-studio, annotations, analysis, analysis-media, lab and results tests). Expected: PASS.
- [ ] **Step 5:** Commit `style(ui): Watch Me Work pages redesign`.

### Task 10 (P1, drop first if late): Projects, settings, integration, opportunities

**Files:** `src/features/platform/components/{projects,settings}/**`, `src/app/{projects,settings}/page.tsx`, `src/features/data-intelligence/components/integration/**`, `src/features/watch-me-work/components/opportunities/**`

- [ ] **Step 1:** Apply the card, header and table conventions from Task 4. Integration confidence is shown as a percentage plus a bar. Opportunity estimates keep their "Estimate" label.
- [ ] **Step 2:** Run the gate. Expected: PASS.
- [ ] **Step 3:** Commit `style(ui): projects, settings, integration and opportunities`.

### Task 11: QA, documentation and submission (WBS 6.7.x, 6.8.x)

**Files:**
- Create: `docs/ui-design/screenshots/after/*.png`, `docs/ui-design/before-after.md`, `docs/ui-design/qa.md`, `docs/ui-design/README.md`, `docs/ui-design/brand-guidelines.md`, `docs/ui-design/21st-components.md`

- [ ] **Step 1:** Run `shots.mjs` into `after/`, with the same routes and modes as Task 0. Also capture 375 px for every route.
- [ ] **Step 2: Checks**, each recorded in `qa.md` as pass or fail plus a note:
  - Every route in EN and AR, and in light and dark.
  - 1280, 1024, 768 and 375 px: no page-level horizontal scroll (`document.documentElement.scrollWidth <= innerWidth` asserted in `shots.mjs`).
  - Keyboard pass: focus is visible on the shell, a form and a dialog.
  - Reduced motion is respected.
  - `grep` for the old green hex values (`0E6B5A`, `5CC9B0`, `DCEFE9`) across `apps/web/src` finds nothing.
- [ ] **Step 3: Regression.**
  - Run the gate plus `pnpm build`.
  - Walk Demos A, B and C in mock mode.
  - Do a short API-mode check: dashboard loads and one interview turn works.
  - Run `git diff --stat origin/feature/deploy...HEAD -- apps/api apps/web/src/contracts apps/web/src/lib '*services*' '*hooks*' '*store*' '*mocks*'`. Expected: empty.
- [ ] **Step 4: Docs.**
  - `before-after.md`: image pairs.
  - `README.md`: tokens, component conventions, brand components, decisions, pages that only got tokens.
  - `brand-guidelines.md`: guide rules mapped to UI rules.
  - `21st-components.md`: Mosaic Lite link, its licence (GPL-3, used as reference only), and why it was chosen.
- [ ] **Step 5:** Commit, push, and open a PR to `develop`. Body: summary, the Arabic string before/after list from Task 3, links to the docs, gate and build results, and the line `🤖 Generated with [Claude Code](https://claude.com/claude-code)`.
