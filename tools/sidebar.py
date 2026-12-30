"""The sidebar that is swiped in from the right, for every look: dials, phone, THEME and settings.
THEME puts a tile for each look on the stick in the place of the buttons, and one for more looks if they do not fit. Every look brings its own tile, and one without a tile is not offered.

Run on its own, it builds the look "original" into build/original/ui: the maker's screens with this sidebar, so that THEME is
there too. "random" is the same with another tile. The display never shows it, unless the stick holds no look with dials of its own.

Usage: python tools/sidebar.py <the display's own ui folder> <Chrome program>
"""
import copy
import sys

from layout import parts, place

SIZE, SEEN, EDGE = (178, 600), 130, 8
BUTTON, FIRST_TOP, STEP = (98, 104), 56, 128
in_the_middle = lambda width: EDGE + (SEEN - EDGE - width) // 2
TILE, FIRST_TILE, TILE_STEP, TILE_IDS = (106, 84), 20, 94, range(20011, 20017)
NORMAL, SELECTED = "pic0", "pic2"
BUTTONS = {"Button_SelMeter": ("dials", "DIALS"), "Button_SelPhone": ("phone", "PHONE"), "Button_SelCamera": ("theme", "THEME"),
           "Button_SelSetting": ("settings", "SETTINGS")}
SYMBOLS = {
    "dials": '<path d="M9 35A18 18 0 1 1 39 35"/><path d="M24 27L33 16"/><circle cx="24" cy="27" r="2.5"/>',
    "phone": '<rect x="14" y="5" width="20" height="38" rx="4.5"/><path d="M21 37.5h6"/>',
    "settings": '<path d="M8 14h15M33 14h7M8 34h7M25 34h15"/><circle cx="28" cy="14" r="4.5"/><circle cx="20" cy="34" r="4.5"/>',
    "theme": '<circle cx="24" cy="24" r="17"/><path d="M24 7a17 17 0 0 1 0 34z" fill="{colour}"/>',
}
DARK = {"back": '<div style="width:178px;height:600px;border-radius:26px 0 0 26px;background:#15181c;box-shadow:inset 1px 0 0 #353b42"></div>',
        "front": "#eceff3", "quiet": "#98a1ab", "tile": "#2b3138", "mark": "#eceff3"}


def button(name, title, style, selected):
    width, height = BUTTON
    colour = style["mark"] if selected else style["front"]
    tile = f'background:{style["tile"]}' if selected else ""
    symbol = SYMBOLS[name].replace("{colour}", colour)
    return (f'<div style="width:{width}px;height:{height}px;border-radius:18px;{tile}">'
            f'<svg width="{width}" height="70" viewBox="{24 - width / 2 / 1.1:.1f} -8 {width / 1.1:.1f} {70 / 1.1:.1f}" fill="none" stroke="{colour}" '
            f'stroke-width="2.8" stroke-linecap="round">{symbol}</svg><div style="font:600 13px/20px Look;letter-spacing:.5px;text-align:center;'
            f'color:{colour if selected else style["quiet"]}">{title}</div></div>')


def named_tile(picture, title, style, in_use):
    """A tile with a small picture of the look, 106 by 60, above its name. The look in use has a frame."""
    width, height = TILE
    ring = f'box-shadow:inset 0 0 0 3px {style["mark"]}' if in_use else "box-shadow:inset 0 0 0 1px #ffffff2e"
    return (f'<div style="position:relative;width:{width}px;height:{height}px;border-radius:14px;overflow:hidden;background:#0c0d0f">{picture}'
            f'<div style="position:absolute;top:60px;width:{width}px;font:600 12px/20px Look;letter-spacing:.4px;text-align:center;color:#f2ede2">{title}</div>'
            f'<div style="position:absolute;inset:0;border-radius:14px;{ring}"></div></div>')


def tile_for_more(style):
    dots = "".join(f'<circle cx="{x}" cy="34" r="6"/>' for x in (31, 53, 75))
    return named_tile(f'<svg width="106" height="60" style="display:block" fill="#f2ede2"><rect width="106" height="60" fill="#1b1f24"/>{dots}</svg>', "MORE", style, False)


def sidebar_drawings(own, style=DARK, tile=None):
    """tile is the picture and the name the look is offered with."""
    if tile:
        for name, in_use in (("theme", False), ("theme_in_use", True)):
            yield f"{name}.png", *TILE, named_tile(*tile, style, in_use)
        yield "more.png", *TILE, tile_for_more(style)
    yield f"{own}/sidebar.png", *SIZE, style["back"]
    for name, title in BUTTONS.values():
        for state, selected in ((NORMAL, False), (SELECTED, True)):
            yield f"{own}/sidebar_{name}_{state}.png", *BUTTON, button(name, title, style, selected)


def build_sidebar(screen, own):
    found = parts(screen)
    found["Window1"]["backgroundPic"] = f"{own}/sidebar.png"
    for row, (caption, (name, _)) in enumerate(BUTTONS.items()):
        part = found[caption]
        place(part, in_the_middle(BUTTON[0]), FIRST_TOP + row * STEP, *BUTTON)
        part["iconPosition"] = dict(part["textPosition"])
        part["picTab"] = {NORMAL: f"{own}/sidebar_{name}_{NORMAL}.png", "pic1": "", SELECTED: f"{own}/sidebar_{name}_{SELECTED}.png"}
    for row, number in enumerate(TILE_IDS):
        part = copy.deepcopy(found["Button_SelCamera"])
        part.update(caption=f"Look{row + 1}", id=number, visible=False, backgroundPic="", picTab=dict.fromkeys(part["picTab"], ""))
        place(part, in_the_middle(TILE[0]), FIRST_TILE + row * TILE_STEP, *TILE)
        found["Window1"][f"button__{number}"] = part


def original_tile():
    symbol = SYMBOLS["dials"]
    return ('<svg width="106" height="60" viewBox="0 0 106 60" style="display:block" fill="none" stroke="#eceff3" stroke-width="3" stroke-linecap="round"><rect width="106" height="60" stroke="none" fill="#2b3138"/>'
            f'<g transform="translate(5 9)">{symbol}</g><g transform="translate(53 9)">{symbol}</g></svg>'), "ORIGINAL"


def random_tile():
    """Three dials whose needles point anywhere."""
    dials = "".join(f'<circle cx="{x}" cy="{y}" r="15" fill="{face}" stroke="{ring}" stroke-width="2.5"/><path d="M{x} {y}L{x + dx} {y + dy}" stroke="{ring}" stroke-width="2.5" stroke-linecap="round"/>'
                    for x, y, face, ring, dx, dy in ((26, 34, "#3a2417", "#e9c98f", -8, -6), (54, 24, "#0f2f2c", "#6fd3b5", 3, -10), (81, 35, "#341014", "#ff8a7a", 9, 4)))
    return f'<svg width="106" height="60" viewBox="0 0 106 60" style="display:block"><rect width="106" height="60" fill="#2b3138"/>{dials}</svg>', "RANDOM"


def main(maker, chrome):
    from looks import Look
    for own, tile in (("original", original_tile()), ("random", random_tile())):
        look = Look(own)
        look.build(maker, lambda: look.draw_all(chrome, sidebar_drawings(own, tile=tile)), {"navibar": lambda screen: build_sidebar(screen, own)}, font=False)


if __name__ == "__main__":
    main(*sys.argv[1:])
