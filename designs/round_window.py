"""The two round windows of a look: one shows the following distance, the other the car with its open doors."""
import copy
import itertools
import math
from dataclasses import dataclass, field

from PIL import Image

from layout import place
from looks import COUNTERS, DISTANCE_PARTS, NEEDLES, WAIT_FOR_THE_HELPER, add, add_counter, add_slider, own_key, put_in_front
from vintage_pictures import svg

DOORS = "left_front", "right_front", "left_back", "right_back", "hood", "trunk"
OWN_DOOR_PARTS = {"DoorCar": "car", **{f"Door{door.title().replace('_', '')}": door for door in DOORS}}


@dataclass
class Strip:
    """Slides behind a window. box is the window, size the whole strip, which starts at the window's upper left corner."""
    box: tuple
    size: tuple
    drawn: str
    front: str = ""


@dataclass
class Number:
    """The distance as one wheel of numbers around middle, each sign drawn around (0, 0). front lies over the wheel, drawn from its upper left corner."""
    middle: tuple
    size: tuple
    sign: callable
    fades: bool
    front: callable = None


@dataclass
class Scene:
    """Everything is drawn around (0, 0) in a window with a radius of 100. The marks light up one after another, the beam turns, the hand points to the distance
    from hand_at, and hand_reach says how far it reaches to each side, above and below, if that is less than the whole window. Of the echoes only the one at the distance shines, whenever the beam passes. With only_while_set, the marks go out again soon after the distance was set.
    shapes holds the colours the drawings refer to. doors gives each open door over the car."""
    shapes: str
    behind: str
    car: str
    doors: dict
    marks: list = field(default_factory=list)
    strips: dict = field(default_factory=dict)
    beam: str = ""
    hand: str = ""
    hand_rests_at: int = 0
    hand_reach: tuple = ()
    hand_at: tuple = (0, 0)
    echoes: list = field(default_factory=list)
    only_while_set: bool = False
    number: Number = None
    # What of each window is drawn: left, top, width and height around its middle. The doors have the same unless they are given their own.
    area: tuple = (-100, -100, 200, 200)
    doors_area: tuple = ()
    # The car lies over the numbers of the speed and shows only while something is open. Its picture has to cover them.
    doors_over_the_speed: bool = False
    # The same for the distance, for a moment after it was set.
    distance_over_the_speed: bool = False

    def trimmed_later(self):
        for kind, drawn in (("mark", self.marks), ("echo", self.echoes)):
            yield from ((f"{kind}{number}", content) for number, content in enumerate(drawn, 1))


def in_window(glass, content):
    (x, y), radius = glass
    return f'<g transform="translate({x} {y}) scale({radius / 100:.4f})">{content}</g>'


class RoundWindow:
    def __init__(self, look, folder, glass, scene):
        """glass is the middle and the radius of the window on the screen."""
        self.look, self.folder, self.glass, self.scene, self.trimmed = look, folder, glass, scene, {}

    def box(self, *area):
        """Where something drawn around the middle of the window stands on the screen."""
        left, top, width, height = area or self.scene.area
        (x, y), radius = self.glass
        first, last = (round(x + left * radius / 100), round(y + top * radius / 100)), (round(x + (left + width) * radius / 100), round(y + (top + height) * radius / 100))
        return *first, last[0] - first[0], last[1] - first[1]

    def picture(self, name):
        return f"{self.folder}/window_{name}.png"

    def drawn(self, name, content, box, length=None):
        """A picture of what lies in the box, or of a strip that begins there."""
        left, top, width, height = box
        (x, y), _ = self.glass
        width, height = length or (width, height)
        return self.picture(name), width, height, svg(width, height, self.scene.shapes + in_window(((x - left, y - top), self.glass[1]), content))

    def length(self, strip):
        """A strip is longer than its window in one direction only."""
        width, height = self.box(*strip.box)[2:]
        return tuple(size if long == wide else round(long * self.glass[1] / 100) for size, long, wide in zip((width, height), strip.size, strip.box[2:]))

    def number_box(self):
        (x, y), (width, height) = self.scene.number.middle, self.scene.number.size
        return self.box(x - width / 2, y - height / 2, width, height)

    def drawings(self):
        scene, whole, doors = self.scene, self.box(), self.box(*(self.scene.doors_area or self.scene.area))
        yield self.drawn("behind", scene.behind, whole)
        yield self.drawn("car", scene.car, doors)
        for name, content in scene.doors.items():
            yield self.drawn(name, content, doors)
        for name, content in scene.trimmed_later():
            yield self.drawn(name, content, whole)
        for name, strip in scene.strips.items():
            yield self.drawn(name, strip.drawn, self.box(*strip.box), self.length(strip))
            if strip.front:
                yield self.drawn(f"{name}_front", strip.front, self.box(*strip.box))
        for name, content, reach in (("beam", scene.beam, ()), ("hand", scene.hand, scene.hand_reach)):
            if reach:
                side, above, below = self.needle_size(reach)
                yield self.picture(name), 2 * side, above + below, svg(2 * side, above + below, scene.shapes + in_window(((side, above), self.glass[1]), content))
            elif content:
                yield self.drawn(name, content, whole)
        if scene.number:
            signs, (width, height) = COUNTERS["DistanceNumber"][1][0], self.number_box()[2:]
            scale = self.glass[1] / 100
            yield self.picture("numbers"), width, height * len(signs), svg(width, height * len(signs), scene.shapes + "".join(
                f'<g transform="translate({width / 2} {height * (at + .5)}) scale({scale:.4f})">{scene.number.sign(sign)}</g>' for at, sign in enumerate(signs)))
            if scene.number.front:
                yield self.picture("numbers_front"), width, height, svg(width, height, scene.number.front(width, height))

    def needle_size(self, reach):
        return tuple(math.ceil(size * self.glass[1] / 100) for size in reach)

    def add_doors(self, group, pattern, middle):
        """The window of the doors lies around this middle. DoorsStay tells the helper that the car always shows there, DoorsOverTheSpeed that it comes and goes."""
        left, top, width, height = self.box(*(self.scene.doors_area or self.scene.area))
        left, top = left + middle[0] - self.glass[0][0], top + middle[1] - self.glass[0][1]
        over = self.scene.doors_over_the_speed
        add(group, "DoorsOverTheSpeed" if over else "DoorsStay", pattern, (0, 0, 1, 1))
        for name, picture in OWN_DOOR_PARTS.items():
            part = add(group, name, pattern, (left, top, width, height), self.picture(picture))
            part["visible"] = False
            if over:
                put_in_front(group, part, over_the_numbers=True)

    def add_distance(self, group, pattern, needle_pattern, turns):
        scene = self.scene
        add(group, "Distance", pattern, self.box(), self.picture("behind"))["visible"] = False
        for name, box in self.trimmed.items():
            add(group, f"Distance{name.title()}", pattern, box, self.picture(name))["visible"] = False
        if scene.only_while_set:
            add(group, "DistanceOnlyWhileSet", pattern, (0, 0, 1, 1))
        for name, strip in scene.strips.items():
            add_slider(group, name, pattern, self.box(*strip.box), self.picture(name), self.length(strip), self.picture(f"{name}_front") if strip.front else "")
        if scene.number:
            box = self.number_box()
            add_counter(group, "DistanceNumber", pattern, box, strip := [(self.picture("numbers"), 0, box[2])], self.picture("numbers_front") if scene.number.front else "", seconds=strip if scene.number.fades else ())
        if scene.distance_over_the_speed:
            add(group, "DistanceOverTheSpeed", pattern, (0, 0, 1, 1))
            for part in [part for part in group.values() if isinstance(part, dict) and part.get("caption") in DISTANCE_PARTS]:
                put_in_front(group, part, over_the_numbers=True)
        left, top, width, height = self.box()
        for name, picture, content, rests_at in (("RadarBeam", "beam", scene.beam, 0), ("DistanceNeedle", "hand", scene.hand, scene.hand_rests_at)):
            if content and not (name == "DistanceNeedle" and scene.hand_reach):
                add_needle(group, name, needle_pattern, self.picture(picture), (left + width // 2, top + height // 2), width, height // 2, height - height // 2, rests_at)
        if scene.hand_reach:
            side, above, below = self.needle_size(scene.hand_reach)
            hub = tuple(round(middle + shift * self.glass[1] / 100) for middle, shift in zip(self.glass[0], scene.hand_at))
            add_needle(group, "DistanceNeedle", needle_pattern, self.picture("hand"), hub, 2 * side, above, below, scene.hand_rests_at, turns=turns["DistanceNeedle"])


def trim(windows):
    """The marks and echoes are small, and the display draws small pictures faster. By day and by night each keeps the same size."""
    for name, _ in windows[0].scene.trimmed_later():
        files = [window.look.folder / window.picture(name) for window in windows]
        drawn = [Image.open(file).convert("RGBA") for file in files]
        firsts, lasts = zip(*((edges[:2], edges[2:]) for edges in (picture.getbbox() for picture in drawn)))
        edges = *map(min, zip(*firsts)), *map(max, zip(*lasts))
        for window, file, picture in zip(windows, files, drawn):
            left, top, _, _ = window.box()
            small = picture.crop(edges)
            small.save(file)
            window.trimmed[name] = left + edges[0], top + edges[1], *small.size


def way_of(width, above, below, first, last):
    """How far a needle reaches to the left, up, to the right and down from its hub while it turns from one angle to the other."""
    corners = list(itertools.product((-(width // 2), width - width // 2), (-above, below)))
    turns = [math.radians(first + (last - first) * step / 360) for step in range(361)]
    across = [x * math.cos(turn) - y * math.sin(turn) for turn in turns for x, y in corners]
    down = [x * math.sin(turn) + y * math.cos(turn) for turn in turns for x, y in corners]
    return tuple(math.ceil(reach) + 1 for reach in (-min(across), -min(down), max(across), max(down)))


def add_needle(group, name, pattern, picture, hub, width, above, below, rests_at=0, low=False, turns=None):
    """Its picture stands upright and reaches so far above and below the hub, which lies in the middle of its width. A low one lies under the others.
    The display keeps a picture of the whole part in memory, so a part whose turn is known, in degrees, gets only the room for that."""
    part, (x, y) = copy.deepcopy(pattern), hub
    left, up, right, down = way_of(width, above, below, rests_at, rests_at + turns) if turns else (above,) * 4
    part.update(caption=name, id=NEEDLES[name], pointerPic=picture, pointerSize={"width": width, "height": above + below}, fixedPoint={"x": width // 2, "y": above},
                rotationPoint={"x": left, "y": up}, startAngle=rests_at, backgroundPic="", visible=name not in WAIT_FOR_THE_HELPER)
    place(part, x - left, y - up, left + right, up + down)
    group[own_key("pointer", name, low)] = part
