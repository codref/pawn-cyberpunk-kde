"""Kvantum widget style `PawnCyberpunk`: notched controls, hairlines, lit indicators.

Frame part sizes in the SVG equal the `frame.*` sizes in the kvconfig; both
come from FRAME so they cannot drift.
"""
from __future__ import annotations

from .common import Out, mix
from .svgframe import Frame, Paint, Sheet, _glow, _n, add_frame, kvantum_names

NAME = "PawnCyberpunk"
STATES = ("normal", "focused", "pressed", "toggled", "disabled")
# Popup shadow thickness. Without our own `<element>-shadow-*` tiles Kvantum
# falls back to its default grey, rounded shadow (a thick grey border).
SHADOW = 8
MENU_FRAME = 8  # frame.* of [Menu]
TOOLTIP_FRAME = 6  # frame.* of [ToolTip]


def _icon(sheet: Sheet, eid: str, w: int, h: int, inner: str) -> None:
    sheet.add_raw(
        f'<g id="{eid}"><rect x="0" y="0" width="{w}" height="{h}" fill="#000" fill-opacity="0.004"/>{inner}</g>',
        w + 4,
        h,
    )


def build(t: dict, out: Out) -> None:
    d = t["dark"]
    s, a = d["surface"], d["accent"]
    neon, hot = a["neon"], a["hot"]
    sw = t["swatch"]["dark"]
    steel = sw["steel"]
    text = d["ink"]["text"]
    panel, page = s["panel"], s["page"]
    btn_bg = mix(neon, panel, 0.06)
    sh = Sheet()

    def frames(prefix: str, corner: int, specs: dict[str, dict], notch: int = 0, notched=("topright",)) -> None:
        for state, spec in specs.items():
            f = Frame(corner=corner, mid=4, notch=notch, notched=notched, **spec)
            add_frame(sh, f, kvantum_names(f"{prefix}-{state}"), hints=False)

    P = Paint
    bottom = lambda c=neon, w=2: {"bottom": (P(c), w)}  # noqa: E731
    left = lambda c=neon, w=2: {"left": (P(c), w)}  # noqa: E731
    top = lambda c=neon, w=2: {"top": (P(c), w)}  # noqa: E731

    # push buttons, combos, spin boxes
    frames("button", 6, {
        "normal": dict(fill=P(btn_bg), border=P(neon, 0.28)),
        "focused": dict(fill=P(mix(neon, panel, 0.12)), border=P(neon, 0.85)),
        "pressed": dict(fill=P(mix(neon, panel, 0.22)), border=P(neon), accents=bottom()),
        "toggled": dict(fill=P(mix(neon, panel, 0.16)), border=P(neon, 0.7), accents=bottom()),
        "disabled": dict(fill=P(panel), border=P(steel, 0.2)),
    }, notch=5)
    # tool buttons: invisible at rest
    frames("tbutton", 6, {
        "normal": dict(),
        "focused": dict(fill=P(neon, 0.08), border=P(neon, 0.45)),
        "pressed": dict(fill=P(neon, 0.2), border=P(neon, 0.8), accents=bottom()),
        "toggled": dict(fill=P(neon, 0.14), border=P(neon, 0.5), accents=bottom()),
        "disabled": dict(),
    }, notch=5)
    frames("lineedit", 6, {
        "normal": dict(fill=P(page), border=P(neon, 0.28)),
        "focused": dict(fill=P(page), border=P(neon), accents=bottom()),
        "disabled": dict(fill=P(panel), border=P(steel, 0.2)),
    }, notch=5)
    frames("tab", 4, {
        "normal": dict(fill=P(panel)),
        "focused": dict(fill=P(mix(neon, panel, 0.06))),
        "toggled": dict(fill=P(page), accents=top()),
        "disabled": dict(fill=P(panel)),
    })
    frames("tabframe", 4, {"normal": dict(fill=P(page), border=P(neon, 0.28))})
    frames("itemview", 3, {
        "normal": dict(),
        "focused": dict(fill=P(neon, 0.08), border=P(neon, 0.3)),
        "pressed": dict(fill=P(neon, 0.18), accents=left()),
        "toggled": dict(fill=P(neon, 0.14), accents=left()),
    })
    frames("menu", MENU_FRAME, {"normal": dict(fill=P(page), border=P(neon, 0.5))}, notch=6)
    # the highlighted item is drawn with a state Kvantum doesn't document
    # clearly; give focused, pressed and toggled the same lit row
    lit = dict(fill=P(neon, 0.14), accents=left())
    frames("menuitem", 3, {"focused": lit, "pressed": lit, "toggled": lit})
    frames("menubaritem", 3, {
        "focused": dict(fill=P(neon, 0.1)),
        "pressed": dict(fill=P(neon, 0.18), accents=bottom()),
        "toggled": dict(fill=P(neon, 0.18), accents=bottom()),
    })
    frames("tooltip", TOOLTIP_FRAME, {"normal": dict(fill=P(page), border=P(neon, 0.6))}, notch=5)
    frames("header", 3, {
        "normal": dict(fill=P(panel), accents={"bottom": (P(neon, 0.28), 1), "right": (P(neon, 0.12), 1)}),
        "focused": dict(fill=P(mix(neon, panel, 0.08)), accents={"bottom": (P(neon, 0.6), 1), "right": (P(neon, 0.12), 1)}),
        "pressed": dict(fill=P(mix(neon, panel, 0.16)), accents={"bottom": (P(neon), 2), "right": (P(neon, 0.12), 1)}),
        "toggled": dict(fill=P(mix(neon, panel, 0.1)), accents={"bottom": (P(neon), 2), "right": (P(neon, 0.12), 1)}),
    })
    frames("common", 3, {"normal": dict(border=P(neon, 0.2))})
    frames("group", 4, {"normal": dict(fill=P(neon, 0.02), border=P(neon, 0.2))}, notch=4)
    # focus is stateless in Kvantum: focus-top, focus-left, ...
    add_frame(sh, Frame(corner=2, mid=4, border=P(neon, 0.9)), kvantum_names("focus"), hints=False)
    frames("toolbar", 2, {"normal": dict(fill=P(panel), accents={"bottom": (P(neon, 0.2), 1)})})
    frames("scrollbarslider", 2, {
        "normal": dict(fill=P(neon, 0.35)),
        "focused": dict(fill=P(neon, 0.7)),
        "pressed": dict(fill=P(neon, 0.9)),
        "disabled": dict(fill=P(steel, 0.2)),
    })
    frames("scrollbargroove", 2, {"normal": dict(fill=P(neon, 0.03)), "disabled": dict()})
    frames("slider", 2, {
        "normal": dict(fill=P(neon, 0.2)),
        "toggled": dict(fill=P(neon)),
        "disabled": dict(fill=P(steel, 0.2)),
    })
    frames("progress", 3, {"normal": dict(fill=P(neon, 0.08), border=P(neon, 0.2))})
    frames("progress-pattern", 2, {
        "normal": dict(fill=P(neon), accents={"top": (P("#ffffff", 0.35), 1)}),
        "disabled": dict(fill=P(steel, 0.4)),
    })
    frames("statusbar", 2, {"normal": dict(fill=P(panel), accents={"top": (P(neon, 0.2), 1)})})
    frames("dock", 4, {"normal": dict(fill=P(panel), border=P(neon, 0.15))})
    frames("splitter-grip", 1, {"normal": dict(fill=P(neon, 0.15)), "focused": dict(fill=P(neon, 0.8))})

    # Popup glow: Kvantum draws `{frame element}-shadow-*` around menus and
    # tooltips, sized by `{element}-shadow-hint-{side}` and *_shadow_depth.
    # Kvantum paints each shadow strip (frame width + shadow depth) wide, scaled
    # by hint size / tile size. The hint must be depth/(frame+depth) of the tile,
    # or the glow is drawn over the popup's own frame and hides the hairline.
    for element, alpha, frame in (("menu", 0.22, MENU_FRAME), ("tooltip", 0.26, TOOLTIP_FRAME)):
        glow = Frame(mid=4, glow=P(neon, alpha), glow_size=SHADOW, glow_hint_prefix=f"{element}-shadow-")
        h = _n(SHADOW * SHADOW / (frame + SHADOW))
        hints = "".join(
            f'<rect id="{element}-shadow-hint-{side}" x="{60 + i * 12}" y="0" '
            f'width="{2 if side in ("top", "bottom") else h}" height="{h if side in ("top", "bottom") else 2}" '
            f'fill="#ff00ff" fill-opacity="0.01"/>'
            for i, side in enumerate(("top", "right", "bottom", "left"))
        )
        sh.add_raw(_glow(sh, glow, None, 0, 0) + hints, 120, SHADOW * 2 + 4)

    # Window interior: the portal's 28px grid, tiled (interior.x/y.patternsize)
    g = t["texture"]["grid_size"]
    ga = t["texture"]["grid_alpha_dark"]
    _icon(sh, "window-normal", g, g,
          f'<rect x="0" y="0" width="{g}" height="{g}" fill="{panel}"/>'
          f'<rect x="0" y="0" width="{g}" height="1" fill="{neon}" fill-opacity="{ga}"/>'
          f'<rect x="0" y="1" width="1" height="{g - 1}" fill="{neon}" fill-opacity="{ga}"/>')
    _icon(sh, "window-normal-inactive", g, g, f'<rect x="0" y="0" width="{g}" height="{g}" fill="{panel}"/>')

    # Indicators -----------------------------------------------------------
    def stroke(path: str, color: str, alpha: float = 1, width: float = 1.5) -> str:
        return (f'<path d="{path}" fill="none" stroke="{color}" stroke-opacity="{_n(alpha)}" '
                f'stroke-width="{width}" stroke-linecap="square" stroke-linejoin="miter"/>')

    arrows = {
        "up": "M2.5,7 L5,4.5 L7.5,7",
        "down": "M2.5,3.5 L5,6 L7.5,3.5",
        "left": "M6.5,2.5 L4,5 L6.5,7.5",
        "right": "M3.5,2.5 L6,5 L3.5,7.5",
    }
    shade = {"normal": (text, 0.8), "focused": (neon, 1), "pressed": (neon, 1), "toggled": (neon, 1), "disabled": (steel, 0.4)}
    for direction, path in arrows.items():
        for state, (c, al) in shade.items():
            _icon(sh, f"arrow-{direction}-{state}", 10, 10, stroke(path, c, al))
    spin = {"plus": "M2,5 H8 M5,2 V8", "minus": "M2,5 H8"}
    for kind, path in spin.items():
        for state, (c, al) in shade.items():
            for prefix in ("spin", "arrow"):
                _icon(sh, f"{prefix}-{kind}-{state}", 10, 10, stroke(path, c, al))
    for direction in ("left", "right"):
        for state, (c, al) in shade.items():
            _icon(sh, f"menuitem-{direction}-{state}", 10, 10, stroke(arrows[direction], c, al))
    tree = {"plus": arrows["right"], "minus": arrows["down"]}
    for kind, path in tree.items():
        for state, (c, al) in shade.items():
            _icon(sh, f"tree-{kind}-{state}", 10, 10, stroke(path, c, al))

    def box(edge: str, ea: float, fill: str | None, inner: str = "") -> str:
        out = f'<polygon points="0.5,0.5 12.5,0.5 15.5,3.5 15.5,15.5 0.5,15.5" fill="{page}" stroke="{edge}" stroke-opacity="{ea}"/>'
        return out + inner

    check_inner = lambda c: f'<polygon points="4,4 10,4 12,6 12,12 4,12" fill="{c}"/>'  # noqa: E731
    tri_inner = lambda c: f'<rect x="4" y="7" width="8" height="2" fill="{c}"/>'  # noqa: E731
    box_state = {"normal": (neon, 0.5), "focused": (neon, 1), "pressed": (neon, 1), "disabled": (steel, 0.3)}
    for state, (edge, ea) in box_state.items():
        mark = steel if state == "disabled" else neon
        _icon(sh, f"checkbox-{state}", 16, 16, box(edge, ea, None))
        _icon(sh, f"checkbox-checked-{state}", 16, 16, box(edge, ea, None, check_inner(mark)))
        _icon(sh, f"checkbox-tristate-{state}", 16, 16, box(edge, ea, None, tri_inner(mark)))
        ring = f'<circle cx="8" cy="8" r="7" fill="{page}" stroke="{edge}" stroke-opacity="{ea}"/>'
        dot = (f'<circle cx="8" cy="8" r="5.5" fill="{mark}" fill-opacity="0.18"/>'
               f'<circle cx="8" cy="8" r="3.5" fill="{mark}"/><circle cx="7" cy="7" r="1" fill="#ffffff" fill-opacity="0.8"/>')
        _icon(sh, f"radio-{state}", 16, 16, ring)
        _icon(sh, f"radio-checked-{state}", 16, 16, ring + dot)

    # slider handle: a notched chip with a lit centre line
    for state, (edge, ea) in {"normal": (neon, 0.8), "focused": (neon, 1), "pressed": (hot, 1), "disabled": (steel, 0.4)}.items():
        _icon(sh, f"slidercursor-{state}", 16, 16,
              f'<polygon points="2.5,2.5 10.5,2.5 13.5,5.5 13.5,13.5 2.5,13.5" fill="{page}" stroke="{edge}" stroke-opacity="{ea}"/>'
              f'<rect x="7" y="5" width="2" height="6" fill="{edge}" fill-opacity="{ea}"/>')

    out.write(f"Kvantum/{NAME}/{NAME}.svg", sh.render())
    out.write(f"Kvantum/{NAME}/{NAME}.kvconfig", _kvconfig(t))


def _kvconfig(t: dict) -> str:
    d = t["dark"]
    s, a = d["surface"], d["accent"]
    neon, hot = a["neon"], a["hot"]
    sw = t["swatch"]["dark"]
    text = d["ink"]["text"]
    muted = mix(d["ink"]["muted"], s["panel"], d["ink"]["muted_alpha"])
    disabled = mix(sw["steel"], s["panel"], 0.55)

    def section(name: str, element: str | None, frame: int, text_colors: dict | None = None,
                indicator: str | None = None, extra: str = "", interior: bool = True,
                margins=(2, 2, 4, 4), inherits: str | None = None) -> str:
        lines = [f"[{name}]"]
        if inherits:
            lines.append(f"inherits={inherits}")
        if element:
            lines += [
                "frame=true",
                f"frame.element={element}",
                f"frame.top={frame}", f"frame.bottom={frame}", f"frame.left={frame}", f"frame.right={frame}",
                f"interior={'true' if interior else 'false'}",
                f"interior.element={element}",
            ]
        if indicator:
            lines += [f"indicator.element={indicator}", "indicator.size=10"]
        tc = text_colors or {}
        for k in ("normal", "focus", "press", "toggle", "disabled"):
            if k in tc:
                lines.append(f"text.{k}.color={tc[k]}")
        mt, mb, ml, mr = margins
        lines += [
            f"text.margin.top={mt}", f"text.margin.bottom={mb}",
            f"text.margin.left={ml}", f"text.margin.right={mr}",
            "text.shadow=false", "text.iconspacing=4",
        ]
        if extra:
            lines.append(extra.strip())
        return "\n".join(lines) + "\n"

    std = {"normal": text, "focus": neon, "press": neon, "toggle": neon, "disabled": disabled}
    head = f"""# Pawn Cyberpunk Kvantum theme. Generated by build.py from style/tokens.json.
[%General]
author=Pawn
comment=Black glass, hairline neon, notched corners
x11drag=menubar_and_primary_toolbar
alt_mnemonic=true
left_tabs=false
attach_active_tab=true
mirror_doc_tabs=true
group_toolbar_buttons=false
toolbar_item_spacing=1
toolbar_interior_spacing=2
spread_progressbar=true
composite=true
menu_shadow_depth={SHADOW}
spread_menuitems=true
tooltip_shadow_depth={SHADOW}
splitter_width=2
scroll_width=8
scroll_arrows=false
scroll_min_extent=36
slider_width=3
slider_handle_width=16
slider_handle_length=16
tickless_slider_handle_size=16
center_toolbar_handle=true
check_size=16
textless_progressbar=false
progressbar_thickness=4
menubar_mouse_tracking=true
toolbutton_style=0
double_click=false
translucent_windows=false
blurring=false
popup_blurring=true
vertical_spin_indicators=false
spin_button_width=18
fill_rubberband=false
merge_menubar_with_toolbar=true
small_icon_size=16
large_icon_size=32
button_icon_size=16
toolbar_icon_size=22
combo_as_lineedit=true
animate_states=true
button_contents_shift=false
combo_menu=true
hide_combo_checkboxes=true
combo_focus_rect=false
groupbox_top_label=true
inline_spin_indicators=true
joined_inactive_tabs=false
layout_spacing=6
layout_margin=9
scrollbar_in_view=true
transient_scrollbar=true
transient_groove=true
submenu_overlap=0
tooltip_delay=-1
tree_branch_line=true
no_inactiveness=false
no_window_pattern=false
reduce_window_opacity=0
respect_DE=true
scrollable_menu=true
submenu_delay=250
dialog_button_layout=0
drag_from_buttons=false
menu_blur_radius=0
tooltip_blur_radius=0
shadowless_popup=false
click_behavior=0
contrast=1.00
intensity=1.00
saturation=1.00

[GeneralColors]
window.color={s['panel']}
base.color={s['page']}
alt.base.color={mix(neon, s['page'], 0.03)}
button.color={mix(neon, s['panel'], 0.06)}
light.color={mix(neon, s['panel'], 0.2)}
mid.light.color={mix(neon, s['panel'], 0.12)}
dark.color={s['void']}
mid.color={mix(neon, s['panel'], 0.08)}
highlight.color={d['fill']['primary']}
inactive.highlight.color={mix(d['fill']['primary'], s['panel'], 0.6)}
text.color={text}
window.text.color={text}
button.text.color={text}
disabled.text.color={disabled}
tooltip.text.color={text}
highlight.text.color={d['fill']['on_primary']}
link.color={neon}
link.visited.color={sw['violet']}
progress.indicator.text.color={text}

[Hacks]
transparent_dolphin_view=false
transparent_pcmanfm_sidepane=false
transparent_pcmanfm_view=false
blur_konsole=false
transparent_ktitle_label=true
transparent_menutitle=true
respect_darkness=true
kcapacitybar_as_progressbar=true
force_size_grip=false
iconless_pushbutton=false
iconless_menu=false
disabled_icon_opacity=60
lxqtmainmenu_iconsize=16
normal_default_pushbutton=true
single_top_toolbar=true
tint_on_mouseover=0
no_selection_tint=true
transparent_arrow_button=true
middle_click_scroll=false
centered_forms=false
kinetic_scrolling=false
noninteger_translucency=false
style_vertical_toolbars=false
blur_only_active_window=false

"""
    body = [
        section("PanelButtonCommand", "button", 6, std, "arrow", "min_width=+0.3font\nmin_height=+0.3font",
                margins=(2, 2, 6, 6)),
        section("PanelButtonTool", "tbutton", 6, std, "arrow", inherits="PanelButtonCommand"),
        section("ToolbarButton", "tbutton", 6, std, "arrow", inherits="PanelButtonTool"),
        section("DockTitle", None, 0, {"normal": neon, "focus": neon},
                extra="frame=false\ninterior=false\ntext.bold=false"),
        section("IndicatorSpinBox", "lineedit", 6, std, "arrow", inherits="PanelButtonCommand"),
        # check marks are the interior element, not an indicator
        section("RadioButton", None, 0, std, inherits="PanelButtonCommand",
                extra="frame=false\ninterior=true\ninterior.element=radio"),
        section("CheckBox", None, 0, std, inherits="PanelButtonCommand",
                extra="frame=false\ninterior=true\ninterior.element=checkbox"),
        section("Focus", "focus", 2, extra="", interior=False),
        section("GenericFrame", "common", 3, interior=False),
        section("LineEdit", "lineedit", 6, std),
        section("DropDownButton", "button", 6, std, "arrow-down", inherits="PanelButtonCommand"),
        section("IndicatorArrow", None, 0, indicator="arrow", extra="frame=false\ninterior=false"),
        section("ToolboxTab", "tab", 4, std, inherits="PanelButtonCommand"),
        section("Tab", "tab", 4, {"normal": muted, "focus": text, "toggle": neon, "disabled": disabled},
                extra="frame.expansion=0", margins=(4, 4, 10, 10)),
        section("TreeExpander", None, 0, indicator="tree", extra="frame=false\ninterior=false\nindicator.size=10"),
        section("HeaderSection", "header", 3, {"normal": muted, "focus": text, "press": neon, "toggle": neon},
                margins=(2, 2, 6, 6)),
        section("SizeGrip", None, 0, indicator="resize-grip", extra="frame=false\ninterior=false"),
        section("Toolbar", "toolbar", 2, std, extra="frame=false"),
        section("Slider", "slider", 2, extra="frame.expansion=0", interior=True),
        section("SliderCursor", None, 0, extra="frame=false\ninterior=true\ninterior.element=slidercursor"),
        section("Progressbar", "progress", 3, {"normal": text, "toggle": text}),
        section("ProgressbarContents", "progress-pattern", 2, {"normal": text, "toggle": text}),
        section("ItemView", "itemview", 3, {"normal": text, "focus": text, "press": neon, "toggle": neon},
                margins=(2, 2, 4, 4)),
        section("Splitter", "splitter-grip", 1, interior=True, extra="frame=false"),
        section("Scrollbar", None, 0, indicator="arrow", extra="frame=false\ninterior=false"),
        section("ScrollbarSlider", "scrollbarslider", 2, extra="frame.expansion=0"),
        section("ScrollbarGroove", "scrollbargroove", 2, extra="frame.expansion=0"),
        section("Menu", "menu", MENU_FRAME, std, extra="frame.expansion=0", margins=(2, 2, 2, 2)),
        section("MenuItem", "menuitem", 3, {"normal": text, "focus": neon, "press": neon, "toggle": neon,
                                            "disabled": disabled}, "arrow", margins=(3, 3, 6, 6)),
        section("MenuBar", None, 0, extra="frame=false\ninterior=false"),
        section("MenuBarItem", "menubaritem", 3, std, margins=(3, 3, 6, 6)),
        section("TitleBar", None, 0, {"normal": text, "focus": neon}, extra="frame=false\ninterior=false"),
        section("ComboBox", "button", 6, std, "arrow", inherits="PanelButtonCommand"),
        section("Window", None, 0, extra="frame=false\ninterior=true\ninterior.element=window\n"
                                         f"interior.x.patternsize={t['texture']['grid_size']}\n"
                                         f"interior.y.patternsize={t['texture']['grid_size']}"),
        section("WindowTranslucent", None, 0, inherits="Window", extra="frame=false"),
        section("DialogTranslucent", None, 0, inherits="Window", extra="frame=false"),
        section("ToolTip", "tooltip", TOOLTIP_FRAME, {"normal": text}, margins=(4, 4, 6, 6)),
        section("StatusBar", "statusbar", 2, {"normal": muted}, extra="frame=false"),
        section("GroupBox", "group", 4, {"normal": neon, "focus": neon}, margins=(4, 4, 8, 8)),
        section("TabFrame", "tabframe", 4),
        section("TabBarFrame", None, 0, extra="frame=false\ninterior=false"),
        section("Dock", "dock", 4),
        section("ToolboxTabExpander", None, 0, extra="frame=false\ninterior=false"),
    ]
    return head + "\n".join(body)
