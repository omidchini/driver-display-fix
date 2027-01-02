"""What shows that the car is too fast: numbers with a red lamp inside, and a stop on the rim of the dial that the speed needle strikes."""
from drawing import circle, path, placed, rect

RED_NUMBERS, ICE_NUMBERS, CHARGING_NUMBERS = "red", "ice", "green"
# What a warning makes of a number: the light around it and the number itself, its ink on something light, and the lamp inside a wheel.
LIGHTS = {RED_NUMBERS: ("#ff2a16", "#ff7257", "#c4060e", "#7a160d", "#260504"), ICE_NUMBERS: ("#1f8dff", "#a6e2ff", "#0b62c4", "#14497a", "#051526"),
          CHARGING_NUMBERS: ("#1fd05a", "#8cf5a8", "#0b7a34", "#135a2c", "#04170a")}
# The stop is drawn for a dial with this radius, around its hub. Its arm tapers like the needle, whose edge arrives in the middle.
DRAWN_FOR, ARM = 192, "M-1.2 -190H7.2L4.6 -162Q3 -159.5 1.4 -162L.2 -166Z"


# In km/h, above the highest limit the helper takes for one.
HIGHEST_STOP = 155
LIMIT_LINES = range(5, HIGHEST_STOP + 1, 5)


def stop_size(radius):
    """How far the stop reaches from the hub, and half its width."""
    return round(radius * 1.08), round(radius * .145)


def stop(radius, clamp, colour):
    """A clamp on the rim holds an arm in the colour of the needle."""
    return placed(f'<g transform="translate(2 3)" opacity=".45">{path(ARM, fill="#000")}</g>' + path(ARM, fill=colour) + clamp, 0, 0, radius / DRAWN_FOR)


def shining_stop(radius):
    """Lies over the arm. The clamp above it stays free."""
    return placed('<defs><filter id="shine" x="-300%" y="-100%" width="700%" height="300%"><feGaussianBlur stdDeviation="3.2"/></filter><clipPath id="below"><rect x="-30" y="-180" width="60" height="180"/></clipPath></defs>'
                  f'<g clip-path="url(#below)"><g filter="url(#shine)">{path(ARM, fill="#ff2a18", stroke="#ff2a18", stroke_width=7)}</g>{path(ARM, fill="#ff8a6c")}</g>', 0, 0, radius / DRAWN_FOR)


def cap(outer, inner):
    """The cap of the hub, small, where the arm is held."""
    return circle(3, -191, 6.6, fill="#0a0a0b") + circle(3, -191, 5.5, fill=outer) + circle(3, -191, 2.4, fill=inner)


def lit_number(number, box, kind=RED_NUMBERS):
    """Any number in the light of a red lamp, or of an ice blue one. A glow it had before does not count as part of it. The light fades out before the edge of the box, which cuts off everything.
    The filter gets that box, because a plain line such as a minus has no height of its own, and a filter measured by it would draw nothing."""
    left, top, width, height = box
    edge, (glow, core, *_) = height * .05, LIGHTS[kind]
    return (f'<defs><filter id="{kind}_light" filterUnits="userSpaceOnUse" x="{left:.2f}" y="{top:.2f}" width="{width}" height="{height}"><feComponentTransfer in="SourceAlpha" result="shape"><feFuncA type="linear" slope="2.5" intercept="-1.5"/></feComponentTransfer>'
            f'<feGaussianBlur in="shape" stdDeviation="{height * .045:.2f}" result="far"/>'
            f'<feFlood x="{left + edge:.2f}" y="{top + edge:.2f}" width="{width - 2 * edge:.2f}" height="{height - 2 * edge:.2f}" flood-color="{glow}"/><feGaussianBlur x="{left:.2f}" y="{top:.2f}" width="{width}" height="{height}" stdDeviation="{edge / 2:.2f}"/><feComposite in2="far" operator="in" result="glow"/>'
            f'<feFlood flood-color="{core}"/><feComposite in2="shape" operator="in" result="core"/><feMerge><feMergeNode in="glow"/><feMergeNode in="glow"/><feMergeNode in="core"/></feMerge></filter></defs>'
            f'<g filter="url(#{kind}_light)">{number}</g>')


def inked(number, box, colour):
    """A number in another colour."""
    return f'<defs><filter id="ink" filterUnits="userSpaceOnUse" x="{box[0]}" y="{box[1]}" width="{box[2]}" height="{box[3]}"><feFlood flood-color="{colour}"/><feComposite in2="SourceAlpha" operator="in"/></filter></defs><g filter="url(#ink)">{number}</g>'


def warning_ink(number, box, kind=RED_NUMBERS):
    """On something light a glow would wash the number out, so there it changes its colour only."""
    return inked(number, box, LIGHTS[kind][2])


def in_a_bright_window(number, box, kind):
    """Where all numbers glow red at night, one that warns stands dark in a bright window."""
    window, ink = ("#62c4ff", "#03121c") if kind == ICE_NUMBERS else ("#ff4a30", "#160302")
    return rect(*box, fill=window) + inked(number, box, ink)


def lit_wheel(width, height, count, kind=RED_NUMBERS):
    """The lamp shines through the wheel behind every number."""
    lamp = f'<defs><radialGradient id="lamp" r=".75"><stop offset="0" stop-color="{LIGHTS[kind][3]}"/><stop offset="1" stop-color="{LIGHTS[kind][4]}"/></radialGradient></defs>'
    return lamp + rect(0, 0, width, height * count, fill="#000") + "".join(rect(.7, height * at, width - 1.4, height, fill="url(#lamp)") for at in range(count))
