"""The car of wire_car seen from behind and from the left, in the thin amber lines of a screen in a cockpit. Its faces catch a little light, so that it looks solid."""
import math

from drawing import path, shining
from wire_car import BODY, DOORS, HOOD, HOOD_OPENS, TRUNK, TRUNK_OPENS, Camera, door, faces, lifted, mirrored, rear_lamp, swung

LIGHT = -.35, -.45, .82
WHEELS_AT, WHEEL, WHEEL_OUT = (-1.42, 1.40), .34, .95


class TurnedCamera(Camera):
    """Stands so many degrees to the left of the tail."""

    def __init__(self, left, down, away, metre):
        super().__init__(down, away, metre)
        self.left = math.radians(left)

    def turned(self, spot):
        x, y, z = spot
        return x * math.cos(self.left) - y * math.sin(self.left), x * math.sin(self.left) + y * math.cos(self.left), z

    def __call__(self, spot):
        return super().__call__(self.turned(spot))

    def distance(self, face):
        spots = [self.turned(spot) for spot in face]
        return sum(y * math.cos(self.down) - z * math.sin(self.down) for _, y, z in spots) / len(spots)


def brightness(face):
    (a, b, c) = (face[0], face[1], face[2])
    u, v = ([q - p for p, q in zip(a, other)] for other in (b, c))
    normal = u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]
    size = math.hypot(*normal) or 1
    return abs(sum(way * light for way, light in zip(normal, LIGHT))) / size


def wheel(side, y, r=WHEEL):
    return [(side * WHEEL_OUT, y + r * math.cos(math.radians(turn)), WHEEL + r * math.sin(math.radians(turn))) for turn in range(0, 360, 15)]


def drawn(camera, line, glass, wide):
    solid = lambda face, share=1.: path(camera.outline(face), fill=line, fill_opacity=round(.05 + .20 * brightness(face), 3), stroke=line, stroke_width=round(wide * share, 2), stroke_linejoin="round")
    back = lambda face: path(camera.outline(face), fill=glass)
    thin = lambda spots: path(camera.outline(spots), fill="none", stroke=line, stroke_width=round(wide * .6, 2), stroke_linejoin="round")
    lids = lambda face: thin(HOOD) + thin(TRUNK) if len(face) == 2 * len(BODY) else ""  # They lie in the deck, behind the glass.
    found = "".join(back(face) + solid(face, .8) + lids(face) for face in sorted(faces(), key=camera.distance, reverse=True))
    found += "".join(path(camera.outline(wheel(-1, y, r)), fill=glass, stroke=line, stroke_width=round(wide * share, 2)) for y in WHEELS_AT for r, share in ((WHEEL, 1), (WHEEL * .58, .7)))
    return found + "".join(thin(door(*DOORS[name])) for name in ("left_front", "left_back")) + "".join(thin(rear_lamp(side)) for side in (-1, 1))


def opened(camera, red, wide):
    """An open door or lid hangs on its opening, which glows. What is beyond the car is hidden by it."""
    leaves = {name: swung(door(*where), where[0]) for name, where in DOORS.items()} | {"hood": lifted(HOOD, HOOD_OPENS), "trunk": lifted(TRUNK, TRUNK_OPENS)}
    openings = {name: door(*where) for name, where in DOORS.items()} | {"hood": HOOD, "trunk": TRUNK}
    shape = lambda spots, seen, line: path(camera.outline(spots), fill=red, fill_opacity=seen, stroke=red, stroke_width=round(wide * line, 2), stroke_linejoin="round")
    hidden = '<defs><mask id="beyond" maskUnits="userSpaceOnUse" x="-400" y="-400" width="800" height="800"><rect x="-400" y="-400" width="800" height="800" fill="#fff"/>' + "".join(path(camera.outline(face), fill="#000") for face in faces()) + "</mask></defs>"
    beyond = lambda name, leaf: f'{hidden}<g mask="url(#beyond)">{leaf}</g>' if name.startswith("right") else leaf
    return {name: shining(shape(openings[name], .62, .6) + beyond(name, shape(leaf, .32, 1.2))) for name, leaf in leaves.items()}
