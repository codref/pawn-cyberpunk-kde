# Pawn Cyberpunk: style spec

This is a dark, neon look that reads like an operator's console: black glass, hairline cyan rules, a little hot pink, and monospace for anything a machine wrote. It comes from the Pawn Portal's Cyberpunk skin and the Brainmap corkboard. The values live in [`tokens.json`](tokens.json); this page explains how to use them.

## Principles

1. **Cyan is a line, not a fill.** Neon cyan (`#5ce1ff`) draws rules, focus rings, active indicators, links and icons. A surface that needs colour and a white label uses deep cyan (`#0c6a80`), which reaches 6.2:1 against white.
2. **Glow only on what is live.** Neon glow (4–12px blur of the accent) goes on the focused, selected or active element. Resting elements get hairlines only. If everything glows, nothing does.
3. **Hot pink is a signal.** `#ff4d9a` marks unread items, badges, the selection tint and the `//` label prefix. Use it sparingly.
4. **Machine text is monospace.** Labels, counts, ages, keys, badges, tags and the brand use JetBrains Mono. Body text stays in the UI sans.
5. **Square, with one cut corner.** Radii are 0 (2px at most). A control has its top-right corner cut by 8px (opposite corners on segmented controls), and a card by 14px.
6. **Texture stays below 5%.** A 28px grid, 3px scanlines and a radial vignette sit behind content and never compete with it.

## Tokens

### Surfaces (dark)
| Token | Value | Use |
|---|---|---|
| `void` | `#050403` | Board, splash and login background |
| `page` | `#070b10` | Window and page background, header bar |
| `panel` | `#0d141c` | Tab bar, side panels, buttons, title bars |
| `card` | `#141a22 → #10151c` (135°) | Cards and raised blocks |
| `raised` | `#10202c` | User bubble, input wells |

### Ink
| Token | Dark | Light |
|---|---|---|
| text | `#e7f4fb` | `#102028` |
| muted | `#b4dceb` at 72% | `#071e28` at 62% |
| dim | `#8fa3b8` | — |
| neon (rule/focus) | `#5ce1ff` | `#0c6a80` |
| hot (signal) | `#ff4d9a` | `#c2185b` |
| folder | `#ffc35a` | `#a8620a` |

### Alphas over neon (dark)
border 0.28 · hover 0.06 · active 0.14 · drop 0.16 · chip 0.10 · code 0.08

### Swatches
| Key | Dark (neon pins) | Light (inks) |
|---|---|---|
| neon | `#5ce1ff` | `#0b8fae` |
| ice | `#3dfff0` | `#00a39a` |
| toxic | `#3dffb0` | `#0f9e74` |
| volt | `#ffd23f` | `#c99700` |
| ember | `#ff9e3d` | `#e07000` |
| red | `#ff3b5c` | `#d81b45` |
| hot | `#ff4d9a` | `#c2185b` |
| violet | `#b98cff` | `#7c4dff` |
| steel | `#8aa4b4` | `#5b7282` |

Gradients pair these: synthwave (hot→violet), glacier (neon→ice), acid (toxic→volt), sunset (ember→hot), night city (violet→neon), blackwall (`#0d141c`→red→violet).

### Status fills (white label)
positive `#0f9e74` · negative `#d6245e` · warning `#c77a00` · info `#0c6a80`

### Carbon variant

A lower-contrast reading variant (`variants.carbon` in tokens.json) keeps every recipe below and swaps only the dark values: graphite surfaces (`#171717` void, `#1f1f1f` page, `#262626` panel, `#303030` raised), neutral ink (`#e2e2e2` text, `#bdbdbd` muted, `#8f8f8f` dim), softened accents (neon `#6fd2ea`, hot `#ee6aa0`, fill `#14687a`) and a slightly stronger border alpha (0.32) so hairlines still read on grey. It is not part of the portal; `compare_portal.py` ignores it.

## Component recipes

- **Row / list item:** 2px radius. On hover, an inset 1px hairline at neon 30%. When selected, a gradient from neon 16% to transparent over 85% of the width, an inset 2px neon left bar, and (dark only) an 8px neon text glow.
- **Tab:** the panel surface. The active tab gets a 2px neon bar on its edge. A busy tab gets a 2px bar along its top with a neon gradient sweeping across it every 1.6s; with reduced motion it is a solid bar.
- **Segmented control:** a 0-radius track filled with neon 5%, a hairline border, and opposite corners cut by 8px. The active segment is filled with neon 14%, with an inset 2px bottom bar and a 12px glow at neon 30%. Labels are mono, UPPERCASE, tracked 0.08em, about 0.7rem.
- **Section label:** mono, neon at 85% opacity, tracked 0.14em, with a hot-pink `//` prefix.
- **Tag:** mono, transparent background, neon text, written `[#tag]` with brackets at 55% opacity.
- **Badge / count:** mono, hot pink, a 1px border in the current colour, 0 radius. In a header it is a solid hot fill with an 8px hot glow.
- **Header bar:** the page surface, a 1px neon bottom rule, and a `0 1px 12px` glow at neon 28%. The brand is mono, UPPERCASE, tracked 0.22em, with the mark in neon and a 10px glow.
- **Card (board):** a 135° gradient between the card colours, a 1px border at pin 45%, a 14px top-right notch, a `0 10px 22px #000a` drop shadow, and a 3px inset left bar in the pin colour. Selected: scale 1.04, a 24px glow in the pin colour, and the card straightens.
- **Focus:** a 2px neon outline with a 2px offset.
- **Text selection:** hot at 45%.
- **Scrollbar:** invisible at rest; a square thumb at neon 55% on hover.
- **Drag ghost:** page surface, neon text, a 1px neon border, mono, and a 10px neon glow.

## Texture recipes

- **Grid:** 1px lines every 28px in both directions, neon at 4.5% on dark and deep cyan at 6% on light.
- **Scanlines:** 1px black at 3% every 3px.
- **Board:** a radial gradient from `#1a120c` at the centre to `#0b0907` at 55% and `#050403` at the edge, with a vignette on top.

## Provenance

These values were copied from the Pawn Portal repository (`pawnai/portal/src`):

- `lib/theme.ts`: `CYBER_BRAND`
- `styles.css`: `:root` / `body.body--dark` swatches (`--pawn-sw-*`), and `body.pawn-skin-cyberpunk*` from the "Cyberpunk skin" block to the end of "Cyberpunk: chrome details"
- `lib/palette.ts`: swatch keys and gradient pairs
- `components/brainmap/BrainCard.vue`, `BrainBoard.vue`, `StringLayer.vue`: card, cork and string colours

`tools/compare_portal.py` reads those files (read-only) and reports any value that has drifted from `tokens.json`.
