import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from tests import test_extras
from tests.test_extras import LIMIT_WINDOW, MAKERS_LIMIT_SIGN, MakerString, Place, TIME

ODOMETER, TRIP, RANGE, CLOCK, SPEED, BATTERY, OUTSIDE, LIMIT, POWER = range(50201, 50291, 10)
LIT_SPEED, LIT_SPEED_WINDOW = 50601, 110121
FADING = 100
LIBRARY = test_extras.ROOT / "build" / "wheels.dll"
HEIGHT = 40
CELLS = {CLOCK: 4, CLOCK + 2: 7, OUTSIDE: 2, POWER: 2, test_extras.LIT_OUTSIDE[0]: 2, test_extras.LIT_POWER[0]: 2}
TICK = 0.02


def setUpModule():
    test_extras.build(LIBRARY)


class Wheels(test_extras.Helper, unittest.TestCase):
    """Every wheel is a strip of numbers that slides behind a window as high as one number."""
    built = LIBRARY

    def fit(self, first, count, *others):
        self.wheels = [first + number for number in range(count)]
        for wheel in self.wheels:
            self.places[wheel] = Place(0, 0, 26, HEIGHT * CELLS.get(wheel, 11))
        self.open(*self.wheels, *others)

    def shown_by_wheels(self):
        return [round(-self.places[wheel].top / HEIGHT, 2) for wheel in self.wheels]

    def settle(self, **car):
        for _ in range(300):
            self.car(after=TICK, **car)

    def test_the_odometer_stands_at_its_value_at_once(self):
        self.fit(ODOMETER, 7)
        self.car(odometer=41_362_200)
        self.assertEqual([0, 4, 1, 3, 6, 2, 2], self.shown_by_wheels())

    def test_the_odometer_never_shows_a_kilometre_the_car_has_not_driven(self):
        self.fit(ODOMETER, 7)
        self.car(odometer=41_362_899)
        self.assertEqual([0, 4, 1, 3, 6, 2], self.shown_by_wheels()[:6])

    def test_a_full_wheel_takes_the_next_one_along(self):
        self.fit(ODOMETER, 7)
        self.car(odometer=29_999_950)
        self.assertEqual([0, 2.5, 9.5, 9.5, 9.5, 9.5, 9.5], self.shown_by_wheels())
        self.settle(odometer=30_000_000)
        self.assertEqual([0, 3, 0, 0, 0, 0, 0], self.shown_by_wheels())

    def test_the_trip_rolls_its_tenths_all_the_time(self):
        self.fit(TRIP, 5)
        self.car(trip=12_345)
        self.assertEqual([0, 0, 1, 2, 3.45], self.shown_by_wheels())
        self.fit(TRIP, 5)
        self.car(trip=1_000_000)
        self.assertEqual([1, 0, 0, 0, 0], self.shown_by_wheels())
        self.fit(TRIP, 5)
        self.car(trip=10_000_000)
        self.assertEqual([0, 0, 0, 0, 0], self.shown_by_wheels())

    def test_the_range_keeps_its_zeros(self):
        """The car sends miles."""
        for left, wheels in ((0, [0, 0, 0]), (54, [0, 8, 7]), (139, [2, 2, 4]), (800, [9, 9, 9])):
            self.fit(RANGE, 3)
            self.car(left=left)
            self.assertEqual(wheels, self.shown_by_wheels(), left)

    def test_counters_follow_the_unit_of_the_car(self):
        for first, count, wheels in ((ODOMETER, 7, [0, 1, 8, 6, 4, 1, 1]), (TRIP, 5, [0, 0, 1, 0, 0]), (RANGE, 3, [2, 0, 0])):
            self.fit(first, count)
            self.car(odometer=30_000_000, trip=16_094, left=200, miles=1)
            self.assertEqual(wheels, [int(shown) for shown in self.shown_by_wheels()])

    def test_a_change_rolls_and_then_stands_still(self):
        self.fit(RANGE, 3)
        self.car(left=139)
        seen = []
        for _ in range(100):
            self.car(left=138, after=TICK)
            seen.append(self.shown_by_wheels()[-1])
        self.assertEqual(sorted(seen, reverse=True), seen)
        self.assertGreater(len(set(seen)), 10)
        self.assertEqual([2, 2, 2], self.shown_by_wheels())
        self.assertEqual(1, len(set(seen[-10:])))

    def test_a_large_change_does_not_spin(self):
        """A reset trip, a charged battery."""
        self.fit(TRIP, 5)
        self.car(trip=80_000)
        self.car(trip=0, after=TICK)
        self.assertEqual([0, 0, 0, 0, 0], self.shown_by_wheels())

    def test_the_speed_rolls_and_keeps_its_zeros(self):
        self.fit(SPEED, 3)
        for speed, wheels in ((0, [0, 0, 0]), (5, [0, 0, 5]), (87, [0, 8, 7]), (130, [1, 3, 0])):
            self.settle(speed=speed)
            self.assertEqual(wheels, self.shown_by_wheels(), speed)

    def test_the_speed_is_right_again_within_half_a_second(self):
        self.fit(SPEED, 3)
        self.car(speed=99)
        seen = []
        for _ in range(25):
            self.car(speed=100, after=TICK)
            seen.append(self.shown_by_wheels()[-1])
        self.assertGreater(len(set(seen)), 5)
        self.assertEqual([1, 0, 0], [round(shown, 1) % 10 for shown in self.shown_by_wheels()])

    def test_the_battery_rolls(self):
        self.fit(BATTERY, 3)
        for battery, wheels in ((100, [1, 0, 0]), (99, [0, 9, 9]), (7, [0, 0, 7])):
            self.settle(battery=battery)
            self.assertEqual(wheels, self.shown_by_wheels())

    def test_a_minus_rolls_in_front_of_the_frost(self):
        self.fit(OUTSIDE, 3)
        for degrees, wheels in ((9, [0, 0, 9]), (0, [0, 0, 0]), (-1, [1, 0, 1]), (-12, [1, 1, 2]), (31, [0, 3, 1])):
            self.settle(temperature=degrees)
            self.assertEqual(wheels, self.shown_by_wheels(), degrees)

    def test_the_power_has_a_minus_while_charging(self):
        """In kilowatts, and no more than two digits."""
        self.fit(POWER, 3)
        for power, wheels in ((0, [0, 0, 0]), (24, [0, 4, 1]), (84, [0, 9, 9]), (-10, [1, 0, 7]), (-84, [1, 5, 9])):
            self.settle(power=power)
            self.assertEqual(wheels, self.shown_by_wheels(), power)

    def test_the_speed_limit_comes_and_goes_with_the_makers_sign(self):
        self.fit(LIMIT, 3, MAKERS_LIMIT_SIGN, LIMIT_WINDOW)
        self.car()
        self.assertFalse(self.visible[LIMIT_WINDOW])
        self.visible[MAKERS_LIMIT_SIGN] = True
        self.settle(limit=50)
        self.assertEqual((True, [0, 5, 0]), (self.visible[LIMIT_WINDOW], self.shown_by_wheels()))
        self.settle(limit=130)
        self.assertEqual([1, 3, 0], self.shown_by_wheels())

    def test_the_last_speed_limit_stands_until_the_sign_goes(self):
        """The interface hides it five seconds after the car has no limit any more."""
        self.fit(LIMIT, 3, MAKERS_LIMIT_SIGN, LIMIT_WINDOW)
        self.visible[MAKERS_LIMIT_SIGN] = True
        self.settle(limit=50)
        self.settle(limit=0)
        self.assertEqual((True, [0, 5, 0]), (self.visible[LIMIT_WINDOW], self.shown_by_wheels()))
        self.visible[MAKERS_LIMIT_SIGN] = False
        self.car(limit=0)
        self.assertFalse(self.visible[LIMIT_WINDOW])

    def test_a_red_lamp_inside_the_wheels_shines_when_driving_too_fast(self):
        lit = [LIT_SPEED + number for number in range(3)]
        self.places |= {wheel: Place(0, 0, 26, HEIGHT * 11) for wheel in lit}
        self.fit(SPEED, 3, *lit, LIT_SPEED_WINDOW, MAKERS_LIMIT_SIGN, LIMIT_WINDOW)
        self.visible[MAKERS_LIMIT_SIGN] = True
        self.settle(speed=100, limit=100)
        self.assertFalse(self.visible[LIT_SPEED_WINDOW])
        light = []
        for speed in [*range(101, 113)] + [112] * 40:
            self.car(speed=speed, limit=100, after=TICK)
            light.append(self.alpha[LIT_SPEED] if self.visible[LIT_SPEED_WINDOW] else 0)
            if light[-1]:
                self.assertEqual(self.shown_by_wheels(), [round(-self.places[wheel].top / HEIGHT, 2) for wheel in lit], "both turn together")
        self.assertEqual((0, 255, sorted(light)), (light[0], light[-1], light))
        self.assertGreater(len(set(light)), 10, "the lamp lights up softly")
        self.settle(speed=90, limit=100)
        self.assertFalse(self.visible[LIT_SPEED_WINDOW])

    def test_the_clock_turns_slowly_enough_to_be_seen(self):
        self.fit(CLOCK, 4, TIME)
        self.clock("17:42")
        self.clock("17:43", after=TICK)
        while self.shown_by_wheels()[-1] == 2:
            self.car(after=TICK)
        seen = []
        while self.shown_by_wheels()[-1] < 2.9:
            self.car(after=TICK)
            seen.append(self.shown_by_wheels()[-1])
        self.assertGreater(len(seen) * TICK, 1)
        self.settle()
        self.assertEqual([1, 7, 4, 3], self.shown_by_wheels())

    def clock(self, text, after=1):
        self.written = MakerString(text.encode(), len(text))
        self.car(after=after)

    def test_the_clock_shows_what_the_interface_writes(self):
        self.fit(CLOCK, 4, TIME)
        self.clock("17:42")
        self.assertEqual([1, 7, 4, 2], self.shown_by_wheels())

    def test_the_clock_rolls_into_the_next_hour(self):
        self.fit(CLOCK, 4, TIME)
        self.clock("19:59")
        self.clock("20:00")
        halfway = self.shown_by_wheels()
        for shown, first, last in zip(halfway, (1, 9, 5, 9), (2, 10, 6, 10)):
            self.assertTrue(first < shown < last, halfway)
        self.settle()
        self.assertEqual([2, 0, 0, 0], self.shown_by_wheels())

    def test_the_clock_jumps_at_midnight(self):
        """The wheel for the hours would have to pass 4 to 9."""
        self.fit(CLOCK, 4, TIME)
        self.clock("23:59")
        self.clock("00:00")
        self.assertEqual([0, 0, 0, 0], self.shown_by_wheels())

    def test_a_clock_without_a_time_is_left_alone(self):
        self.fit(CLOCK, 4, TIME)
        self.clock("")
        self.assertEqual([0, 0, 0, 0], self.shown_by_wheels())

    def test_a_wheel_moves_only_when_it_shows_something_new(self):
        self.fit(ODOMETER, 7)
        self.car(odometer=41_362_200)
        self.moves = 0
        self.settle(odometer=41_362_200)
        self.assertEqual(0, self.moves)

    def test_part_of_a_counter_is_not_enough(self):
        self.places[RANGE] = Place(0, 0, 26, HEIGHT * 11)
        self.assertFalse(self.open(RANGE))


class Flaps(test_extras.Helper, unittest.TestCase):
    """After every number come the pictures of it falling to the next one."""
    built = LIBRARY
    PICTURES = 5
    SPEED_WINDOW = 110115

    def fit(self):
        self.places[self.SPEED_WINDOW] = Place(0, 0, 78, HEIGHT)
        self.wheels = [SPEED + number for number in range(3)]
        for wheel in self.wheels:
            self.places[wheel] = Place(0, 0, 26, HEIGHT * 11 * self.PICTURES)
        self.open(*self.wheels, self.SPEED_WINDOW)

    def cards(self):
        return [divmod(-self.places[wheel].top // HEIGHT, self.PICTURES) for wheel in self.wheels]

    def test_a_number_stands_still_once_it_is_reached(self):
        self.fit()
        for speed in (87, 88, 99, 100, 9, 0):
            for _ in range(200):
                self.car(speed=speed, after=TICK)
            self.assertEqual([(int(digit), 0) for digit in f"{speed:03}"], self.cards())

    def test_a_flap_stands_only_where_there_is_a_picture_of_it(self):
        self.fit()
        self.car(speed=87)
        seen = set()
        for _ in range(100):
            self.car(speed=88, after=TICK)
            for wheel in self.wheels:
                self.assertEqual(0, self.places[wheel].top % HEIGHT)
            seen.add(self.cards()[2])
        self.assertEqual({(7, 0), (7, 1), (7, 2), (7, 3), (7, 4), (8, 0)}, seen | {(7, 0)})


    def falling(self, speed, seconds):
        """Every card of the last wheel that shows, tick by tick."""
        shown = []
        for _ in range(round(seconds / TICK)):
            self.car(speed=speed, after=TICK)
            shown.append(self.cards()[2])
        return shown

    def test_a_card_falls_at_an_even_pace_and_then_rests(self):
        self.fit()
        self.car(speed=87)
        shown = self.falling(88, 1)
        ticks = [shown.count((7, picture)) for picture in range(1, self.PICTURES)]
        self.assertLessEqual(max(ticks) - min(ticks), 1, ticks)
        self.assertEqual({(8, 0)}, set(shown[len(shown) // 2:]))

    def test_a_card_never_turns_back_or_hurries_when_the_number_runs_away(self):
        self.fit()
        self.car(speed=20)
        shown = [card for step in range(20) for card in self.falling(20 + 3 * step, .1)]
        changes = [(old, new) for old, new in zip(shown, shown[1:]) if old != new]
        self.assertLess(len(changes), (2 / .18 + 1) * (self.PICTURES + 1))
        self.assertTrue(all(new[1] in (old[1] + 1, 0) or old[1] == 0 for old, new in changes), changes)


    def test_the_cards_of_the_speed_and_the_power_fall_faster_than_the_others(self):
        """They change so often that slow cards would never rest."""
        ticks = {}
        for name, first, window in (("speed", SPEED, self.SPEED_WINDOW), ("power", POWER, 110119), ("battery", BATTERY, 110116)):
            self.places[window] = Place(0, 0, 78, HEIGHT)
            strips = [first + number for number in range(3)]
            for strip in strips:
                self.places[strip] = Place(0, 0, 26, HEIGHT * CELLS.get(strip, 11) * self.PICTURES)
            self.open(*strips, window)
            self.car(**{name: 41})
            tops = []
            for _ in range(60):
                self.car(**{name: 42}, after=TICK)
                tops.append(self.places[strips[-1]].top)
            ticks[name] = tops.index(tops[-1])
        self.assertLess(ticks["speed"], ticks["battery"] / 1.8, ticks)
        self.assertEqual(ticks["speed"], ticks["power"], ticks)


class FlapsBothWays(Flaps):
    """The second strip holds each number falling to the one below it, so that a card falls when a number goes down too."""

    def fit(self):
        self.places[self.SPEED_WINDOW] = Place(0, 0, 78, HEIGHT)
        self.wheels = [SPEED + number for number in range(3)]
        for wheel in self.wheels:
            for strip in (wheel, wheel + FADING):
                self.places[strip] = Place(0, 0, 26, HEIGHT * 11 * self.PICTURES)
        self.open(*self.wheels, *(wheel + FADING for wheel in self.wheels), self.SPEED_WINDOW)

    def cards(self):
        self.assertTrue(all(self.visible[wheel] != self.visible[wheel + FADING] for wheel in self.wheels))
        strips = [wheel + FADING if self.visible[wheel + FADING] else wheel for wheel in self.wheels]
        return [divmod(-self.places[strip].top // HEIGHT, self.PICTURES) for strip in strips]

    def test_a_card_falls_too_when_the_number_goes_down(self):
        self.fit()
        for before, after, wheel in ((88, 87, 2), (100, 99, 0), (100, 99, 1), (100, 99, 2)):
            for _ in range(60):
                self.car(speed=before, after=TICK)
            shown = []
            for _ in range(60):
                self.car(speed=after, after=TICK)
                shown.append(self.cards()[wheel])
            start = int(f"{before:03}"[wheel]) or (10 if wheel else 0)
            fallen = list(dict.fromkeys(card for card in shown if card[1]))
            self.assertEqual([(start, picture) for picture in range(1, self.PICTURES)], fallen, (before, after, wheel))
            self.assertEqual((int(f"{after:03}"[wheel]), 0), shown[-1])


class Fading(test_extras.Helper, unittest.TestCase):
    """Two strips for each number: one goes while the other comes."""
    built = LIBRARY

    def fit(self, first, count, *others):
        self.pairs = [(first + number, first + number + FADING) for number in range(count)]
        for pair in self.pairs:
            for strip in pair:
                self.places[strip] = Place(0, 0, 26, HEIGHT * CELLS.get(pair[0], 11))
        self.open(*(strip for pair in self.pairs for strip in pair), *others)

    def light(self, strip):
        return self.alpha.get(strip, 255) if self.visible[strip] else 0

    def seen(self):
        """Every number that is lit, with how strongly."""
        return [{-self.places[strip].top // HEIGHT: self.light(strip) for strip in pair if self.light(strip)} for pair in self.pairs]

    def test_the_number_stands_there_at_once(self):
        self.fit(SPEED, 3)
        self.car(speed=87)
        self.assertEqual([{0: 255}, {8: 255}, {7: 255}], self.seen())

    def test_one_number_goes_while_the_next_comes(self):
        self.fit(SPEED, 3)
        self.car(speed=87)
        lights = []
        for _ in range(12):
            self.car(speed=88, after=TICK)
            self.assertEqual([{0: 255}, {8: 255}], self.seen()[:2])
            lights.append((self.seen()[2].get(7, 0), self.seen()[2].get(8, 0)))
        self.assertTrue(all(abs(old + new - 255) <= 1 for old, new in lights), lights)
        self.assertEqual(sorted(new for _, new in lights), [new for _, new in lights])
        self.assertGreater(len(set(lights)), 4)
        self.assertEqual((0, 255), lights[-1])

    def test_a_number_that_changes_again_does_not_flash(self):
        self.fit(SPEED, 3)
        self.car(speed=81)
        before = 255
        for speed in (82, 82, 83, 83, 84):
            self.car(speed=speed, after=TICK)
            brightest = max(self.seen()[2].values())
            self.assertLess(before - brightest, 90, self.seen())
            before = brightest
        for _ in range(12):
            self.car(speed=84, after=TICK)
        self.assertEqual({4: 255}, self.seen()[2])

    def test_the_odometer_shows_whole_numbers_only(self):
        self.fit(ODOMETER, 7)
        self.car(odometer=41_362_890)
        self.assertEqual([0, 4, 1, 3, 6, 2, 8], [next(iter(number)) for number in self.seen()])

    def test_a_red_number_takes_the_place_of_the_other_when_driving_too_fast(self):
        """Both fade through the same numbers. Together they are never brighter than one, so no other colour shines through."""
        self.fit(LIT_SPEED, 3, LIT_SPEED_WINDOW, MAKERS_LIMIT_SIGN, LIMIT_WINDOW)
        red = self.pairs
        self.fit(SPEED, 3, *(strip for pair in red for strip in pair), LIT_SPEED_WINDOW, MAKERS_LIMIT_SIGN, LIMIT_WINDOW)
        usual = self.pairs
        self.visible[MAKERS_LIMIT_SIGN] = True
        seen = lambda pairs: [{-self.places[strip].top // HEIGHT: self.light(strip) for strip in pair if self.light(strip)} for pair in pairs]
        self.car(speed=100, limit=100)
        self.assertEqual(([{1: 255}, {0: 255}, {0: 255}], [{}, {}, {}], False), (seen(usual), seen(red), self.visible[LIT_SPEED_WINDOW]))
        light = []
        for speed in [*range(101, 113)] + [112] * 40:
            self.car(speed=speed, limit=100, after=TICK)
            light.append(self.light(red[0][0]) + self.light(red[0][1]))
            together = [sum(shown.values()) for shown in map(lambda pair: {strip: self.light(strip) for strip in pair}, zip(*(sum(pairs, ()) for pairs in (usual, red))))]
            self.assertAlmostEqual(255, self.light(usual[0][0]) + self.light(usual[0][1]) + light[-1], delta=2)
            self.assertLessEqual(max(together), 257)
        self.assertEqual((sorted(light), 255), (light, light[-1]))
        self.assertGreater(len(set(light)), 10, "it lights up softly")
        self.assertEqual(([{}, {}, {}], [{1: 255}, {1: 255}, {2: 255}], True), (seen(usual), seen(red), self.visible[LIT_SPEED_WINDOW]))
        for _ in range(60):
            self.car(speed=90, limit=100, after=TICK)
        self.assertEqual(([{0: 255}, {9: 255}, {0: 255}], [{}, {}, {}], False), (seen(usual), seen(red), self.visible[LIT_SPEED_WINDOW]))

    def test_a_look_without_red_numbers_keeps_showing_the_speed(self):
        self.fit(SPEED, 3, MAKERS_LIMIT_SIGN, LIMIT_WINDOW)
        self.visible[MAKERS_LIMIT_SIGN] = True
        for _ in range(60):
            self.car(speed=112, limit=100, after=TICK)
        self.assertEqual([{1: 255}, {1: 255}, {2: 255}], self.seen())

    def test_nothing_is_drawn_again_while_the_value_stays(self):
        self.fit(SPEED, 3)
        for _ in range(20):
            self.car(speed=50, after=TICK)
        self.alpha.clear()
        self.moves = 0
        self.car(speed=50, after=TICK)
        self.assertEqual((0, {}), (self.moves, self.alpha))


if __name__ == "__main__":
    unittest.main()
