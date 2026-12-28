"""What every look of our own needs: drawing its pictures with Chrome and placing the parts of the maker's screens."""
import base64
import copy
import pathlib
import shutil
import subprocess
import tempfile

from PIL import Image

from layout import pack, place, unpack

ROOT = pathlib.Path(__file__).resolve().parent.parent
FONTS = {500: ROOT / "fonts" / "inter_medium.ttf", 600: ROOT / "fonts" / "inter_semibold.ttf"}
MAKER = "theme_classic"
SHEET_WIDTH = 1600
MIDDLE, CENTRE, RIGHT = 36, 37, 38
FILLED_BY_THE_HELPER = {"Trip": 50101, "Time": 50102, "Temperature": 50103, "Power": 50104, "Charging": 50105, "Road": 50106,
                        "Horizon": 50107, "DoorCar": 50110}
NEEDLES = {"SpeedNeedle": 90101, "PowerNeedle": 90102, "BatteryNeedle": 90103, "TemperatureNeedle": 90104}
DIGITS = "01234567890"
COUNTERS = {"Odometer": (50201, [DIGITS] * 7), "TripCounter": (50211, [DIGITS] * 5), "RangeCounter": (50221, [DIGITS] * 3),
            "Clock": (50231, ["0120", DIGITS, "0123450", DIGITS]), "Speed": (50241, [DIGITS] * 3),
            "Battery": (50251, [DIGITS] * 3), "Outside": (50261, [" -", DIGITS, DIGITS]), "SpeedLimit": (50271, [" 123456789 ", DIGITS, DIGITS]),
            "PowerCounter": (50281, [" -", DIGITS, DIGITS])}
COUNTER_WINDOWS = 110111
# Parts are drawn in this order, so the needles come after everything else.
ORDER = *FILLED_BY_THE_HELPER, *COUNTERS, *NEEDLES
FIXED_LAYER = 110105
FIRST_OWN_NUMBER = 101
COVERS = ("above", 0, 250), ("below", 544, 56), ("middle", 232, 312)


class Look:
    def __init__(self, name):
        self.folder = ROOT / "build" / name / "ui"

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
        fonts = "".join(f"@font-face{{font-family:Look;font-weight:{weight};src:url(data:font/ttf;base64,"
                        f"{base64.b64encode(file.read_bytes()).decode()})}}" for weight, file in FONTS.items())
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
            web, shot = pathlib.Path(folder, "sheet.html"), pathlib.Path(folder, "sheet.png")
            web.write_text(f'<!doctype html><meta charset="utf-8"><style>{fonts}*{{margin:0}}svg{{display:block}}</style>{page}', encoding="utf-8")
            subprocess.run([chrome, "--headless=new", "--disable-gpu", f"--user-data-dir={folder}/profile", "--hide-scrollbars",
                            "--default-background-color=00000000", f"--window-size={SHEET_WIDTH},{top + row}", f"--screenshot={shot}",
                            web.as_uri()], check=True, timeout=50, capture_output=True)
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
        shutil.copytree(maker, self.folder, dirs_exist_ok=True)
        draw()
        if font:
            shutil.copyfile(FONTS[500], self.folder / "font.ttf")
        for name, build in screens.items():
            screen = unpack(pathlib.Path(maker, f"{name}.ftu").read_bytes())
            build(screen)
            (self.folder / f"{name}.ftu").write_bytes(pack(screen))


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


def add(group, name, pattern, box, picture="", visible=False):
    """A part the maker's program does not know. The helper finds it by its id."""
    part = copy.deepcopy(pattern)
    part.update(caption=name, id=FILLED_BY_THE_HELPER[name], backgroundPic=picture, text="", visible=visible, touchable=False)
    place(part, *box)
    group[own_key("textview", name)] = part
    return part


def own_key(kind, name):
    return f"{kind}__{FIRST_OWN_NUMBER + ORDER.index(name)}"


def add_counter(group, name, pattern, box, wheels, front, still=()):
    """A counter whose wheels roll. Every wheel is (picture, left, width), its picture being one strip with the numbers COUNTERS gives it.
    front lies over all of them, and still holds pictures between the wheels, as (picture, left, width)."""
    left, top, width, height = box
    first, numbers = COUNTERS[name]
    window = {"backgroundColor": -1, "backgroundPic": "", "caption": name, "hideTimeOut": -1, "id": COUNTER_WINDOWS + list(COUNTERS).index(name), "modal": False,
              "touchable": False, "visible": name != "SpeedLimit"}
    place(window, *box)
    strips = [(f"{name}{number + 1}", first + number, *wheel, height * len(numbers[number])) for number, wheel in enumerate(wheels)]
    fixed = [(f"{name}Still{number}", first + number, *picture, height) for number, picture in enumerate((*still, (front, 0, width)), len(wheels))]
    for order, (caption, number, picture, at, wide, high) in enumerate((*strips, *fixed), 1):
        part = copy.deepcopy(pattern)
        part.update(caption=caption, id=number, backgroundPic=picture, text="", visible=True, touchable=False)
        place(part, at, 0, wide, high)
        window[f"textview__{order}"] = part
    group[own_key("window", name)] = window
