"""What every look of our own needs: drawing its pictures with Chrome and placing the parts of the maker's screens."""
import base64
import copy
import os
import pathlib
import shutil
import stat
import subprocess
import tempfile

from PIL import Image

from layout import in_drawing_order, pack, place, unpack

ROOT = pathlib.Path(__file__).resolve().parent.parent
FONTS = {500: ROOT / "fonts" / "inter_medium.ttf", 600: ROOT / "fonts" / "inter_semibold.ttf"}
MAKER = "theme_classic"
SHEET_WIDTH = 1600
MIDDLE, CENTRE, RIGHT = 36, 37, 38
FILLED_BY_THE_HELPER = {"Neon1": 50112, "Neon2": 50113, "Trip": 50101, "Time": 50102, "Temperature": 50103, "Power": 50104, "Charging": 50105, "Road": 50106,
                        "Horizon": 50107, "NightPictures": 50108, "DoorsStay": 50109, "DoorCar": 50110, "BrakeLight": 50111, "WheelBridge1": 50114, "WheelBridge2": 50119,
                        "DistanceOnlyWhileSet": 50115, "DistanceOverTheSpeed": 50100, "Ready": 50120, "BatteryLow": 50134, "Frost": 50135, "MuchPower": 50136, "Neutral": 50149, "StandingInNeutral": 50150, "Running": 50158, "Reverse": 50159, "LowTire": 50163, "LowTireLamp": 50171, "FlatTire": 50160, "FlatTireLamp": 50161, "TakeABreak": 50164, "PowerFlag": 50165, "PowerRail": 50166, "LimitToTheEnd": 50167, "LimitToTheSpeed": 50162, "MoreBrakeLight1": 50116, "MoreBrakeLight2": 50117, "TooFastSign1": 50118, "Dials": 50121, "DoorLeftFront": 50141, "DoorRightFront": 50142,
                        "DoorLeftBack": 50143, "DoorRightBack": 50144, "DoorTrunk": 50145, "DoorHood": 50146, "Distance": 50147, "DoorsOverTheSpeed": 50148,
                        **{f"{name}{number + 1}": first + number for name, first in (("DistanceMark", 50151), ("DistanceEcho", 50191)) for number in range(7)}}
BARS = {"SpeedBar": (50501, 48), "PowerBar": (50561, 16), "BatteryBar": (50581, 15), "SpeedLine": (50621, 49), "LimitLine": (50801, 31), "PowerLine": (50861, 33), "TemperatureBar": (50841, 16),
        "PowerStep": (50901, 48), "LowBatteryBar": (50951, 3), "FrostBar": (50961, 16), "TireBar": (50981, 10)}
FILLED_BY_THE_HELPER |= {f"{name}{number + 1}": first + number for name, (first, count) in BARS.items() for number in range(count)}
NIGHT_NEEDLES = 20
NEEDLES = {"SpeedNeedle": 90101, "PowerNeedle": 90102, "BatteryNeedle": 90103, "TemperatureNeedle": 90104, "HourHand": 90105, "MinuteHand": 90106, "RadarBeam": 90107,
           "LimitStop": 90108, "LitStop": 90109, "DistanceNeedle": 90110, "PowerWheel1": 90111, "PowerWheel2": 90112, "SpeedWheel1": 90113, "SpeedWheel2": 90114, "RangeNeedle": 90115, "LightNeedle": 90116, "RollingWheel": 90117, "TireNeedle": 90118} | {f"DistanceWheel{number}": 90140 + number for number in range(1, 4)}
NEEDLES |= {f"{name}Night": number + NIGHT_NEEDLES for name, number in NEEDLES.items()}
SLIDERS = {"HorizonBall": 50122, "UsingColumn": 50123, "ChargingColumn": 50124, "BatteryColumn": 50125,
           "DistanceTape": 50126, "DistancePulse": 50127, "Phosphor": 50128, "BatteryPictures": 50129, "PowerBall": 50130, "RisingCharge": 50131, "PowerTape": 50132, "SpeedTape": 50133, "BatteryTape": 50137, "TemperatureColumn": 50138, "RangeColumn": 50139, "SpeedColumn": 50140, "TireColumn": 50168, "LowBatteryColumn": 50169, "FrostColumn": 50170}
SLIDER_WINDOWS, FRONTS = 110131, 50
DIGITS = "01234567890"
COUNTERS = {"Odometer": (50201, [DIGITS] * 7), "TripCounter": (50211, [DIGITS] * 5), "RangeCounter": (50221, [DIGITS] * 3),
            "Clock": (50231, ["0120", DIGITS, "0123450", DIGITS]), "Speed": (50241, [DIGITS] * 3),
            "Battery": (50251, [DIGITS] * 3), "Outside": (50261, ["+-", DIGITS, DIGITS]), "SpeedLimit": (50271, [DIGITS] * 3),
            "PowerCounter": (50281, ["+-", DIGITS, DIGITS]), "DistanceNumber": (50291, [DIGITS]), "LitSpeed": (50601, [DIGITS] * 3), "LightCounter": (50294, [DIGITS] * 3),
            "LitBattery": (50611, [DIGITS] * 3), "LitOutside": (50616, ["+-", DIGITS, DIGITS]), "TireCounter": (50297, [DIGITS] * 2), "LitPower": (50604, ["+-", DIGITS, DIGITS])}
WAIT_FOR_THE_HELPER = "SpeedLimit", "LitSpeed", "LitBattery", "LitOutside", "LitPower", "LimitStop", "LitStop", "DistanceNumber", "DistanceTape", "DistancePulse", "Phosphor", "RadarBeam", "DistanceNeedle"
COUNTER_WINDOWS, SECOND_STRIPS = 110111, 100
# Parts are drawn in this order, so the needles come after everything else, and every needle has its twin for the night beside it.
# A needle that lies low is drawn before all the others, and those that sweep over small dials come last: the hands of the clock, then the one for the speed with its stop.
NEEDLES_IN_ORDER = sorted(NEEDLES, key=lambda name: (name.startswith(("Speed", "Limit", "Lit")), name.startswith(("Hour", "Minute")), NEEDLES[name] % NIGHT_NEEDLES))
LOW = "Low"
GEAR_PARTS = "TextViewGear", "TextView_gearDay", "TextView_gear"
# The wheels of a watch lie under everything else, and its bridge over them.
TURNING_WHEELS = [name for name in NEEDLES_IN_ORDER if "Wheel" in name]
OVER_THE_WHEELS = "WheelBridge1", "WheelBridge2"
# The helper moves the flag, and never hides it.
ALWAYS_SHOWN = *OVER_THE_WHEELS, "PowerFlag"
# What takes the place of the speed lies over its numbers, the doors above the distance.
OVER = "Over"
DOOR_PARTS = "DoorCar", "DoorLeftFront", "DoorRightFront", "DoorLeftBack", "DoorRightBack", "DoorTrunk", "DoorHood"
DISTANCE_PARTS = "Distance", *(f"DistanceMark{number}" for number in range(1, 8)), "DistanceNumber"
ORDER = *TURNING_WHEELS, *OVER_THE_WHEELS, *(LOW + name for name in FILLED_BY_THE_HELPER if name.startswith("LimitLine")), *(name for name in FILLED_BY_THE_HELPER if name not in OVER_THE_WHEELS and not name.startswith("LowBatteryBar")), *GEAR_PARTS, *SLIDERS, *(name for name in FILLED_BY_THE_HELPER if name.startswith("LowBatteryBar")), *COUNTERS, *(OVER + name for name in (*DISTANCE_PARTS, *DOOR_PARTS)), *(LOW + name for name in NEEDLES_IN_ORDER), *(name for name in NEEDLES_IN_ORDER if name not in TURNING_WHEELS)
FIXED_LAYER = 110105
FIRST_OWN_NUMBER = 101
COVERS = ("above", 0, 250), ("below", 544, 56), ("middle", 232, 312)


def clear(folder):
    """Folders copied from the display can be write-protected."""
    def unprotect(remove, path, _):
        os.chmod(path, stat.S_IWRITE)
        remove(path)

    if folder.exists():
        shutil.rmtree(folder, onexc=unprotect)


class Look:
    def __init__(self, name, faces=None):
        """faces gives more fonts for the drawings, each a name and its file."""
        self.folder = ROOT / "build" / name / "ui"
        self.faces = [("Look", weight, file) for weight, file in FONTS.items()] + [(name, "100 900;font-stretch:50% 125%", file) for name, file in (faces or {}).items()]

    def save(self, picture, name):
        file = self.folder / name
        file.parent.mkdir(parents=True, exist_ok=True)
        picture.save(file, optimize=True)

    def draw_all(self, chrome, drawings):
        """Draws every (file, width, height, content) on one large sheet and cuts it up."""
        sheet, left, top, row = [], 0, 0, 0
        for name, width, height, content in drawings:
            if left + width > SHEET_WIDTH:
                left, top, row = 0, top + row, 0
            sheet.append((name, (left, top, left + width, top + height), content))
            left, row = left + width, max(row, height)
        page = "".join(f'<div style="position:absolute;overflow:hidden;left:{box[0]}px;top:{box[1]}px;width:{box[2] - box[0]}px;'
                       f'height:{box[3] - box[1]}px">{content}</div>' for _, box, content in sheet)
        fonts = "".join(f"@font-face{{font-family:{name};font-weight:{weight};src:url(data:font/ttf;base64,"
                        f"{base64.b64encode(file.read_bytes()).decode()})}}" for name, weight, file in self.faces)
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
            web, shot = pathlib.Path(folder, "sheet.html"), pathlib.Path(folder, "sheet.png")
            web.write_text(f'<!doctype html><meta charset="utf-8"><style>{fonts}*{{margin:0}}svg{{display:block}}</style>{page}', encoding="utf-8")
            subprocess.run([chrome, "--headless=new", "--disable-gpu", f"--user-data-dir={folder}/profile", "--hide-scrollbars",
                            "--default-background-color=00000000", f"--window-size={SHEET_WIDTH},{top + row}", f"--screenshot={shot}",
                            web.as_uri()], check=True, timeout=110, capture_output=True)
            with Image.open(shot) as drawn:
                for name, box, _ in sheet:
                    self.save(drawn.crop(box), name)

    def cut_covers(self, own, modes):
        """Pieces of the background: two hide the swipe pages above and below the middle, one lies behind a page."""
        for mode in modes:
            with Image.open(self.folder / own / mode / "background.png") as whole:
                for name, top, height in COVERS:
                    self.save(whole.crop((554, top, 1047, top + height)), f"{own}/{mode}/{name}.png")

    def build(self, maker, draw, screens, font=True):
        clear(self.folder)
        shutil.copytree(maker, self.folder)
        draw()
        if font:
            shutil.copyfile(FONTS[500], self.folder / "font.ttf")
        for name, build in screens.items():
            screen = unpack(pathlib.Path(maker, f"{name}.ftu").read_bytes())
            build(screen)
            (self.folder / f"{name}.ftu").write_bytes(pack(in_drawing_order(screen)))


def keep_in_place(screen, page):
    """Moves everything on a swipe page to a layer below the pages that stays when another page is swiped in."""
    is_part = lambda value: isinstance(value, dict) and "caption" in value
    layer = {name: value for name, value in page.items() if not is_part(value)} | {"caption": "FixedLayer", "id": FIXED_LAYER}
    layer |= {name: page.pop(name) for name in list(page) if is_part(page[name])}
    others = dict(screen)
    screen.clear()
    screen.update({"window__0": layer} | others)


def cover_pages(found, own, mode):
    found["TextView1"]["backgroundPic"] = f"{own}/{mode}/above.png"
    found["TextView3"]["backgroundPic"] = f"{own}/{mode}/below.png"


def write(part, size, how, colour, bold=False):
    part.update(fontSize=size, alignment=how, bold=bold)
    part["colorTab"]["color0"] = colour


def signs(part, pictures):
    """Lets a part write with pictures, each given as sign: (picture, width, height). Signs without a picture are left out."""
    part.update(charsetTab=[{"char": ord(sign), "pic": picture, "size": {"width": width, "height": height}}
                            for sign, (picture, width, height) in pictures.items()], backgroundPic="", alignment=0)


def silence(part, nothing):
    """The maker's program shows some parts again and again. Such a part stays, but every sign it writes is missing."""
    signs(part, {" ": (nothing, 1, 1)})


def text(part, box, size, how, colour):
    place(part, *box)
    write(part, size, how, colour)


def show(part, picture, box):
    part["backgroundPic"] = picture
    place(part, *box)


def add(group, name, pattern, box, picture="", visible=False, low=False):
    """A part the maker's program does not know. The helper finds it by its id."""
    part = copy.deepcopy(pattern)
    part.update(caption=name, id=FILLED_BY_THE_HELPER[name], backgroundPic=picture, text="", visible=visible, touchable=False)
    place(part, *box)
    group[own_key("textview", name, low)] = part
    return part


def own_key(kind, name, low=False):
    return f"{kind}__{FIRST_OWN_NUMBER + ORDER.index(LOW * low + name)}"


def put_in_front(group, part, over_the_numbers=False):
    """Our own bars and lines are drawn after the parts of the maker. The gears can stand over them, and still under every needle."""
    (key,) = (key for key, child in group.items() if child is part)
    group[own_key(key.split("__")[0], OVER * over_the_numbers + part["caption"])] = group.pop(key)


def add_counter(group, name, pattern, box, wheels, front, still=(), seconds=(), flaps=1):
    """A counter whose wheels roll. Every wheel is (picture, left, width), its picture being one strip with the numbers COUNTERS gives it.
    front lies over all of them, and still holds pictures between the wheels, as (picture, left, width).
    seconds gives every wheel a second strip, and the helper fades from one number to the next.
    With flaps, every number is followed by the pictures of its flap as it falls, and flaps says how many pictures that makes for each number.
    The second strip then shows the numbers falling to the one below."""
    left, top, width, height = box
    first, numbers = COUNTERS[name]
    strips, seconds = ([(f"{name}{number + 1}{ending}", first + number + further, *wheel, height * len(numbers[number]) * flaps) for number, wheel in enumerate(pictures)]
                       for pictures, ending, further in ((wheels, "", 0), (seconds, "Second", SECOND_STRIPS)))
    fixed = [(f"{name}Still{number}", first + number, *picture, height) for number, picture in enumerate((*still, *([(front, 0, width)] if front else [])), len(wheels))]
    add_window(group, name, COUNTER_WINDOWS + list(COUNTERS).index(name), pattern, box, (*strips, *seconds, *fixed))


def add_slider(group, name, pattern, box, picture, length, front=""):
    """A strip that slides behind a window, up and down, or sideways if length is a pair of its width and height. front lies over it."""
    width, height = box[2:]
    strips = [(name, SLIDERS[name], picture, 0, *(length if isinstance(length, tuple) else (width, length)))] + ([(f"{name}Still", SLIDERS[name] + FRONTS, front, 0, width, height)] if front else [])
    add_window(group, f"{name}Window", SLIDER_WINDOWS + SLIDERS[name] - SLIDERS["HorizonBall"], pattern, box, strips)


def add_window(group, caption, number, pattern, box, strips):
    """The interface cuts off what reaches over the edge of a window. Every strip is (caption, id, picture, left, width, height)."""
    window = {"backgroundColor": -1, "backgroundPic": "", "caption": caption, "hideTimeOut": -1, "id": number, "modal": False,
              "touchable": False, "visible": caption.removesuffix("Window") not in WAIT_FOR_THE_HELPER}
    place(window, *box)
    for order, (caption, number, picture, at, wide, high) in enumerate(strips, 1):
        part = copy.deepcopy(pattern)
        part.update(caption=caption, id=number, backgroundPic=picture, text="", visible=True, touchable=False)
        place(part, at, 0, wide, high)
        window[f"textview__{order}"] = part
    group[own_key("window", window["caption"].removesuffix("Window"))] = window
