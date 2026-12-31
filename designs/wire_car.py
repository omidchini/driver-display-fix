"""A car of no make, drawn in thin lines from behind and above. Its doors and lids open in red. Everything is in metres: to the right, forwards and up."""
import math

from drawing import path, shining

# The body from the tail to the nose, as (forwards, half its width, its lower and its upper edge), then the glass and the roof above it as (forwards, half its width, height).
BODY = (-2.32, .86, .42, .98), (-2.10, .93, .36, 1.02), (-1.25, .93, .30, .95), (-.10, .94, .28, .92), (1.02, .92, .30, .88), (1.55, .90, .34, .82), (2.08, .80, .40, .70), (2.32, .56, .48, .60)
GLASS, ROOF = ((-1.62, .64, 1.0), (-.10, .76, .95), (1.18, .68, .90)), ((-.78, .54, 1.40), (-.10, .57, 1.43), (.28, .55, 1.41))
HOOD = (-.60, 1.26, .90), (.60, 1.26, .90), (.50, 2.06, .73), (-.50, 2.06, .73)
TRUNK = (-.64, -1.68, 1.01), (.64, -1.68, 1.01), (.74, -2.26, 1.0), (-.74, -2.26, 1.0)
# Where each door hangs and where it ends, and the side it is on.
DOORS = {"left_front": (-1, 1.02, -.10), "right_front": (1, 1.02, -.10), "left_back": (-1, -.10, -1.25), "right_back": (1, -.10, -1.25)}
HOOD_OPENS, TRUNK_OPENS, DOOR_OPENS = 48, -62, 58
HEIGHT_OF_THE_MIDDLE = .6


class Camera:
    """Looks down at the car by so many degrees, from so many metres away. A metre in the middle of the car is so many points long."""

    def __init__(self, down, away, metre):
        self.down, self.away, self.metre = math.radians(down), away, metre

    def __call__(self, spot):
        x, y, z = spot[0], spot[1], spot[2] - HEIGHT_OF_THE_MIDDLE
        depth = y * math.cos(self.down) - z * math.sin(self.down) + self.away
        larger = self.metre * self.away / depth
        return x * larger, -(y * math.sin(self.down) + z * math.cos(self.down)) * larger

    def outline(self, spots, closed=True):
        return "M" + "L".join("{:.1f} {:.1f}".format(*self(spot)) for spot in spots) + "Z" * closed


def turned(a, b, degrees):
    turn = math.radians(degrees)
    return a * math.cos(turn) - b * math.sin(turn), a * math.sin(turn) + b * math.cos(turn)


def lifted(lid, degrees):
    _, at, height = lid[0]
    return [(x, *(start + way for start, way in zip((at, height), turned(y - at, z - height, degrees)))) for x, y, z in lid]


def mirrored(spots):
    return [(-x, y, z) for x, y, z in spots]


def faces():
    """The body and the glass, from the front to the back, so that what is nearer covers what is behind."""
    left = lambda row: (-row[1], row[0], row[2])
    right = lambda row: (row[1], row[0], row[2])
    ends = [[(-x, y, low), (x, y, low), (x, y, high), (-x, y, high)] for y, x, low, high in (BODY[-1], BODY[0])]
    sides = [[(x, y, low), (x, y, high), (x2, y2, high2), (x2, y2, low2)] for (y, x, low, high), (y2, x2, low2, high2) in zip(BODY[::-1], BODY[-2::-1])]
    deck = [(-x, y, high) for y, x, _, high in BODY] + [(x, y, high) for y, x, _, high in BODY[::-1]]
    windows = [[right(low), right(following), right(roof_there), right(roof)] for low, following, roof, roof_there in zip(GLASS, GLASS[1:], ROOF, ROOF[1:])]
    yield ends[0]
    for side in sides:
        yield side
        yield mirrored(side)
    yield deck
    yield [left(GLASS[2]), right(GLASS[2]), right(ROOF[2]), left(ROOF[2])]
    for window in windows[::-1]:
        yield window
        yield mirrored(window)
    yield [*map(left, ROOF), *map(right, ROOF[::-1])]
    yield [left(GLASS[0]), right(GLASS[0]), right(ROOF[0]), left(ROOF[0])]
    yield ends[1]


def wheel(side):
    return [(side * .80 + across, -1.95, height) for across, height in ((-.13, 0), (-.13, .36), (.13, .36), (.13, 0))]


def rear_lamp(side):
    return [(side * x, -2.32, z) for x, z in ((.80, .74), (.40, .74), (.40, .88), (.80, .88))]


def drawn_shut(camera, line, inside, red, wide):
    thin = lambda spots, colour=line, share=.55, closed=True: path(camera.outline(spots, closed), fill="none", stroke=colour, stroke_width=round(wide * share, 2), stroke_linejoin="round")
    solid = lambda spots: path(camera.outline(spots), fill=inside, stroke=line, stroke_width=wide, stroke_linejoin="round")
    tail = thin([(-.86, -2.32, .60), (.86, -2.32, .60)], closed=False) + thin([(-.24, -2.32, .66), (.24, -2.32, .66), (.24, -2.32, .82), (-.24, -2.32, .82)])
    return "".join(map(solid, (wheel(-1), wheel(1), *faces()))) + thin(HOOD) + thin(TRUNK) + tail + "".join(thin(rear_lamp(side), red, .8) for side in (-1, 1))


def door(side, front, back):
    edge = {row[0]: row[1:] for row in BODY}
    (x, low, high), (x2, low2, high2) = edge[front], edge[back]
    slope, rear = -.63 * (front > 0), .30 * (back < -1)
    return [(side * x, front, low), (side * x, front, high), (side * .60, front + slope, 1.34), (side * .60, back + rear, 1.34), (side * x2, back, high2), (side * x2, back, low2)]


def swung(shape, side):
    (hinge_x, hinge_y, _), degrees = shape[0], side * DOOR_OPENS
    return [(*(start + way for start, way in zip((hinge_x, hinge_y), turned(x - hinge_x, y - hinge_y, degrees))), z) for x, y, z in shape]


def drawn_open(camera, inside, red, wide):
    """Every door and lid as it stands open, and the gap it leaves, each a drawing of its own to lie over the car."""
    parts = {"hood": (HOOD, lifted(HOOD, HOOD_OPENS)), "trunk": (TRUNK, lifted(TRUNK, TRUNK_OPENS))}
    parts |= {name: (shape := door(*where), swung(shape, where[0])) for name, where in DOORS.items()}
    red_part = lambda spots, share, filled: path(camera.outline(spots), fill=red, fill_opacity=filled, stroke=red, stroke_width=round(wide * share, 2), stroke_linejoin="round")
    return {name: shining(red_part(gap, .8, .16) + path(camera.outline(leaf), fill=inside) + red_part(leaf, 1.2, .42)) for name, (gap, leaf) in parts.items()}


def drawn_ground(camera, line, corner, wide):
    """A net of lines on the road, and four corners around the car."""
    along = "".join(camera.outline([(x / 2, -3.2, 0), (x / 2, 3.6, 0)], False) for x in range(-6, 7))
    across = "".join(camera.outline([(-3, y, 0), (3, y, 0)], False) for y in (-3.2, -2.2, -1.2, -.2, .8, 1.8, 2.8, 3.6))
    corners = "".join(camera.outline([(side * 2.1, y, 0), (side * 2.6, y, 0), (side * 2.6, y - math.copysign(.7, y), 0)], False) for side in (-1, 1) for y in (-2.75, 3.1))
    return path(along + across, stroke=line, stroke_width=wide, opacity=.55) + path(corners, fill="none", stroke=corner, stroke_width=wide * 2)
