# Pawn Cyberpunk for KDE Plasma 6

A KDE Plasma 6 theme in the style of the Pawn Portal's Cyberpunk skin: black glass, hairline neon cyan, a little hot pink, notched corners, the 28px grid, and monospace for anything a machine wrote.

The style itself is in [`style/CYBERPUNK.md`](style/CYBERPUNK.md) (spec) and [`style/tokens.json`](style/tokens.json) (values). Every theme file is generated from those tokens by `build.py`, which uses only the Python standard library plus `rsvg-convert` for the PNGs.

## Layers

| Layer | Installed to | Notes |
|---|---|---|
| Colour scheme `PawnCyberpunk` (+ `PawnCyberpunkLight`) | `~/.local/share/color-schemes` | Every KDE app |
| Plasma theme `pawn-cyberpunk` | `~/.local/share/plasma/desktoptheme` | Panels, popups, tooltips, task states. Elements it doesn't draw come from the stock theme. |
| Window decoration (Aurorae) `PawnCyberpunk` | `~/.local/share/aurorae/themes` | Neon frame and glow when active, steel when inactive, notched title bar |
| Kvantum `PawnCyberpunk` | `~/.config/Kvantum` | Qt widget style. Needs `kvantum` installed. |
| Konsole `PawnCyberpunk` | `~/.local/share/konsole` | Scheme and profile |
| Wallpaper `PawnGrid` | `~/.local/share/wallpapers` | Grid, scanlines and vignette |
| Splash and global theme `org.pawn.cyberpunk` | `~/.local/share/plasma/look-and-feel` | One click in System Settings → Global Theme. Leaves your panel layout alone. |
| SDDM login `pawn-cyberpunk` | `/usr/share/sddm/themes` | System-wide. You run the sudo commands yourself. |

## Install

Requires KDE Plasma 6 on Arch or Manjaro (`pacman`). Other distributions work too, but you have to install the dependencies yourself.

```bash
git clone <this repo> pawn-cyberpunk-kde && cd pawn-cyberpunk-kde
make deps-install   # optional: sudo pacman -S --needed for anything missing
make install        # check deps, build, install into your home, apply every layer
make sddm-install   # optional: login screen (sudo)
```

`make install` needs no root. Missing optional pieces (Kvantum, the JetBrains Mono Nerd Font, Papirus icons, ImageMagick) don't stop it: that layer is skipped, or KDE falls back to a default. Run `make deps` to see what's missing.

## Wallpaper command

`make install` also puts `pawn-wallpaper` in `~/.local/bin` (`make bin-install` does only that; `BINDIR=...` to change the folder).

```bash
pawn-wallpaper                  # set the Pawn grid as the background on every screen
pawn-wallpaper --stylize        # turn your current wallpaper into the Pawn style
pawn-wallpaper --stylize IMAGE  # ... or any image
pawn-wallpaper --restore        # back to the wallpaper you had before
```

`--stylize` maps the image through the Pawn cyan ramp, then adds the grid, scanlines, vignette and the `// PAWN` mark. It renders at your largest screen's size into `~/.local/share/pawn-cyberpunk-kde/styled/`. Options: `--strength 0..1` (how much of the grade; default 0.85), `--no-mark`, `--size WxH`, `--no-apply` (render only). Running it again on a stylized wallpaper restyles the original, so the effect doesn't stack.

## Other targets

```bash
make help
make apply LAYERS="colors plasma"   # apply some layers only
make restore        # back to the settings saved before the first apply
make uninstall      # restore, then remove the installed files
make status
make sddm-preview   # try the login screen in a window
make sddm-uninstall
make check          # all SVGs valid, build reproducible
make compare        # drift report against ../pawnai/portal (read-only)
```

`apply` saves your current settings to `~/.local/state/pawn-cyberpunk-kde/previous.json` the first time it runs. `restore` applies them again: colour scheme, widget style, Plasma theme, window decoration, splash, Konsole default profile, fixed font, Kvantum theme and wallpaper.

Apply layers: `colors plasma kvantum aurorae konsole fonts wallpaper splash`.

Kvantum installed later: `make apply LAYERS=kvantum`, then restart your Qt apps.

Previews without changing anything:

```bash
ksplashqml org.pawn.cyberpunk --test
python3 tools/gallery.py        # every Qt widget and state in one window (needs PySide6)
make sddm-preview
```

## Keeping in step with the portal

`make compare` (`tools/compare_portal.py`) reads the portal's `theme.ts` and `styles.css` from `../pawnai/portal/src` and lists any value that differs from `tokens.json`. It only reads: it changes nothing in pawnai, and pawnai does not depend on this repository.

## Layout

```
style/        tokens.json + CYBERPUNK.md (the extracted style)
pawnkde/      one module per layer; svgframe.py is the shared 9-slice generator
templates/    QML for the splash and SDDM (@@placeholders@@ filled from tokens)
tools/        kde.py (install/apply/restore), compare_portal.py
build.py      python build.py [layer ...]
```
