"""Puts a look with drawn instruments together. A look says where everything stands and which pictures it shows, the rest is the same for all."""
import copy
import itertools
import math
import pathlib
import sys
from dataclasses import dataclass, field

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "tools"))

from PIL import Image, ImageChops

from layout import parts, place, unpack
from looks import COUNTERS, ALWAYS_SHOWN, GEAR_PARTS, MAKER, NEEDLES, add, add_counter, add_slider, cover_pages, keep_in_place, own_key, put_in_front, show, signs, silence
from round_window import RoundWindow, add_needle, trim
from sidebar import build_sidebar
from too_fast import CHARGING_NUMBERS, HIGHEST_STOP, ICE_NUMBERS, RED_NUMBERS, stop_size

MODES = "Day", "Night"
FULL, PANEL = (1600, 600), (576, 600)
BRAKE_PART, LAYER_HEIGHT, LAYER_WIDTH = (125, 167), 330, 493
WARMER = 1, .945, .88
DARK_SHADES_END = 22
FEW_SHADES = 6
# A number that stands, and the pictures of its flap falling: as many as the display can show in that time.
FLAPS = 8
# These numbers never go down, but for the trip when it starts anew.
ONLY_UPWARDS = {"Odometer", "TripCounter", "Clock"}
# The second set of numbers in the same place as the usual ones, and its colour.
LIT_NUMBERS = {"Speed": ("LitSpeed", RED_NUMBERS), "Battery": ("LitBattery", RED_NUMBERS), "Outside": ("LitOutside", ICE_NUMBERS)}
CHARGING_POWER = {"PowerCounter": ("LitPower", CHARGING_NUMBERS)}
MAKERS_DISTANCE, DISTANCES = MAKER + "/{}Mode/distance/distance{}.png", range(1, 8)
LAMP_PARTS = {"TextView_nearLight": "low", "TextView_farLight": "high", "TextView_sideLight": "side", "TextView_rearFogLight": "fog",
              "TextView_turnLeft": "left", "TextView_turnRight": "right", "TextView_autoDr": "wheel", "TextView_stopSign": "hold", "TextView_seatBelts": "belt"}
NEVER_SHOWN = ("NightMode/adas/road.png", "DayMode/adas/adas_road.png", "NightMode/adas/light.png", "NightMode/adas/targcar.png",
               "NightMode/remainmileage_icon.png", "DayMode/remain_iconicon.png", *(f"NightMode/tirepre/{state}{tire}.png" for state in "gr" for tire in "1234"),
               *(f"{mode}Mode/speed/speedcircle.png" for mode in MODES), "DayMode/speed/l_front.png", "NightMode/speed/r_front.png",
               "DayMode/power/top.png", "DayMode/power/charge.png", "NightMode/power/r_front.png", "NightMode/power/eco&charge.png")


@dataclass
class Needle:
    """Its picture stands upright and reaches so far above and below the hub, which lies in the middle of its width."""
    picture: str
    width: int
    above: int
    below: int
    hub: tuple
    rests_at: float
    low: bool = False


@dataclass
class Slider:
    """A strip that slides behind a window. front lies over it."""
    picture: str
    box: tuple
    length: int
    front: str = ""


@dataclass
class Counter:
    box: tuple
    wheels: list
    front: str
    still: list
    seconds: list
    flaps: int = 1


@dataclass
class Face:
    """One screen. Lamps, the speed limit, the gears, the brake light and what shines with a gear are each a picture and its box. Without a box of its own, the brake light is one of the lamps.
    doors gives the middle of the window for the open doors, which is as large as the one for the distance."""
    counters: dict
    lamps: dict
    limit: tuple
    gears: tuple
    window: RoundWindow
    doors: tuple
    brake: tuple = ()
    needles: dict = field(default_factory=dict)
    sliders: dict = field(default_factory=dict)
    dials: str = ""
    bars: dict = field(default_factory=dict)
    shining_signs: dict = field(default_factory=dict)
    # Parts that only tell the helper something, and their boxes.
    hidden: dict = field(default_factory=dict)
    # The bars of the speed climb over the lines for the limit.
    limit_lies_low: bool = False

    def __post_init__(self):
        self.brake = self.brake or self.lamps["brake"]


class Wheels:
    """The counters of a look: sizes gives each kind of wheel its width and height, faces the wheels that look different,
    and between a sign between two wheels as (which wheel it stands before, sign, share of a wheel's width).
    Speed, battery and temperature get a second set of wheels in the same place, in the colour of their warning."""

    def __init__(self, own, sizes, faces=None, between=None, fades=False, flaps=False, turning=(), charging_glows=False):
        """Wheels that roll have a front that makes them look round, numbers that fade or stand on flaps have none. turning names the counters that roll while all others fade.
        With charging_glows, the number of the power turns green while the car charges."""
        self.own, self.sizes, self.faces, self.between, self.fades = own, sizes, {lit: dict.fromkeys(range(3), colour) for lit, colour in (*LIT_NUMBERS.values(), *CHARGING_POWER.values())} | (faces or {}), {"TireCounter": (1, "dot", .36)} | (between or {}), fades
        self.pictures_for_a_number, self.is_flat = FLAPS if flaps else 1, fades or flaps
        self.turning, self.lit_numbers = turning, LIT_NUMBERS | (CHARGING_POWER if charging_glows else {})

    def rolls(self, name):
        return not self.is_flat or name in self.turning

    def gap(self, name, wheel):
        return round(self.sizes[wheel][0] * self.between[name][2]) if name in self.between else 0

    def place(self, name, middle, wheel):
        (x, y), (width, height) = middle, self.sizes[wheel]
        whole = len(COUNTERS[name][1]) * width + self.gap(name, wheel)
        return wheel, (round(x - whole / 2), round(y - height / 2), whole, height)

    def places(self, **wanted):
        return {name: self.place(name, middle, wheel) for name, (middle, wheel) in (wanted | {lit: wanted[name] for name, (lit, _) in self.lit_numbers.items() if name in wanted}).items()}

    def strips(self, name, wheel):
        return [(wheel, numbers, self.faces.get(name, {}).get(at, "")) for at, numbers in enumerate(COUNTERS[name][1])]

    def fall(self, name):
        return self.pictures_for_a_number > 1 and name not in ONLY_UPWARDS

    def falling(self, *groups):
        """The strips that are needed a second time, with numbers falling to the one below."""
        return {strip for group in groups for name, (wheel, _) in group.items() if self.fall(name) for strip in self.strips(name, wheel)}

    def used(self, *groups):
        """Every strip and every sign between wheels that is needed, as (wheel, numbers, face) and (wheel, sign, width)."""
        counters = [(name, wheel) for group in groups for name, (wheel, _) in group.items()]
        return (sorted({strip for name, wheel in counters for strip in self.strips(name, wheel)}),
                sorted({(wheel, self.between[name][1], self.gap(name, wheel)) for name, wheel in counters if name in self.between}))

    def picture(self, mode, wheel, numbers, face="", down=False):
        return f"{self.own}/{mode}/{'_'.join(filter(None, ('down' * down, face, wheel, numbers.replace(' ', '_'))))}.png"

    def front(self, width, height):
        return f"{self.own}/front{width}x{height}.png"

    def fronts(self, *groups):
        return sorted({box[2:] for group in groups for name, (_, box) in group.items() if self.rolls(name)})

    def counters(self, mode, places):
        found = {}
        for name, (wheel, box) in places.items():
            width, gap = self.sizes[wheel][0], self.gap(name, wheel)
            before, sign = self.between[name][:2] if gap else (len(COUNTERS[name][1]), "")
            strips, falling = ([(self.picture(mode, *used, down), at * width + (gap if at >= before else 0), width) for at, used in enumerate(self.strips(name, wheel))] for down in (False, True))
            found[name] = Counter(box, strips, self.front(*box[2:]) if self.rolls(name) else "", [(self.picture(mode, wheel, sign), before * width, gap)] if gap else [], falling if self.fall(name) else strips if self.fades and name not in self.turning else [], self.pictures_for_a_number)
        return found


def stops(own, mode, dial, rests_at, low=False):
    centre, radius = dial
    reach, half = stop_size(radius)
    return {name: Needle(f"{own}/{picture}{radius}.png", 2 * half, reach, 2, centre, rests_at, low) for name, picture in (("LimitStop", f"{mode}/stop"), ("LitStop", "lit_stop"))}


def turns_of(dials):
    """How many degrees each needle turns at most. The stop does not need the whole dial."""
    words, turns = dials.split(), {}
    for dial, highest, degrees in zip(words[::4], words[2::4], map(float, words[3::4])):
        turns[f"{dial.title()}Needle"] = degrees
        if dial == "speed":
            turns |= dict.fromkeys(("LimitStop", "LitStop"), degrees * HIGHEST_STOP / float(highest))
    return turns


def clear_makers_pictures(look, own):
    """Pictures the maker's program shows by itself and no look of ours has room for."""
    nothing = Image.new("RGBA", (4, 4))
    for name in NEVER_SHOWN:
        look.save(nothing, f"{MAKER}/{name}")
    for car in (look.folder / MAKER / "NightMode/adas/car").glob("*.png"):
        look.save(nothing, car.relative_to(look.folder))
    look.save(nothing, nothing_of(own))
    for mode, steps in itertools.product(MODES, DISTANCES):
        look.save(nothing, MAKERS_DISTANCE.format(mode, steps))
    look.cut_covers(own, MODES)


def nothing_of(own):
    return f"{own}/nothing.png"


def fill_the_same(found, group, face, pattern, needle_pattern, own):
    for caption, name in LAMP_PARTS.items():
        show(found[caption], *face.lamps[name])
    silence(found["TextView_LimitSpeed"], nothing_of(own))
    show(found["TextView_LimitSpeed"], *face.limit)
    for name, (picture, box) in face.bars.items():
        add(group, name, pattern, box, picture, visible=name in ALWAYS_SHOWN, low=face.limit_lies_low and name.startswith("LimitLine"))
    for name, (picture, box) in face.shining_signs.items():
        add(group, name, pattern, box, picture, visible=name in ALWAYS_SHOWN)
    for name, slider in face.sliders.items():
        add_slider(group, name, pattern, slider.box, slider.picture, slider.length, slider.front)
    for name, counter in face.counters.items():
        add_counter(group, name, pattern, counter.box, counter.wheels, counter.front, counter.still, counter.seconds, counter.flaps)
    if "SpeedLine1" in face.bars or "WheelBridge1" in face.bars:
        for gears in [part for part in group.values() if isinstance(part, dict) and part.get("caption") in GEAR_PARTS]:
            put_in_front(group, gears)
    for name, box in face.hidden.items():
        add(group, name, pattern, box)
    if face.dials:
        add(group, "Dials", pattern, (0, 0, 1, 1))["text"] = face.dials
    turns = turns_of(face.dials)
    for name, needle in face.needles.items():
        add_needle(group, name, needle_pattern, needle.picture, needle.hub, needle.width, needle.above, needle.below, needle.rests_at, needle.low, turns.get(name))
    face.window.add_distance(group, pattern, needle_pattern, turns)


def show_gears(part, gears):
    pictures, box = gears
    signs(part, {letter: (pictures.format(letter), *box[2:]) for letter in "PRND"})
    place(part, *box)


def look_alike(one, other):
    """Chrome does not draw every picture exactly alike each time, so a few shades do not count, nor does the colour of what is transparent."""
    with Image.open(one) as first, Image.open(other) as second:
        return first.size == second.size and all(high <= FEW_SHADES for _, high in ImageChops.difference(*(picture.convert("RGBA").convert("RGBa") for picture in (first, second))).getextrema())


def dress_for_the_night(screen, group, pattern, look):
    """One screen serves day and night beside the phone. The helper swaps every picture from a folder "Day" for its twin. A needle gets a second one."""
    twin = lambda picture: picture.replace("/Day/", "/Night/")
    differs = lambda picture: "/Day/" in picture and not look_alike(look.folder / picture, look.folder / twin(picture))
    shared = {}
    for part in parts(screen).values():
        if differs(part.get("backgroundPic") or ""):
            shared.setdefault(part["backgroundPic"], []).append(str(part["id"]))
    add(group, "NightPictures", pattern, (0, 0, 1, 1), visible=False)["text"] = " ".join(" ".join((picture, *ids)) for picture, ids in shared.items())
    for key, needle in [(key, part) for key, part in group.items() if isinstance(part, dict) and part.get("caption") in NEEDLES and differs(part["pointerPic"])]:
        name = f"{needle['caption']}Night"
        group[own_key("pointer", name, key == own_key("pointer", needle["caption"], low=True))] = copy.deepcopy(needle) | {"caption": name, "id": NEEDLES[name], "pointerPic": twin(needle["pointerPic"]), "visible": False}


def add_time(group, pattern):
    """The helper reads the time for the wheels and hands from this part."""
    add(group, "Time", pattern, (0, 0, 1, 1))


def build_panel(screen, face, needle_pattern, look, own):
    found = parts(screen)
    found["Windowads"]["visible"] = False
    found["TextView_Ready"]["backgroundPic"] = ""
    for name in ("TextViewSpeedUnit", "TextViewSpeedUintDay", "TextView_remainMileage", "TextView_BatPer",
                 *(f"TextViewSpeed{count}_{mode}" for count in "123" for mode in MODES)):
        silence(found[name], nothing_of(own))
    pictures, box = face.gears
    show_gears(found["TextView_gearDay"], face.gears)
    show_gears(found["TextView_gear"], (pictures.replace("/Day/", "/Night/"), box))
    found["SeekBarBat"].update(backgroundPic=nothing_of(own), progressPic=nothing_of(own))
    fill_the_same(found, found["Window_driving"], face, copy.deepcopy(found["TextView_BatPer"]), needle_pattern, own)
    face.window.add_doors(found["Window_driving"], found["TextView_BatPer"], face.doors)
    picture, box = face.brake
    add(found["Window_driving"], "BrakeLight", found["TextView_BatPer"], box, picture)
    if "HourHand" in face.needles or "Clock" in face.counters:
        add_time(found["Window_driving"], found["TextView_BatPer"])
    dress_for_the_night(screen, found["Window_driving"], found["TextView_BatPer"], look)


def build_full(screen, face, own, mode):
    found, nothing = parts(screen), nothing_of(own)
    screen["backgroundPic"] = f"{own}/{mode}/background.png"
    needle_pattern, readings = copy.deepcopy(found["Pointer_Speed"]), copy.deepcopy(found["TextViewTrip"])
    for name in ("Pointer_Speed", "CircleBar_Speed", "fix_SpeedBg", "PointerPower", "fix_PowerBg", "fix_PowerBg1", "TextView15", "TextView17", "TextView2", "TextView23",
                 "TextView21"):
        found[name]["visible"] = False
    for name in ("TextView_Road", "TextView_Light", "TextView_Car", "TextView_TarCar", "TextView_Ready"):
        found[name]["backgroundPic"] = ""
    for name in ("CircleBarPower", "CircleBarPower1", "SeekBarBat", "SeekBarBat2", "SeekBarBat3"):
        found[name].update(backgroundPic="", progressPic=nothing)
    for name in ("TextViewSpeedUnit", "TextViewTrip", "TextViewRemainMileage", "TextViewTotalMileage", "TextViewTime", "TextViewBatLevel", "TextViewTemp",
                 *(f"TextViewSpeed{count}" for count in "123")):
        silence(found[name], nothing)

    cover_pages(found, own, mode)
    show_gears(found["TextViewGear"], face.gears)
    fill_the_same(found, screen, face, readings, needle_pattern, own)
    add_time(screen, readings)
    for name, part in found["WindowTirpre"].items():
        if isinstance(part, dict) and "caption" in part:
            silence(part, nothing)
            place(part, 0, 0, 1, 1)
    place(found["TextViewSaveInterval"], 0, 0, 1, 1)
    fix_doors_and_brake(screen, found, face, readings, own)


def fix_doors_and_brake(screen, found, face, pattern, own):
    """The maker's program puts the brake light at its own place in its window, so the window moves instead. It cannot begin above the screen,
    so a brake light up there is our own, which the helper lights, and the maker's shows nothing."""
    picture, (left, top, width, height) = face.brake
    if top < BRAKE_PART[1]:
        add(screen, "BrakeLight", pattern, face.brake[1], picture)
        picture, top = nothing_of(own), BRAKE_PART[1]
    show(found["TextView_Breaklight"], picture, (*BRAKE_PART, width, height))
    layer = left - BRAKE_PART[0], top - BRAKE_PART[1]
    for part in parts(found["WindowDoorStatus"]).values():
        part["backgroundPic"] = ""
    face.window.add_doors(screen, pattern, face.doors)
    keep_in_place(screen, found["Windowads"])
    place(parts(screen)["FixedLayer"], *layer, min(LAYER_WIDTH, FULL[0] - layer[0]), LAYER_HEIGHT)


def shade_on_the_panel(shade):
    """The panel swallows the darkest shades, so they become up to twice as light. Black stays black."""
    return shade * (1 + math.exp(-shade / DARK_SHADES_END))


def fit_to_the_panel(look, own):
    """The panel shows green and blue too strong. Pictures mixed this way look in the car as they were drawn."""
    for picture in (*(look.folder / own).rglob("*.png"), *(look.folder / MAKER / f"{mode}Mode/P3.png" for mode in MODES)):
        with Image.open(picture) as drawn:
            bands = drawn.convert("RGBA").split()
        mixed = [band.point([round(shade_on_the_panel(value) * share) for value in range(256)]) for band, share in zip(bands, WARMER)]
        Image.merge("RGBA", (*mixed, bands[3])).save(picture)


def build(look, own, maker, chrome, drawings, full, panel, fitted=False):
    """full gives the face of the wide screens by mode, and panel the one of the screen beside the phone."""
    windows = [list(dict.fromkeys(face(mode).window for mode in MODES)) for face in (panel, full)]

    def draw():
        look.draw_all(chrome, itertools.chain(drawings(), *(window.drawings() for pair in windows for window in pair)))
        for pair in windows:
            trim(pair)
        if fitted:
            fit_to_the_panel(look, own)
        clear_makers_pictures(look, own)

    needle_pattern = parts(unpack(pathlib.Path(maker, "daymode.ftu").read_bytes()))["Pointer_Speed"]
    look.build(maker, draw, {"phonelink": lambda screen: build_panel(screen, panel("Day"), needle_pattern, look, own),
                             **{f"{mode.lower()}mode": lambda screen, mode=mode: build_full(screen, full(mode), own, mode) for mode in MODES},
                             "navibar": lambda screen: build_sidebar(screen, own)})
