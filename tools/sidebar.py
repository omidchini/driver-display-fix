"""The sidebar that is swiped in from the right, for every look: dials, phone, settings and a button for the next look.

Run on its own, it builds the look "original" into build/original/ui: the maker's screens with this sidebar, so that the button is
there too.

Usage: python tools/sidebar.py <the display's own ui folder> <Chrome program>
"""
import sys

from layout import parts, place

SIZE, SEEN = (178, 600), 130
BUTTON, FIRST_TOP, STEP = (98, 104), 56, 128
LEFT = (SEEN - BUTTON[0]) // 2
NORMAL, SELECTED = "pic0", "pic2"
BUTTONS = {"Button_SelMeter": ("dials", "DIALS"), "Button_SelPhone": ("phone", "PHONE"), "Button_SelSetting": ("settings", "SETTINGS"),
           "Button_SelCamera": ("theme", "THEME")}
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


def sidebar_drawings(own, style=DARK):
    yield f"{own}/sidebar.png", *SIZE, style["back"]
    for name, title in BUTTONS.values():
        for state, selected in ((NORMAL, False), (SELECTED, True)):
            yield f"{own}/sidebar_{name}_{state}.png", *BUTTON, button(name, title, style, selected)


def build_sidebar(screen, own):
    found = parts(screen)
    found["Window1"]["backgroundPic"] = f"{own}/sidebar.png"
    for row, (caption, (name, _)) in enumerate(BUTTONS.items()):
        part = found[caption]
        place(part, LEFT, FIRST_TOP + row * STEP, *BUTTON)
        part["iconPosition"] = dict(part["textPosition"])
        part["picTab"] = {NORMAL: f"{own}/sidebar_{name}_{NORMAL}.png", "pic1": "", SELECTED: f"{own}/sidebar_{name}_{SELECTED}.png"}


def main(maker, chrome):
    from looks import Look
    look, own = Look("original"), "original"
    look.build(maker, lambda: look.draw_all(chrome, sidebar_drawings(own)), {"navibar": lambda screen: build_sidebar(screen, own)}, font=False)


if __name__ == "__main__":
    main(*sys.argv[1:])
