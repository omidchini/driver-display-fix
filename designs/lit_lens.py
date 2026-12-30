"""Lamps that shine: what a lit lens throws on its ring and on the panel around it, followed ray by ray in the dark. The picture holds only that light, so it can lie over any background."""
from PIL import Image, ImageChops, ImageFilter

import rays
from forge import Forge, kind, shown

SIZE, REACH = 40, 1.8
# A small ring of bare chrome mirrors the lamps of the room on two sides only and looks open; matt metal is bright all around.
BRIGHT_RING = kind("#c4c7ca", .35, .42)
DARK = dict(light1="-.45,-.74,.62", size1=".1,.1", colour1="0.,0.,0.", light2=".94,-.05,.58", size2=".1,.1", colour2="0.,0.,0.", room=".0,.0,.0", ceiling=".0,.0,.0", eye="900.")
# In the middle, where the lamp sits, and in the lens around it.
COLOURS = {"red": ((3.2, .30, .10), (1.5, .012, .006)), "amber": ((3.4, 1.25, .10), (1.6, .26, .004)), "green": ((.75, 2.6, .55), (.012, .80, .06)), "blue": ((.40, 1.2, 3.6), (.015, .12, 1.9))}
# The eye sees a veil around whatever shines, once close by and once far out: (how wide, how strong).
VEILS = (.24, .30), (.85, .85)


def only_the_light(where):
    """Turns black into clear. A picture that is still to be calculated is turned right after."""
    clear = where.with_suffix(".light.png")
    if rays.asked_for is not None and where in rays.asked_for:
        calculate = rays.asked_for[where]
        rays.asked_for[where] = lambda: (calculate(), turn_black_into_clear(where, clear))
    elif where.exists() and not clear.exists():
        turn_black_into_clear(where, clear)
    return clear


def turn_black_into_clear(where, clear):
    lit = shining = Image.open(where).convert("RGB")
    for wide, strong in VEILS:
        lit = ImageChops.lighter(lit, shining.filter(ImageFilter.GaussianBlur(wide * SIZE)).point(lambda value, strong=strong: round(value * strong)))
    width, height = lit.size
    rim = round(.35 * SIZE)
    inside = Image.new("L", lit.size)
    inside.paste(255, (rim, rim, width - rim, height - rim))
    lit = ImageChops.multiply(lit, Image.merge("RGB", [inside.filter(ImageFilter.GaussianBlur(rim * .45))] * 3))
    red, green, blue = lit.split()
    strength = ImageChops.lighter(ImageChops.lighter(red, green), blue)
    found = Image.new("RGB", lit.size)
    found.putdata([tuple(round(value * 255 / most) if most else 0 for value in colour) for colour, most in zip(lit.getdata(), strength.getdata())])
    found.putalpha(strength)
    found.save(clear)


def lit_lens(x, y, half, colour, ring="chrome", wide=1.0, reach=REACH):
    """A round lens, or one with corners that is as many times as wide as high. half is half its height, and the light reaches that many times half beyond it."""
    across = SIZE * wide
    size = round(2 * (across + reach * SIZE)), round(2 * (1 + reach) * SIZE)
    middle = size[0] / 2, size[1] / 2
    lamp, lens = (f"vec3({','.join(map(str, shade))})" for shade in COLOURS[colour])
    ribs = "1." if wide != 1 else ".90+.10*cos(l*26.)"
    glass = kind("#000000", 0, .3, more=f"vec2 e=(p.xy-vec2({middle[0]:.1f},{middle[1]:.1f}))/vec2({across:.1f},{SIZE:.1f}); float l=length(e); m.shine=mix({lamp},{lens},smoothstep(.0,.55,l))*mix(1.,.24,smoothstep(.45,1.02,l))*({ribs});")
    s = Forge(size, DARK, {"lit lens": glass, "panel": kind("#1a1b1d", .3, .42, .4), "ring here": BRIGHT_RING if ring == "chrome" else kind("#0a0b0c", 0, .10, 1)})
    s.board("panel")
    if wide == 1:
        s.ring(*middle, SIZE, SIZE * 1.16, -12, 6, "ring here", 3)
        s.disc(*middle, SIZE * 1.01, -12, 4, "lit lens", 3)
    else:
        s.box(middle[0] - across, middle[1] - SIZE, 2 * across, 2 * SIZE, -12, 5, "lit lens", 6, 4)
    scale = half / SIZE
    return shown(only_the_light(s.picture(f"lit-{colour}")), x - middle[0] * scale, y - middle[1] * scale, size[0] * scale, size[1] * scale)
