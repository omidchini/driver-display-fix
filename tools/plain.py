"""Builds the plain example look into build/plain/ui from the maker's own screens. A pattern for looks of your own.

It redraws the two full-width screens and the sidebar, and leaves the panel beside Android Auto and CarPlay as the maker built it.

Usage: python tools/plain.py <the display's own ui folder> <Chrome program>
"""
import sys

from PIL import Image

from layout import parts, place
from looks import MIDDLE, RIGHT, Look, add, cover_pages, keep_in_place, signs, text
from sidebar import build_sidebar, sidebar_drawings

LOOK, OWN = Look("plain"), "plain"
NOTHING = f"{OWN}/nothing.png"
THEMES = {"Day": {"back": "#e9ebee", "front": "#1b1e22", "quiet": "#6c737c", "rail": "#c9cdd3"},
          "Night": {"back": "#0b0d10", "front": "#eceff3", "quiet": "#7d8590", "rail": "#262b31"}}
POWER, CHARGING = "#2f7de1", "#2fae66"

DIGIT, UNIT, GEAR = (130, 180), (120, 44), 72
SPEED_AT, UNIT_AT, GEARS_AT = (90, 170), (96, 360), (1140, 330)
CHARGING_RAIL, POWER_RAIL = (1140, 250, 126, 12), (1274, 250, 246, 12)
BATTERY, RANGE = (1140, 150, 150, 60), (1320, 150, 200, 60)
ODOMETER, TRIP = (1140, 500, 200, 40), (1360, 500, 160, 40)
TEMPERATURE, TIME = (96, 40, 140, 40), (1380, 40, 140, 40)
BRAKE_LIGHTS_AT = 125, 167
TITLES = {"BATTERY": BATTERY, "RANGE": RANGE, "POWER": (1140, 302, 200, 0), "TOTAL": ODOMETER, "TRIP": TRIP}

DIALS = ("CircleBar_Speed", "fix_SpeedBg", "Pointer_Speed", "CircleBarPower", "CircleBarPower1", "fix_PowerBg", "fix_PowerBg1", "PointerPower",
         "SeekBarBat", "SeekBarBat2", "SeekBarBat3")
MAKERS_TITLES = ("TextView2", "TextView23", "TextView21", "TextView15", "TextView17")
ROAD_AND_CAR = ("TextView_Road", "TextView_Light", "TextView_Car", "TextView_TarCar", "TextView_Ready")


def words(content, width, height, size, colour, weight=500, centred=False):
    return (f'<div style="font:{weight} {size}px/{height}px Look;width:{width}px;color:{colour};white-space:pre;'
            f'text-align:{"center" if centred else "left"}">{content}</div>')


def at(left, top, content):
    return f'<div style="position:absolute;left:{left}px;top:{top}px">{content}</div>'


def rail(place, colour):
    left, top, width, height = place
    return at(left, top, f'<div style="width:{width}px;height:{height}px;border-radius:{height / 2}px;background:{colour}"></div>')


def background(theme):
    titles = "".join(at(left, top - 24, words(title, width, 20, 15, theme["quiet"])) for title, (left, top, width, _) in TITLES.items())
    return (f'<div style="width:1600px;height:600px;background:{theme["back"]}">{titles}{rail(CHARGING_RAIL, theme["rail"])}'
            f'{rail(POWER_RAIL, theme["rail"])}</div>')


def gears(chosen, theme):
    return "".join(at(GEAR * position, 0, words(letter, GEAR, GEAR, 46 if letter == chosen else 30, theme["front" if letter == chosen else "quiet"],
                                                600, centred=True)) for position, letter in enumerate("PRND"))


def tile():
    """The picture and the name this look is offered with in the sidebar."""
    theme = THEMES["Day"]
    speed = at(12, 8, words("88", 60, 44, 40, theme["front"], 600))
    return f'<div style="position:relative;width:106px;height:60px;background:{theme["back"]}">{speed}{at(66, 26, words("km/h", 36, 18, 13, theme["quiet"]))}</div>', "PLAIN"


def drawings():
    """Every picture as (file, width, height, content)."""
    for mode, theme in THEMES.items():
        yield f"{OWN}/{mode}/background.png", 1600, 600, background(theme)
        for sign in "0123456789":
            yield f"{OWN}/{mode}/{sign}.png", *DIGIT, words(sign, *DIGIT, 200, theme["front"], centred=True)
        for sign, unit in (("k", "km/h"), ("m", "mph")):
            yield f"{OWN}/{mode}/{sign}.png", *UNIT, words(unit, *UNIT, 34, theme["quiet"])
        for letter in "PRND":
            yield f"{OWN}/{mode}/{letter}.png", 4 * GEAR, GEAR, gears(letter, theme)
    for name, (_, _, width, height), colour in (("power", POWER_RAIL, POWER), ("charging", CHARGING_RAIL, CHARGING)):
        yield f"{OWN}/{name}.png", width, height, rail((0, 0, width, height), colour)
    yield from sidebar_drawings(OWN, tile=tile())


def written_with(part, mode, letters, size, left, top, room=1):
    signs(part, {letter: (f"{OWN}/{mode}/{letter}.png", *size) for letter in letters})
    place(part, left, top, room * size[0], size[1])


def build(screen, mode):
    found, front = parts(screen), int(THEMES[mode]["front"][1:], 16)
    screen["backgroundPic"] = f"{OWN}/{mode}/background.png"
    cover_pages(found, OWN, mode)
    for name in DIALS + MAKERS_TITLES:
        found[name]["visible"] = False
    for name in ("CircleBarPower", "CircleBarPower1", "SeekBarBat", "SeekBarBat2", "SeekBarBat3"):
        found[name].update(backgroundPic="", progressPic=NOTHING)
    for name in ROAD_AND_CAR:
        found[name]["backgroundPic"] = ""

    for name in ("TextViewSpeed1", "TextViewSpeed2", "TextViewSpeed3"):
        written_with(found[name], mode, "0123456789", DIGIT, *SPEED_AT, room=3)
    written_with(found["TextViewSpeedUnit"], mode, "km", UNIT, *UNIT_AT)
    written_with(found["TextViewGear"], mode, "PRND", (4 * GEAR, GEAR), *GEARS_AT)

    text(found["TextViewBatLevel"], BATTERY, 46, MIDDLE, front)
    text(found["TextViewRemainMileage"], RANGE, 46, MIDDLE, front)
    text(found["TextViewTotalMileage"], ODOMETER, 28, MIDDLE, front)
    text(found["TextViewTrip"], TRIP, 28, MIDDLE, front)
    text(found["TextViewTemp"], TEMPERATURE, 28, MIDDLE, front)
    text(found["TextViewTime"], TIME, 28, RIGHT, front)

    for name, box in (("Power", POWER_RAIL), ("Charging", CHARGING_RAIL)):
        add(screen, name, found["TextView1"], box, f"{OWN}/{name.lower()}.png")
    brakes = found["TextView_Breaklight"]["position"]
    place(found["TextView_Breaklight"], *BRAKE_LIGHTS_AT, brakes["width"], brakes["height"])
    keep_in_place(screen, found["Windowads"])


def main(maker, chrome):
    def draw():
        LOOK.draw_all(chrome, drawings())
        LOOK.save(Image.new("RGBA", (4, 4)), NOTHING)
        LOOK.cut_covers(OWN, THEMES)

    LOOK.build(maker, draw, {"daymode": lambda screen: build(screen, "Day"), "nightmode": lambda screen: build(screen, "Night"),
                             "navibar": lambda screen: build_sidebar(screen, OWN)})


if __name__ == "__main__":
    main(*sys.argv[1:])
