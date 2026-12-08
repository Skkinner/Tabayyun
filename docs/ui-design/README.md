# Tabayyun UI redesign (M5, WBS 6.x)

Presentation-layer redesign of `apps/web`: brand identity from the Tabayyun Brand Identity Guide, a
Mosaic-style layout, and consistent components across all pages. No backend, API, contract, hook,
store, service, mock, route or package change (checked with `git diff --stat`, see [qa.md](qa.md)).

- [audit.md](audit.md): state before the redesign
- [before-after.md](before-after.md): screenshot pairs
- [brand-guidelines.md](brand-guidelines.md): brand guide rules and how the UI applies them
- [21st-components.md](21st-components.md): the reference template and why it was chosen
- [qa.md](qa.md): checks and results

## Tokens (`src/styles/tokens.css`)

Token names did not change. Only their values did, so every component picked up the brand
automatically. Two tokens were added: `--color-copper` and `--color-verdigris`, plus `--brand-pattern`.

| Token | Light | Dark |
|---|---|---|
| background | Paper `#F6F1E8` | Ink `#17191C` |
| surface | white | Ink |
| text | Ink | Paper |
| primary | Deep Copper `#9A5428` | Verdigris `#3CC6B0` |
| accent | Sand `#E9DCC6` | `#2B2E33` |
| sidebar | Ink | Ink |
| copper / verdigris | `#C0733F` / `#3CC6B0` | same |

Status colours (success, warning, error, info) were tuned so that every text pair passes WCAG AA.
`src/styles/tests/tokens.test.ts` enforces the palette and the contrast.

Typography: IBM Plex Sans Arabic for English and Arabic, IBM Plex Mono for code. Bricolage was removed.

## Brand components (`src/components/brand`)

| Component | Use |
|---|---|
| `BrandLogo` | Supplied PNG logos only (`public/brand`). Variants: horizontal, latin, symbol, wordmark. It enforces the minimum sizes and switches to the small-cut symbol below 32 px. Reversed artwork exists only for horizontal and symbol. |
| `BrandDivider` | The guide's nib-angled line with two copper dots, drawn in CSS so it follows the theme. Used between report sections. |
| `BrandPattern` | The dot pattern, as background only. `tone="auto"` follows the theme. Never placed behind text or the logo. |

Theme-switched content uses `.theme-light-only` / `.theme-dark-only` (in `globals.css`). Tailwind's
`dark:` variant covers only the theme cookie, not the "System" setting, so don't use it to swap brand artwork.

## Component conventions

- **Cards:** `rounded-lg border border-border bg-surface`. Every bordered surface gets the card
  shadow from one rule in `globals.css`.
- **Page header:** AppShell renders the title, description and actions, then a hairline with two copper diamonds.
- **Sidebar:** grouped into Workspace and Automate, with Settings pinned at the bottom. The active item has a Verdigris bar.
- **Timelines** (agent drawer, recent activity, How it works, WMW steps): a baseline with diamond markers.
  Status stays in text, and colour is never the only cue.
- **Code and scripts:** Ink blocks, LTR, mono.
- **Default border colour** is the `border` token, set globally.
- **Motion:** short fades and slides (150–500 ms). `prefers-reduced-motion` turns them off.

## Decisions worth knowing

- The data and WMW modules used classes that were not tokens: `bg-muted` as a surface,
  `text-muted-foreground`, `text-destructive`, `bg-card`, and raw Tailwind reds, ambers and greens.
  They were mapped to tokens, which also fixed dark mode on those pages.
- The report print sheet now prints white with Ink text in every theme, and no longer prints the sidebar.
- The UI name is Tabayyun / تبيُّن. In Arabic it is grammatically masculine, so the Arabic strings were
  updated (list in the PR). Mock fixtures, backend prompts and generated text still say Tali'a; that is outside M5 scope.
- Every judgement call made during the build is listed in the PR under "Rulings".

## Pages that only got tokens and shared components

New project, Problem statement, Projects, Settings, Opportunities and Results: no layout change, the
restyle comes from the tokens, shared components and card convention.
