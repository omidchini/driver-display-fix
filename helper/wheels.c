#include "wheels.h"
#include <string.h>

#define ROLL_SECONDS 0.3
static const double CLOSE = 0.005, LONGEST_ROLL = 100, FADE_SECONDS = 0.16;
enum { SECOND_STRIPS = 100, UNKNOWN = -1 };
enum { DIGITS = 11, TENS_OF_HOURS = 4, TENS_OF_MINUTES = 7, PLUS_AND_MINUS = 2 };

double nearer(double shown, double target, double close, double gap, double seconds) {
    double next = shown + (target - shown) * gap / (seconds + gap);
    return target - next < close && next - target < close ? target : next;
}

/* The last wheel turns all the time. A full wheel takes the next one along. */
static void turn_all(double value, int count, double *wheels) {
    long whole = (long)value;
    double turned = value - (double)whole;
    for (int i = count - 1; i >= 0; i--, whole /= 10) {
        long digit = whole % 10;
        wheels[i] = (double)digit + turned;
        if (digit != 9) turned = 0;
    }
}

static void turn_the_clock(double minutes, int count, double *wheels) {
    long hours = (long)minutes / 60;
    turn_all(minutes - (double)hours * 60, count - 2, wheels + 2);
    double tens = wheels[2];
    turn_all((double)hours + (tens > 5 ? tens - 5 : 0), 2, wheels);
}

static void turn_with_a_sign(double value, int count, double *wheels) {
    double size = value < 0 ? -value : value;
    wheels[0] = value > 0 ? 0 : size < 1 ? size : 1;
    turn_all(size, count - 1, wheels + 1);
}

const struct counter ODOMETER = {50201, 7, 110111, turn_all, {DIGITS, DIGITS, DIGITS, DIGITS, DIGITS, DIGITS, DIGITS}, ROLL_SECONDS};
const struct counter TRIP_COUNTER = {50211, 5, 110112, turn_all, {DIGITS, DIGITS, DIGITS, DIGITS, DIGITS}, ROLL_SECONDS};
const struct counter RANGE_COUNTER = {50221, 3, 110113, turn_all, {DIGITS, DIGITS, DIGITS}, ROLL_SECONDS};
const struct counter CLOCK = {50231, 4, 110114, turn_the_clock, {TENS_OF_HOURS, DIGITS, TENS_OF_MINUTES, DIGITS}, .roll_seconds = 0.8};
const struct counter SPEED = {50241, 3, 110115, turn_all, {DIGITS, DIGITS, DIGITS}, .roll_seconds = 0.12};
const struct counter LIT_SPEED = {50601, 3, 110121, turn_all, {DIGITS, DIGITS, DIGITS}, .roll_seconds = 0.12};
const struct counter BATTERY = {50251, 3, 110116, turn_all, {DIGITS, DIGITS, DIGITS}, ROLL_SECONDS};
const struct counter OUTSIDE = {50261, 3, 110117, turn_with_a_sign, {PLUS_AND_MINUS, DIGITS, DIGITS}, ROLL_SECONDS};
const struct counter POWER_COUNTER = {50281, 3, 110119, turn_with_a_sign, {PLUS_AND_MINUS, DIGITS, DIGITS}, ROLL_SECONDS};
const struct counter DISTANCE_NUMBER = {50291, 1, 110120, turn_all, {DIGITS}, ROLL_SECONDS};
const struct counter SPEED_LIMIT = {50271, 3, 110118, turn_all, {DIGITS, DIGITS, DIGITS}, ROLL_SECONDS};

static bool find_strip(struct strip *strip, const struct maker *maker, void *screen, int id) {
    strip->part = maker->find_part(screen, id);
    if (strip->part) strip->place = *maker->get_place(strip->part);
    strip->light = UNKNOWN;
    return strip->part;
}

bool find_wheels(struct wheels *wheels, const struct counter *counter, const struct maker *maker, void *screen) {
    memset(wheels, 0, sizeof *wheels);
    wheels->strength = 1;
    bool pairs = true;
    for (int i = 0; i < counter->count; i++) {
        if (!find_strip(&wheels->strips[i], maker, screen, counter->first_id + i)) {
            wheels->strips[0].part = NULL;
            return false;
        }
        pairs &= find_strip(&wheels->second_strips[i], maker, screen, counter->first_id + i + SECOND_STRIPS);
    }
    wheels->fades = pairs;
    void *window = maker->find_part(screen, counter->window_id);
    int room = window ? maker->get_place(window)->height * counter->numbers_on[0] : 0;
    int pictures = room ? wheels->strips[0].place.height / room : 1;
    wheels->flaps = pictures > 1 ? pictures : 0;
    return true;
}

static void put(struct strip *strip, const struct maker *maker, int top) {
    if (top == strip->place.top) return;
    strip->place.top = top;
    maker->set_place(strip->part, &strip->place);
}

static void turn(struct strip *strip, const struct maker *maker, double number, int numbers) {
    put(strip, maker, -(int)(number * strip->place.height / numbers + 0.5));
}

static void flap(struct strip *strip, const struct maker *maker, double number, int numbers, int flaps) {
    static const double HARDLY_FALLEN = 0.001;
    put(strip, maker, -(int)(number * flaps + HARDLY_FALLEN) * (strip->place.height / (numbers * flaps)));
}

static void light(struct strip *strip, const struct maker *maker, int strength) {
    if (strength == strip->light) return;
    maker->set_alpha(strip->part, (uint8_t)strength);
    if (strip->light == UNKNOWN || !strength != !strip->light) maker->set_visible(strip->part, strength > 0);
    strip->light = strength;
}

static void swap(struct fading *fading) {
    struct strip *goes = fading->stays;
    fading->stays = fading->goes;
    fading->goes = goes;
    fading->share = 1 - fading->share;
}

/* Of the two numbers that are lit, the weaker one makes room for a new one, so that nothing flashes. */
static void fade_to(struct fading *fading, const struct maker *maker, int number, int numbers, double step, double strongest) {
    if (number != fading->number) {
        if (fading->share >= 0.5) swap(fading);
        fading->number = number;
        turn(fading->stays, maker, number, numbers);
    }
    fading->share = fading->share + step > 1 ? 1 : fading->share + step;
    int most = (int)(strongest * 255 + 0.5), strength = (int)(fading->share * most + 0.5);
    light(fading->goes, maker, most - strength);
    light(fading->stays, maker, strength);
}

static void fade_wheels(struct wheels *wheels, const struct counter *counter, const struct maker *maker, double value, double gap) {
    double numbers[MOST_WHEELS];
    counter->turn((double)(long)value, counter->count, numbers);
    for (int i = 0; i < counter->count; i++) {
        struct fading *fading = &wheels->fading[i];
        if (!wheels->running) *fading = (struct fading){&wheels->strips[i], &wheels->second_strips[i], UNKNOWN, 0};
        fade_to(fading, maker, (int)numbers[i], counter->numbers_on[i], wheels->running ? gap / FADE_SECONDS : 1, wheels->strength);
    }
    wheels->running = true;
}

void turn_alike(struct wheels *wheels, const struct counter *counter, const struct maker *maker, const struct wheels *others) {
    double turned[MOST_WHEELS];
    counter->turn(others->shown, counter->count, turned);
    for (int i = 0; i < counter->count; i++) {
        if (wheels->flaps) flap(&wheels->strips[i], maker, turned[i], counter->numbers_on[i], wheels->flaps);
        else turn(&wheels->strips[i], maker, turned[i], counter->numbers_on[i]);
    }
}

void roll(struct wheels *wheels, const struct counter *counter, const struct maker *maker, double value, double gap) {
    if (!wheels->strips[0].part) return;
    if (wheels->fades) {
        fade_wheels(wheels, counter, maker, value, gap);
        return;
    }
    if (wheels->flaps) value = (double)(long)value;
    double way = value > wheels->shown ? value - wheels->shown : wheels->shown - value;
    wheels->shown = wheels->running && way < LONGEST_ROLL ? nearer(wheels->shown, value, CLOSE, gap, counter->roll_seconds) : value;
    wheels->running = true;
    turn_alike(wheels, counter, maker, wheels);
}
