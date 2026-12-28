#include "wheels.h"
#include <string.h>

#define ROLL_SECONDS 0.3
static const double CLOSE = 0.005, LONGEST_ROLL = 100;
enum { DIGITS = 11, TENS_OF_HOURS = 4, TENS_OF_MINUTES = 7, NOTHING_AND_MINUS = 2 };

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

const struct counter ODOMETER = {50201, 7, turn_all, {DIGITS, DIGITS, DIGITS, DIGITS, DIGITS, DIGITS, DIGITS}, ROLL_SECONDS};
const struct counter TRIP_COUNTER = {50211, 5, turn_all, {DIGITS, DIGITS, DIGITS, DIGITS, DIGITS}, ROLL_SECONDS};
const struct counter RANGE_COUNTER = {50221, 3, turn_all, {DIGITS, DIGITS, DIGITS}, ROLL_SECONDS};
const struct counter CLOCK = {50231, 4, turn_the_clock, {TENS_OF_HOURS, DIGITS, TENS_OF_MINUTES, DIGITS}, .roll_seconds = 0.8};
const struct counter SPEED = {50241, 3, turn_all, {DIGITS, DIGITS, DIGITS}, .roll_seconds = 0.12};
const struct counter BATTERY = {50251, 3, turn_all, {DIGITS, DIGITS, DIGITS}, ROLL_SECONDS};
const struct counter OUTSIDE = {50261, 3, turn_with_a_sign, {NOTHING_AND_MINUS, DIGITS, DIGITS}, ROLL_SECONDS};
const struct counter POWER_COUNTER = {50281, 3, turn_with_a_sign, {NOTHING_AND_MINUS, DIGITS, DIGITS}, ROLL_SECONDS};
const struct counter SPEED_LIMIT = {50271, 3, turn_all, {DIGITS, DIGITS, DIGITS}, ROLL_SECONDS};

bool find_wheels(struct wheels *wheels, const struct counter *counter, const struct maker *maker, void *screen) {
    memset(wheels, 0, sizeof *wheels);
    for (int i = 0; i < counter->count; i++) {
        void *strip = wheels->strips[i] = maker->find_part(screen, counter->first_id + i);
        if (!strip) {
            wheels->strips[0] = NULL;
            return false;
        }
        wheels->places[i] = *maker->get_place(strip);
    }
    return true;
}

void roll(struct wheels *wheels, const struct counter *counter, const struct maker *maker, double value, double gap) {
    if (!wheels->strips[0]) return;
    double way = value > wheels->shown ? value - wheels->shown : wheels->shown - value;
    wheels->shown = wheels->running && way < LONGEST_ROLL ? nearer(wheels->shown, value, CLOSE, gap, counter->roll_seconds) : value;
    wheels->running = true;
    double turned[MOST_WHEELS];
    counter->turn(wheels->shown, counter->count, turned);
    for (int i = 0; i < counter->count; i++) {
        struct place *place = &wheels->places[i];
        int top = -(int)(turned[i] * place->height / counter->numbers_on[i] + 0.5);
        if (top == place->top) continue;
        place->top = top;
        maker->set_place(wheels->strips[i], place);
    }
}
