"""Mechanical counters: every digit stands on a drum of its own, which turns behind its window."""
from drawing import rect

SMALL, SHADE_ON_SMALL_ONES = 46, .55


def drum_behind(width, height, colour):
    """One drum over the whole length of its strip, rounded off at its sides, with a dark gap to the next one."""
    gap = max(.7, width * .03)
    sides = '<linearGradient id="sides"><stop offset="0" stop-color="#000" stop-opacity=".55"/><stop offset=".14" stop-color="#000" stop-opacity="0"/><stop offset=".86" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".55"/></linearGradient>'
    return f"<defs>{sides}</defs>" + rect(0, 0, width, height, fill="#000") + "".join(rect(gap, 0, width - 2 * gap, height, fill=fill) for fill in (colour, "url(#sides)"))


def turned_away(width, height):
    """The drums get darker where they turn away above and below, and catch a little light above their middle. Small numbers would drown in the full shade."""
    strength = SHADE_ON_SMALL_ONES if height < SMALL else 1
    dark = "".join(f'<stop offset="{at}" stop-color="#000" stop-opacity="{share * strength:.3f}"/>' for at, share in ((0, .94), (.10, .66), (.24, .22), (.40, 0), (.58, 0), (.76, .26), (.90, .70), (1, .94)))
    glint = "".join(f'<stop offset="{at}" stop-color="#fff" stop-opacity="{share}"/>' for at, share in ((.16, 0), (.32, .13), (.50, 0)))
    down = 'x1="0" y1="0" x2="0" y2="1"'
    return f'<defs><linearGradient id="dark" {down}>{dark}</linearGradient><linearGradient id="glint" {down}>{glint}</linearGradient></defs>' + "".join(rect(0, 0, width, height, fill=f"url(#{name})") for name in ("glint", "dark"))


class NumberDrums:
    """Goes before the class of a drawn look. Its themes name the colour of the drums as "drum", and where a face has a drum of another colour, as "drum_<face>"."""
    limit_is_flat = False

    def wheel(self, width, height, theme, face):
        return drum_behind(width, height, theme.get(f"drum_{face}", theme["drum"]))

    def roundness(self, width, height):
        return turned_away(width, height)
