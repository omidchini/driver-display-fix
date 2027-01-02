"""What the looks after modern sports cars share: light numbers on a dark screen, a red ring for the limit, six panes for the doors, bars for the distance, and scales that bend."""
from bench import RedScale
from drawing import circle, placed, rect, shining, ticks, type_, wedge
from drawn_look import LAMP_COLOURS, Bars, DrawnLook, moved
from forge import Real, SHADE
from drawing import light as glow
from round_window import Scene
from segments import arrow, door_panes, door_places
from vintage_pictures import point

POWER_MARKS = 80, 40, 20, 10, 0, 10, 20, 40, 80
SPEED_MARKS = range(0, 241, 20)
ROOM = 4  # Around a piece of a scale, for its light.


def studio(colour1, colour2):
    """The light of these looks: a large soft lamp from the upper left and a narrow one from the right, with their strengths."""
    return dict(light1="-.45,-.72,.60", size1=".55,.18", colour1=colour1, light2=".94,-.05,.55", size2=".09,.6", colour2=colour2, room=".030,.032,.037", ceiling=".40,.42,.46", eye="900.", soft="true")


def fine_lines(c, r, lengths, on, parts, step, colour, width=1.8):
    """The lines of a dial between its first and its last value: short ones, longer at every second, longest at every step."""
    kinds = {lengths[0]: [], lengths[1]: [], lengths[2]: []}
    for number in range(parts + 1):
        kinds[lengths[2 if number % step == 0 else 1 if number % 2 == 0 else 0]].append(on(number / parts))
    return "".join(ticks(c, r, r * (1 - length), angles, width * (1 if length != lengths[2] else 2), colour) for length, angles in kinds.items())


def pieces_of_an_arc(name, hub, radius, wide, angles, colours):
    """Bars that together look like one bent line. angles gives where each begins and ends."""
    places, drawn = [], {}
    for number, (start, end) in enumerate(angles):
        corners = [point(hub, reach, angle) for reach in (radius - wide / 2, radius + wide / 2) for angle in (start, (start + end) / 2, end)]
        left, top = (int(min(values)) - ROOM for values in zip(*corners))
        right, below = (int(max(values)) + 1 + ROOM for values in zip(*corners))
        places.append(((left, top, right - left, below - top), f"{name}{number}"))
        drawn[f"{name}{number}"] = wedge((hub[0] - left, hub[1] - top), radius - wide / 2, radius + wide / 2, start - .2, end + .2, colours(number))
    return Bars(places, drawn)


def evenly(first, last, count):
    step = (last - first) / count
    return [(first + step * at, first + step * (at + 1)) for at in range(count)]


class LitScreen(RedScale, Real, DrawnLook):
    """The theme gives light, quiet, dim, red, pane, mark and gap. pane_size is that of a door's pane by layout, and stretch and weight are those of the numbers by kind of wheel."""
    pane_size, gap_step = {"full": (38, 24), "panel": (40, 24)}, 19
    sign = {"full": (72, 34), "panel": (72, 34)}  # Half the place of the doors, and of the distance.
    weight, stretch, scale_stretch = 600, 92, 100
    speed_ink = "light"

    def shapes(self, theme):
        return SHADE + glow("weak", 2.2)

    def number(self, sign, width, height, theme, face):
        return type_(sign, (0, height * .04), height, theme[face or "light"], self.weight, min(self.stretch, 165 * width / height))

    def scale_number(self, text, at, size, colour):
        return type_(text, at, size, colour, 600, self.scale_stretch)

    def between(self, sign, kind, width, height, theme):
        dot = height * .11
        return "".join(rect(-dot / 2, y - dot / 2, dot, dot, fill=theme["light"], rx=dot * .2) for y in ((height * .33,) if sign == "." else (-height * .14, height * .22)))

    def lamp(self, name, radius, theme, on):
        if name not in ("left", "right"):
            return super().lamp(name, radius, theme, on)
        sign = arrow(name, radius * .72, fill=LAMP_COLOURS[name] if on else theme["lamp_off"])
        return shining(sign) if on else sign

    def limit(self, width, height, theme, known):
        ring = circle(0, 0, width * .42, fill="none", stroke=theme["red"], stroke_width=width * .072)
        return ring if known else f'<g opacity=".16">{ring}</g>'

    def gear(self, letter, width, height, theme, chosen):
        return type_(letter, (0, height * .03), height * (.92 if chosen else .70), theme["light" if chosen else "dim"], 600, 100)

    def door_places(self, layout):
        wide, high = self.pane_size[layout.name]
        return door_places(wide + 5, high + 5)

    def closed_doors(self, theme, layout):
        return "".join(moved(pane, layout.doors) for pane in door_panes(self.door_places(layout), self.pane_size[layout.name], theme["pane"], theme["mark"]).values())

    def gap_bar(self, number, colour):
        high = 16 + number * 5
        return rect((number - 3) * self.gap_step - 6.5, 24 - high, 13, high, fill=colour, rx=3)

    def closed_gap(self, theme, layout):
        return "".join(moved(self.gap_bar(number, theme["pane"]), layout.window[0]) for number in range(7))

    def distance_hand(self, layout, theme):
        """For a look whose distance stands on a dial, as large as the window: its hand, and where it rests."""

    def scene_for(self, layout, theme):
        doors = {name: shining(pane) for name, pane in door_panes(self.door_places(layout), self.pane_size[layout.name], theme["red"], "#fff").items()}
        # Doors and distance have places of one size.
        across, down = self.sign[layout.name]
        found = self.distance_hand(layout, theme)
        if not found:
            return Scene(self.shapes(theme), "", "", doors, [self.gap_bar(number, theme["gap"]) for number in range(7)], area=(-across, -down, 2 * across, 2 * down))
        hand, rests_at = found
        larger = 100 / layout.window[1]
        grown = lambda content: placed(content, 0, 0, larger)
        return Scene(self.shapes(theme), "", "", {name: grown(pane) for name, pane in doors.items()}, hand=grown(hand.drawn), hand_rests_at=rests_at, hand_reach=tuple(round(size * larger, 6) - 1e-5 for size in (hand.side, hand.above, hand.below)),
                     doors_area=tuple(size * larger for size in (-across, -down, 2 * across, 2 * down)))
