# Brand guide → UI rules

Source: Tabayyun Brand Identity Guide (PDF/DOCX). Section numbers refer to the guide.

| Guide rule | UI rule | Where |
|---|---|---|
| §4 Use only the supplied logo files; no effects, recolouring or redrawing | `BrandLogo` serves the PNGs extracted from the guide (`public/brand`). Transparency was recovered without changing any colour. No CSS filters on logos. | `components/brand/BrandLogo.tsx` |
| §4 Clear space = 2x the dot | `clearSpace` pads 8.8% of the logo width. Turned off only where the surrounding layout already gives more room (navbar, sidebar). | BrandLogo |
| §4 Minimum sizes: symbol 32 px, horizontal/latin 160 px, stacked 96 px | Enforced in code; below 32 px the small-cut symbol is used. | BrandLogo |
| §4 Reversed logo on Ink only | Reversed artwork appears only on Ink: the sidebar, hero, footer, drawer and chat avatar tiles. | Sidebar, Hero, Footer |
| §5 Ink, Copper, Deep Copper, Paper, Sand, Verdigris | These six are the only brand colours. Status colours are the semantic set only. | `tokens.css` |
| §5 Copper for graphics and large text only | Copper is used for diamonds, dots, the divider and the hero eyebrow on Ink (4.8:1). Body text and buttons use Deep Copper. | tokens, globals |
| §5 Never Copper on Sand | Sand surfaces carry no copper elements. The chat avatar sits outside the Sand bubble. | ChatPanel |
| §5 Verdigris only on Ink | Verdigris is the dark-theme primary and the sidebar indicator, where the background is Ink. The light-theme hero CTA is on the Ink hero. | tokens, Sidebar, Hero |
| §6 IBM Plex Sans Arabic (Latin and Arabic) | One family for both languages; Plex Mono for code. | `fonts.ts`, `globals.css` |
| §7 Divider: angled line plus two dots | `BrandDivider` between report sections; the hairline with two diamonds under page titles. | ReportSection, AppShell |
| §7 Pattern as background only | `BrandPattern` on the end side of the hero and on first-time empty states; never behind text. | Hero, EmptyState |
| §7 Dots and baseline as graphic language | Timelines use a baseline with diamond stops (agent drawer, activity, How it works, WMW steps). | several |
| Accessibility (all text) | Every text and background pair passes WCAG AA, tested. Status is always text plus colour. | `tokens.test.ts` |
