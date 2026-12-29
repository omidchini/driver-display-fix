"""The drawings of the vintage look, each a small piece of web page. Angles count from the top, clockwise."""
import base64
import io
import itertools
import math
import pathlib
import re

from PIL import Image

from vintage_lettering import written

GREEN, RED, BLUE, AMBER = "#2fd36a", "#ff3b2f", "#4b8dff", "#ffa52a"
NEEDLE, LIT = "#ff4a1c", "#f4f1e6"
CAP = ('<radialGradient id="cap"><stop offset="0" stop-color="#6d7074"/><stop offset=".36" stop-color="#8f9397"/>'
       '<stop offset=".42" stop-color="#f7f8f8"/><stop offset=".8" stop-color="#cfd2d5"/><stop offset="1" stop-color="#777b80"/></radialGradient>')
WHEEL_FACES = {"": "#303236", "white": LIT}
# The panel shows green 1.5 times and blue 2.4 times as strong as red, measured on photos.
# So these colours are warmer than they look in the car.
THEMES = {
    "Day": {"pad": ("#3d3a36", "#252320", "#181715"), "lip": ("#0c0b0a", "#1c1a18", "#4d4843"), "face": ("#413d38", "#24211e"), "ink": "#fff3dc",
            "dim": "#cfc0a4", "wheels": LIT, "wood": (154, 117, 86),
            "gold": ("#fff0b8", "#a98340", "#f1d68c", "#6f5224", "#d9b868"), "chrome": ("#fffaf0", "#938b80", "#f8f1e6", "#5c5650", "#e6ddd0"), "glow": 0},
    "Night": {"pad": ("#0a0908", "#050404", "#000"), "lip": ("#000", "#060505", "#161412"), "face": ("#00301c", "#000a05"), "ink": "#5cffb0",
              "dim": "#2bd488", "backlight": "#00e08a", "wheels": "#5cffb0", "wood": (44, 29, 17), "gold": ("#8f7c4c", "#4a3818", "#7f683a", "#2e220d", "#654f26"),
              "chrome": ("#6e6860", "#211e1b", "#5a544d", "#13110f", "#48433d"), "glow": 2.2},
}
GRAIN, GRAIN_STRENGTH = pathlib.Path(__file__).with_name("walnut.jpg"), 1.3
NARROW = "font-family:'Arial Narrow',Arial,sans-serif"
SMALL_TITLE_ARC = 100
DRAWINGS = itertools.count()


def point(centre, radius, angle):
    turned = math.radians(angle)
    return centre[0] + radius * math.sin(turned), centre[1] - radius * math.cos(turned)


def svg(width, height, content):
    """All drawings share one page, so each gets its own names for its colours."""
    content = re.sub(r"""(id=["']|url\(#)""", rf"\g<1>d{next(DRAWINGS)}_", content)
    return f'<svg width="{width}" height="{height}" viewBox="0 0 {width} {height}">{content}</svg>'


def words(at, written, size, colour, turned=0, spacing=0, weight=600):
    x, y = at
    return (f'<text x="{x:.1f}" y="{y:.1f}" transform="rotate({turned:.1f} {x:.1f} {y:.1f})" style="{NARROW}" font-size="{size:.1f}" font-weight="{weight}" '
            f'letter-spacing="{spacing}" fill="{colour}" text-anchor="middle" dominant-baseline="central">{written}</text>')


def arc(centre, radius, start, end, width, colour):
    (x, y), (u, v) = point(centre, radius, start), point(centre, radius, end)
    return (f'<path d="M{x:.1f} {y:.1f}A{radius:.1f} {radius:.1f} 0 {int(abs(end - start) > 180)} {int(end > start)} {u:.1f} {v:.1f}" '
            f'fill="none" stroke="{colour}" stroke-width="{width}"/>')


def ticks(centre, radius, angles, length, width, colour):
    lines = "".join("M{:.1f} {:.1f}L{:.1f} {:.1f}".format(*point(centre, radius, angle), *point(centre, radius - length, angle)) for angle in angles)
    return f'<path d="{lines}" stroke="{colour}" stroke-width="{width}"/>'


def gradient(name, colours, slope="x2='0' y2='1'"):
    stops = "".join(f'<stop offset="{number / (len(colours) - 1):.2f}" stop-color="{colour}"/>' for number, colour in enumerate(colours))
    return f"<linearGradient id='{name}' x1='0' y1='0' {slope}>{stops}</linearGradient>"


def walnut(colour, width, height):
    """The grain of real wood, from a photo without its light and shadow, in the given colour."""
    with Image.open(GRAIN) as grain:
        left, top = (grain.width - width) // 2, (grain.height - height) // 2
        bands = grain.crop((left, top, left + width, top + height)).split()
    shaded = [band.point([min(255, max(0, round(shade * (1 + GRAIN_STRENGTH * (value - 128) / 128)))) for value in range(256)])
              for band, shade in zip(bands, colour)]
    picture = io.BytesIO()
    Image.merge("RGB", shaded).save(picture, "PNG")
    return f'<image width="{width}" height="{height}" href="data:image/png;base64,{base64.b64encode(picture.getvalue()).decode()}"/>'


def shared_shapes(theme):
    glow = theme["glow"]
    return ("<defs>" + gradient("pad", theme["pad"]) + gradient("lip", theme["lip"], "x2='.25' y2='1'") + gradient("chrome", theme["chrome"], "x2='.6' y2='1'")
            + gradient("gold", theme["gold"], "x2='.6' y2='1'")
            + gradient("wall", ("#000", "#050506", "#2a2c30")) + gradient("window", ("#000", "#1c1d1f", "#000"))
            + f'<radialGradient id="face" cx=".45" cy=".35" r=".8"><stop offset="0" stop-color="{theme["face"][0]}"/><stop offset="1" stop-color="{theme["face"][1]}"/></radialGradient>'
            '<linearGradient id="hood" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-opacity=".75"/><stop offset=".3" stop-opacity="0"/></linearGradient>'
            '<filter id="soft" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="7"/></filter>'
            '<filter id="grain" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".7" numOctaves="2" seed="4"/>'
            '<feColorMatrix values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  .45 0 0 0 -.19"/></filter>'
            + (f'<filter id="lit" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="{glow}" result="near"/>'
               f'<feGaussianBlur in="SourceGraphic" stdDeviation="{glow * 4}" result="far"/><feMerge><feMergeNode in="far"/><feMergeNode in="near"/>'
               '<feMergeNode in="SourceGraphic"/></feMerge></filter>' if glow else "") + "</defs>")


def dash(width, height, wood, theme, content):
    """Black padding around a walnut panel with a thin gold edge, as in the deluxe interior."""
    panel = 'x="{}" y="{}" width="{}" height="{}" rx="{}"'.format(*wood)
    return svg(width, height, shared_shapes(theme) + f'<rect width="{width}" height="{height}" fill="url(#pad)"/>'
               f'<rect width="{width}" height="{height}" filter="url(#grain)" opacity=".3"/>'
               f'<clipPath id="panel"><rect {panel}/></clipPath><g clip-path="url(#panel)">{walnut(theme["wood"], width, height)}</g>'
               f'<rect {panel} fill="none" stroke="#000" stroke-width="9" opacity=".45"/><rect {panel} fill="none" stroke="url(#gold)" stroke-width="2.5"/>{content}')


def pod(centre, radius, theme, marks):
    """A deep round opening with a thin chrome ring and the dial at its bottom."""
    x, y = centre
    lit = ' filter="url(#lit)"' if theme["glow"] else ""
    backlight = (f'<circle cx="{x}" cy="{y}" r="{radius * .8:.1f}" fill="none" stroke="{theme["backlight"]}" stroke-width="{radius * .3:.1f}" '
                 'opacity=".2" filter="url(#soft)"/>') if theme["glow"] else ""
    return (f'<circle cx="{x}" cy="{y + 3}" r="{radius * 1.22:.1f}" fill="#000" opacity=".5" filter="url(#soft)"/>'
            f'<circle cx="{x}" cy="{y}" r="{radius * 1.2:.1f}" fill="url(#gold)"/><circle cx="{x}" cy="{y}" r="{radius * 1.2 - 3:.1f}" fill="url(#lip)"/>'
            f'<circle cx="{x}" cy="{y}" r="{radius * 1.055:.1f}" fill="url(#chrome)"/><circle cx="{x}" cy="{y}" r="{radius * 1.055 - 4:.1f}" fill="url(#wall)"/>'
            f'<circle cx="{x}" cy="{y}" r="{radius}" fill="url(#face)"/><circle cx="{x}" cy="{y}" r="{radius}" fill="url(#hood)"/>{backlight}<g{lit}>{marks}</g>')


def sign_on_dial(middle, sign, size, theme):
    return words(middle, sign, size * 1.15, theme["ink"]) if sign.isalpha() else written(sign, middle, size, theme["ink"])


def scale(centre, radius, theme, angle_of, fine, coarse, size, named=None):
    """Fine lines, stronger lines at the numbers, and the numbers standing on them as on the real dial."""
    if named:
        numbers = "".join(sign_on_dial(point(centre, radius * .66, angle_of(value)), sign, size, theme) for value, sign in named.items())
    else:
        numbers = "".join(written(str(abs(value)), point(centre, radius * .755, angle_of(value)), size, theme["ink"], angle_of(value)) for value in coarse)
    return (ticks(centre, radius * .93, map(angle_of, fine), radius * .06, 1.2, theme["ink"])
            + ticks(centre, radius * .93, map(angle_of, coarse), radius * .085, max(2, radius / 60), theme["ink"]) + numbers)


def big_dial(centre, radius, theme, angle_of, fine, coarse, title, extra):
    x, y = centre
    return pod(centre, radius, theme, scale(centre, radius, theme, angle_of, fine, coarse, max(15, radius * .165))
               + words((x, y + radius * .74), title, max(12, radius * .085), theme["ink"], spacing=1.5) + extra)


def small_dial(centre, radius, theme, title, angle_of, fine, coarse, named, warned):
    """Title curved along the top, scale along the bottom, as on the fuel gauge."""
    step = SMALL_TITLE_ARC / 9
    first = -step * (len(title) - 1) / 2
    curved = "".join(words(point(centre, radius * .82, first + step * number), letter, radius * .17, theme["ink"], first + step * number)
                     for number, letter in enumerate(title))
    return pod(centre, radius, theme, curved + arc(centre, radius * .93, -128, -62, 1.4, theme["ink"]) + arc(centre, radius * .93, 62, 128, 1.4, theme["ink"])
               + scale(centre, radius, theme, angle_of, fine, coarse, radius * .25, named)
               + arc(centre, radius * .95, *map(angle_of, warned), radius * .05, RED))


def needle(reach, hub):
    """Thin and red with a bright metal cap. The cap is round, so it looks the same at every angle."""
    middle = (hub, reach)
    half = max(1.6, hub * .13)
    return svg(2 * hub, reach + hub, f'<defs>{CAP}</defs>'
               f'<path d="M{hub - half * 1.5} {reach}L{hub - half * .6} 2L{hub} 0L{hub + half * .6} 2L{hub + half * 1.5} {reach}Z" fill="{NEEDLE}"/>'
               f'<circle cx="{middle[0]}" cy="{middle[1]}" r="{hub - 1}" fill="#0a0a0b"/><circle cx="{middle[0]}" cy="{middle[1]}" r="{hub - 4}" fill="url(#cap)"/>')


def stop_size(radius):
    """How far the stop reaches from the hub, and half its width."""
    return round(radius * 1.08), round(radius * .1)


def stop_arm(colours):
    """Tapers like the needle, whose edge arrives in the middle. For a dial with a radius of 192, like all of the stop."""
    return f'<path d="M-1.2 -190H7.2L4.6 -162Q3 -159.5 1.4 -162L.2 -166Z" {colours}/>'


def stop_picture(radius, shapes, drawn):
    reach, half = stop_size(radius)
    return svg(2 * half, reach + 2, f'{shapes}<g transform="translate({half} {reach}) scale({radius / 192:.4f})">{drawn}</g>')


def needle_stop(radius, theme):
    """A clamp on the rim holds an arm in the colour of the needle. Its cap is the one of the hub."""
    dark = ' style="filter:brightness(.45)"' if theme["glow"] else ""
    return stop_picture(radius, f"{shared_shapes(theme)}<defs>{CAP}</defs>",
                        f"""<g transform="translate(2 3)" opacity=".45">{stop_arm('fill="#000"')}</g>""" + stop_arm(f'fill="{NEEDLE}"')
                        + '<path d="M-9 -203H15V-181Q3 -176 -9 -181Z" fill="url(#chrome)" stroke="#2a2622"/><circle cx="3" cy="-191" r="6.6" fill="#0a0a0b"/>'
                        f'<circle cx="3" cy="-191" r="5.5" fill="url(#cap)"{dark}/>')


def shining_stop(radius):
    """Lies over the arm. The clamp above it stays free."""
    return stop_picture(radius, '<defs><filter id="shine" x="-300%" y="-100%" width="700%" height="300%"><feGaussianBlur stdDeviation="3.2"/></filter>'
                        '<clipPath id="below"><rect x="-30" y="-180" width="60" height="180"/></clipPath></defs>',
                        f"""<g clip-path="url(#below)"><g filter="url(#shine)">{stop_arm('fill="#ff2a18" stroke="#ff2a18" stroke-width="7"')}</g>{stop_arm('fill="#ff8a6c"')}</g>""")


def lit_strip(signs, width, height):
    """The numbers of a wheel with a red lamp inside."""
    high = height * len(signs)
    middles = [(sign, (width / 2, height * (number + .5))) for number, sign in enumerate(signs)]
    return svg(width, high, '<defs><radialGradient id="lamp" r=".75"><stop offset="0" stop-color="#7a160d"/><stop offset="1" stop-color="#260504"/></radialGradient>'
               f'<filter id="shine" x="-50%" width="200%"><feGaussianBlur stdDeviation="{height * .07}"/></filter></defs><rect width="{width}" height="{high}" fill="#000"/>'
               + "".join(f'<rect x=".7" y="{height * number}" width="{width - 1.4}" height="{height}" fill="url(#lamp)"/>' for number in range(len(signs)))
               + "".join(f'<g filter="url(#shine)">{written(sign, middle, height * .74, "#ff2a16", thickness=20)}</g>{written(sign, middle, height * .74, "#ff7a5c", thickness=13)}'
                         for sign, middle in middles))


def strip(signs, width, height, colour, face=""):
    """The numbers of one wheel below each other, each as high as the window they roll behind."""
    if face == "lit":
        return lit_strip(signs, width, height)
    ink = "#111" if face else colour
    return svg(width, height * len(signs), f'<rect width="{width}" height="{height * len(signs)}" fill="#000"/><rect x=".7" width="{width - 1.4}" '
               f'height="{height * len(signs)}" fill="{WHEEL_FACES[face]}"/>'
               + "".join(written(sign, (width / 2, height * (number + .5)), height * .74, ink, thickness=13) for number, sign in enumerate(signs) if sign != " "))


def roundness(width, height):
    """Lies over the wheels, so that they look darker towards their upper and lower edge."""
    dark = "".join(f'<stop offset="{at}" stop-color="#000" stop-opacity="{share}"/>' for at, share in ((0, .8), (.28, .16), (.5, 0), (.72, .16), (1, .8)))
    return svg(width, height, f'<defs><linearGradient id="round" x1="0" y1="0" x2="0" y2="1">{dark}</linearGradient></defs>'
               f'<rect width="{width}" height="{height}" fill="url(#round)"/>')


def glyph(sign, width, height, colour):
    return svg(width, height, written(sign, (width / 2, height / 2), height, colour, thickness=12))


def frame(left, top, width, height):
    return (f'<rect x="{left - 5}" y="{top - 5}" width="{width + 10}" height="{height + 10}" rx="6" fill="url(#chrome)"/>'
            f'<rect x="{left - 3}" y="{top - 3}" width="{width + 6}" height="{height + 6}" rx="4" fill="#060607"/>')


def gears(chosen, tile):
    def one(number, letter):
        middle = (tile * (number + .5), tile / 2)
        if letter != chosen:
            return words(middle, letter, tile * .56, "#8f8d86")
        return (f'<rect x="{tile * number + 3}" y="3" width="{tile - 6}" height="{tile - 6}" rx="5" fill="{NEEDLE}"/>'
                + words(middle, letter, tile * .8, "#fff", weight=700))

    return svg(4 * tile, tile, "".join(one(number, letter) for number, letter in enumerate("PRND")))


LAMP = '<path d="M25 5C36 5 43 9.500 43 16C43 22.500 36 27 25 27C21 21 21 11 25 5Z"/>'
SYMBOLS = {
    "low": (LAMP + '<path d="M5 9.500L17 6.500M4 16.500L16 13.500M4 23.500L16 20.500M5 30L17 27"/>', GREEN),
    "side": ('<path d="M21 8C14 8 10 11 10 16C10 21 14 24 21 24ZM27 8C34 8 38 11 38 16C38 21 34 24 27 24ZM6 9L2 6M5 16H1M6 23L2 26M42 9L46 6M43 16H47M42 23L46 26"/>', GREEN),
    "high": (LAMP + '<path d="M5 7H17M4 13H16M4 19H16M5 25H17"/>', BLUE),
    "fog": (f'<g transform="translate(48 0) scale(-1 1)">{LAMP}</g><path d="M31 7H43M32 13H44M32 19H44M31 25H43M37 3C34 7 40 11 37 16C34 21 40 25 37 29"/>', AMBER),
    "hold": ('<circle cx="24" cy="16" r="10.500"/><path d="M20.500 11.500V20.500M27.500 11.500V20.500M20.500 16H27.500M9.500 6C5.500 12 5.500 20 9.500 26M38.500 6C42.500 12 42.500 20 38.500 26"/>', GREEN),
    "belt": ('<circle cx="24" cy="7" r="5"/><path d="M12 30V23C12 17 16 15 24 15C32 15 36 17 36 23V30M34 13L15 30"/>', RED),
    "wheel": ('<circle cx="24" cy="16" r="13"/><path d="M12 14C18 11 30 11 36 14M24 18V28M20 13L22 18H26L28 13"/>', BLUE),
    "left": ('<path d="M4 16L20 4V11H44V21H20V28Z" fill="currentColor"/>', GREEN),
    "right": ('<path d="M44 16L28 4V11H4V21H28V28Z" fill="currentColor"/>', GREEN),
}


def lamp_ink(on):
    return "#fff" if on else "#5d6066"


def lamp_glass(colour, on):
    glass = f'<stop offset="0" stop-color="{colour}"/><stop offset="1" stop-color="{colour}" stop-opacity=".45"/>' if on else \
            '<stop offset="0" stop-color="#26282b"/><stop offset="1" stop-color="#101113"/>'
    return f'<defs><radialGradient id="glass">{glass}</radialGradient>' + gradient("ring", THEMES["Night"]["chrome"], "x2='.6' y2='1'") + "</defs>"


def lamp(name, size, on):
    """A round glass lamp in a chrome ring, as the real dash has them."""
    symbol, colour = SYMBOLS[name]
    ink, half = lamp_ink(on), size / 2
    return svg(size, size, lamp_glass(colour, on) + f'<circle cx="{half}" cy="{half}" r="{half - 1}" fill="url(#ring)"/><circle cx="{half}" cy="{half}" r="{half - 4}" fill="#08090a"/>'
               f'<circle cx="{half}" cy="{half}" r="{half - 5}" fill="url(#glass)"/><g transform="translate({half - size * .3} {half - size * .2}) scale({size / 80})" fill="none" '
               f'stroke="{ink}" color="{ink}" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round">{symbol}</g>')


def brake_lamp(width, height, on):
    """The same glass and chrome as the round lamps, with its name in place of a symbol."""
    layer = lambda edge, fill: f'<rect x="{edge}" y="{edge}" width="{width - 2 * edge}" height="{height - 2 * edge}" rx="{8 - edge}" fill="{fill}"/>'
    return svg(width, height, lamp_glass(RED, on) + layer(1, "url(#ring)") + layer(3, "#08090a") + layer(4, "url(#glass)")
               + words((width / 2, height / 2 + 1), "BRAKE", height * .55, lamp_ink(on), spacing=1.5))
