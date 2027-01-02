#include "extras.h"
#include "power.h"
#include <ctype.h>
#include <stdio.h>
#include <string.h>

enum { DISTANCE_OVER_THE_SPEED = 50100, TRIP, TIME, TEMPERATURE, POWER, CHARGING, ROAD, HORIZON, DOORS_STAY = 50109, DOOR_CAR, BRAKE_LIGHT, SECOND_COLOUR, DISTANCE_ONLY_WHILE_SET = 50115, SECOND_BRAKE_LIGHT, THIRD_BRAKE_LIGHT, TOO_FAST_SIGN, READY = 50120, BATTERY_LOW = 50134, FROST, MUCH_POWER, DISTANCE = 50147, DOORS_OVER_THE_SPEED, NEUTRAL_SIGN, STANDING_IN_NEUTRAL, FIRST_DISTANCE_MARK = 50151, RUNNING = 50158, REVERSING, FLAT_TIRE, FLAT_TIRE_LAMP, LIMIT_TO_THE_SPEED, LOW_TIRE, TAKE_A_BREAK, POWER_FLAG, POWER_RAIL, LIMIT_TO_THE_END, TIRE_COLUMN, LOW_BATTERY_COLUMN, FROST_COLUMN, LOW_TIRE_LAMP, FIRST_DISTANCE_ECHO = 50191, SPEED_WINDOW = 110115, LIMIT_WINDOW = 110118, POWER_WINDOW, NUMBER_WINDOW };
enum { DIALS = 50121, HORIZON_BALL, USING_COLUMN, CHARGING_COLUMN, BATTERY_COLUMN, DISTANCE_TAPE, DISTANCE_PULSE, PHOSPHOR, BATTERY_PICTURES, POWER_BALL, RISING_CHARGE, POWER_TAPE, SPEED_TAPE, BATTERY_TAPE = 50137, TEMPERATURE_COLUMN, RANGE_COLUMN, SPEED_COLUMN, SLIDER_WINDOW_OF_ITS_PART = 110131 - HORIZON_BALL };

enum {
    CAR_HOLDS_VALUES = 0,
    CAR_SPEED = 0x08,
    CAR_POWER = 0x14,
    CAR_LAMPS = 0x18,
    CAR_GEAR = 0x1C,
    CAR_RANGE_IN_MILES = 0x24,
    CAR_TRIP = 0x28,
    CAR_ODOMETER = 0x2C,
    CAR_DOORS = 0x30,
    CAR_LIGHT = 0x31,
    CAR_SPEED_LIMIT = 0x34,
    CAR_UNIT = 0x3C,
    CAR_BATTERY = 0x41,
    CAR_DISTANCE = 0x48,
    CAR_TEMPERATURE = 0x5C,
    CAR_TIRES = 0x6C
};
enum { VALUES_TEMPERATURE = 0x28, VALUES_TRIP = 0x34, VALUES_UNIT = 0x54 };
enum { BRAKING = 0x04 };
enum { REVERSE = 2, NEUTRAL, DRIVE };
enum { MILES = 1 };

enum { MAKERS_LIMIT_SIGN = 50038 };
static const struct {
    int id, id_of_ours;
    uint8_t open;
} DOORS[] = {{50035, 50141, 0x80}, {50036, 50142, 0x20}, {50037, 50143, 0x40}, {50039, 50144, 0x10}, {50040, 50145, 0x08}, {50041, 50146, 0x04}};
enum { DOOR_COUNT = sizeof DOORS / sizeof *DOORS };
static const char TRIP_NAME[] = "\xE5\x8D\x95\xE7\xA8\x8B";
static const double POWER_LIMIT = 84, CHARGING_LIMIT = 84, HIGHEST_POWER_NUMBER = 80;
enum { HIGHEST_IN_TWO_DIGITS = 99 };
/* The controller answers the brightness around the car in steps from 11 to 200. */
static const double DARKEST = 11, BRIGHTEST = 200;
static const double FULL_ROUND = 360;
static const double METRES_IN_A_MILE = 1609.344;
static const double FADE_SECONDS = 0.6, SECONDS_BETWEEN_TEXTS = 1;
/* An open door over the speed takes turns with it, and one in a place of its own blinks. */
static const double SECONDS_FOR_DOOR_AND_SPEED = 2, TURN_SECONDS = 0.25, SECONDS_FOR_A_BLINK = 1;
static const double SECONDS_UNTIL_A_BREAK = 2 * 60 * 60, SECONDS_OF_REST = 15 * 60;
static const double SECONDS_FOR_A_DISTANCE_STEP = 0.12, SECONDS_AFTER_SETTING_THE_DISTANCE = 4;
static const double SECONDS_FOR_A_ROUND = 3, SECONDS_FOR_A_TRACE = 1.8, FAINTEST_ECHO = 0.55;
static const double SECONDS_FOR_ALL_COLOURS = 24;
/* A real wheel turns so fast that its spokes would seem to stand still or go back. */
static const double SPEED_FOR_A_ROUND_IN_A_SECOND = 100;
/* The neon covers much of the screen, so it changes only now and then. */
static const int STEPS_TO_A_COLOUR = 16;
/* The display shows about 1 km/h more than the car. Once lit, the warning stays a little longer, so that it does not flicker. */
static const int TOO_FAST_FROM = 5, TOO_FAST_UNTIL = 4;
static const int HIGHEST_LOW_BATTERY = 15, WARMEST_FROST = 3;
/* In kilopascals. Once lit, the sign stays a little longer, so that it does not flicker. */
enum { TIRES = 4 };
static const int TIRE_LOW_BELOW = 290, TIRE_LOW_UNTIL = 295, TIRE_FLAT_BELOW = 235, TIRE_FLAT_UNTIL = 240, TIRE_TOO_FULL_ABOVE = 374, TIRE_TOO_FULL_UNTIL = 370;
static const double KILOPASCALS_IN_A_BAR = 100;
/* In kilowatts. Once lit, the lamp stays a little longer, so that it does not flicker. */
static const double MUCH_POWER_FROM = 70, MUCH_POWER_UNTIL = 65;
/* No road has a higher one. For a road without a limit the car has a value above this. */
static const int HIGHEST_LIMIT = 150;
static const double GLIDE_SECONDS = 0.15, GLIDE_SECONDS_FOR_A_LIMIT = 0.35, CLOSE_IN_DEGREES = 0.1, CLOSE_IN_POINTS = 0.5;
static const struct dial SPEED_DIAL = {0, 0, 240, 0, 240}, POWER_DIAL = {-84, 0, 84, -70, 170}, BATTERY_DIAL = {0, 0, 100, 0, -110},
                         TEMPERATURE_DIAL = {-20, -20, 40, 0, -110}, DISTANCE_DIAL = {1, 1, 7, 0, 240}, RANGE_DIAL = {0, 0, 500, 0, 240}, LIGHT_DIAL = {0, 0, 100, 0, 240}, TIRE_DIAL = {2, 2, 4, 0, 240};

/* A row of bars that shine one after another. Bars below zero shine for negative values, beginning in the middle, and may stand for another step. */
static const struct row {
    int first_id, count, below_zero;
    double step, step_below;
} SPEED_BARS = {50501, 48, 0, 5, 0}, POWER_BARS = {50561, 16, 8, 10.5, 10.5}, BATTERY_BARS = {50581, 15, 0, 100 / 15.0, 0}, SPEED_LINES = {50621, 49, 0, 5, 0}, LIMIT_LINES = {50801, 31, 0, 5, 0}, POWER_LINES = {50861, 33, 16, 5, 5},
  TEMPERATURE_BARS = {50841, 16, 8, 5, 5}, POWER_STEPS = {50901, 48, 16, 84 / 32.0, 84 / 16.0}, LOW_BATTERY_BARS = {50951, 3, 0, 100 / 15.0, 0}, FROST_BARS = {50961, 16, 8, 5, 5}, TIRE_BARS = {50981, 10, 0, 10, 0};

size_t extras_size(void) { return sizeof(struct extras); }

void as_the_car_writes(const char *written, char *text, size_t size) {
    size_t length = 0;
    for (char before = 0; *written && length + 1 < size; before = *written++) {
        if (isdigit((unsigned char)before) && isalpha((unsigned char)*written)) {
            text[length++] = ' ';
            if (length + 1 == size) break;
        }
        text[length++] = (char)tolower((unsigned char)*written);
    }
    text[length] = 0;
}

static int read_int(const uint8_t *from) {
    int value;
    memcpy(&value, from, sizeof value);
    return value;
}

/* The controller counts in steps of the maker's dial. */
static double kilowatts(const uint8_t *car) {
    int steps = read_int(car + CAR_POWER);
    return steps * (steps < 0 ? KW_PER_REGEN_DIAL_STEP : KW_PER_DIAL_STEP);
}

/* Most of a drive needs little power, so a scale from 0 to 80 has 10 kilowatts at 20, 20 at 40, and 40 at 60. */
static double on_power_scale(double power) {
    static const struct {
        double kilowatts, at;
    } MARKS[] = {{0, 0}, {10, 20}, {20, 40}, {40, 60}, {80, 80}, {160, 100}};
    if (power < 0) return -on_power_scale(-power);
    size_t next = 1;
    while (next + 1 < sizeof MARKS / sizeof *MARKS && power > MARKS[next].kilowatts) next++;
    return MARKS[next].at - (MARKS[next].at - MARKS[next - 1].at) * (MARKS[next].kilowatts - power) / (MARKS[next].kilowatts - MARKS[next - 1].kilowatts);
}

static int power_in_digits(double power) { return power > HIGHEST_IN_TWO_DIGITS ? HIGHEST_IN_TWO_DIGITS : (int)(power + (power < 0 ? -0.5 : 0.5)); }

bool holds_values(const uint8_t *car) { return car[CAR_HOLDS_VALUES]; }

bool in_gear(const uint8_t *car) {
    int gear = read_int(car + CAR_GEAR);
    return gear >= REVERSE && gear <= DRIVE;
}

/* A look writes its own dials into a hidden part, each as a name, the lowest and the highest value and the degrees between them. */
static void read_dials(struct extras *extras, const struct maker *maker, const void *part) {
    const struct {
        const char *name;
        struct dial *dial;
    } dials[] = {{"speed", &extras->speed_needle.dial}, {"power", &extras->power_needle.dial},
                 {"battery", &extras->battery_needle.dial}, {"temperature", &extras->temperature_needle.dial}, {"distance", &extras->distance_needle.dial}, {"range", &extras->range_needle.dial}, {"light", &extras->light_needle.dial}, {"tire", &extras->tire_needle.dial},
                 {"powerwheel1", &extras->power_wheels[0].dial}, {"powerwheel2", &extras->power_wheels[1].dial},
                 {"speedwheel1", &extras->speed_wheels[0].dial}, {"speedwheel2", &extras->speed_wheels[1].dial},
                 {"distancewheel1", &extras->distance_wheels[0].dial}, {"distancewheel2", &extras->distance_wheels[1].dial}, {"distancewheel3", &extras->distance_wheels[2].dial}};
    const struct maker_string *written = part ? maker->get_text(part) : NULL;
    const char *text = written && written->text ? written->text : "";
    char name[16];
    double lowest, highest, degrees;
    for (int length; sscanf(text, "%15s %lf %lf %lf%n", name, &lowest, &highest, &degrees, &length) == 4; text += length)
        for (size_t i = 0; highest > lowest && i < sizeof dials / sizeof *dials; i++)
            if (!strcmp(name, dials[i].name)) *dials[i].dial = (struct dial){lowest, lowest, highest, 0, degrees};
}

static bool find_slider(struct slider *slider, const struct maker *maker, void *screen, int id) {
    void *part = maker->find_part(screen, id), *window = maker->find_part(screen, id + SLIDER_WINDOW_OF_ITS_PART);
    if (!part || !window) return false;
    const struct place *room = maker->get_place(window);
    *slider = (struct slider){.part = part, .window = window, .place = *maker->get_place(part)};
    slider->sideways = slider->place.width > room->width;
    slider->hidden = slider->sideways ? slider->place.width - room->width : slider->place.height - room->height;
    return true;
}

static bool find_bars(struct bars *bars, const struct row *row, const struct maker *maker, void *screen) {
    bool any = false;
    for (int i = 0; i < row->count; i++) {
        void *part = bars->marks[i].part = maker->find_part(screen, row->first_id + i);
        if (part) bars->places[i] = *maker->get_place(part);
        any |= part != NULL;
    }
    return any;
}

static bool find_lit_numbers(struct lit_numbers *lit, const struct counter *counter, const struct maker *maker, void *screen) {
    lit->window = maker->find_part(screen, counter->window_id);
    return find_wheels(&lit->wheels, counter, maker, screen);
}

bool find_extras(struct extras *extras, const struct maker *maker, void *screen) {
    memset(extras, 0, sizeof *extras);
    const struct {
        void **part;
        int id;
    } wanted[] = {{&extras->trip, TRIP}, {&extras->time, TIME}, {&extras->temperature, TEMPERATURE}, {&extras->power, POWER},
                  {&extras->charging, CHARGING}, {&extras->road, ROAD}, {&extras->horizon, HORIZON},
                  {&extras->door_car, DOOR_CAR}, {&extras->brake_lights[0], BRAKE_LIGHT}, {&extras->brake_lights[1], SECOND_BRAKE_LIGHT}, {&extras->brake_lights[2], THIRD_BRAKE_LIGHT}, {&extras->distance, DISTANCE}, {&extras->radar_beam, RADAR_BEAM}, {&extras->too_fast_sign, TOO_FAST_SIGN},
                  {&extras->speed_needle.part, SPEED_NEEDLE}, {&extras->power_needle.part, POWER_NEEDLE},
                  {&extras->battery_needle.part, BATTERY_NEEDLE}, {&extras->temperature_needle.part, TEMPERATURE_NEEDLE},
                  {&extras->hour_hand.part, HOUR_HAND}, {&extras->minute_hand.part, MINUTE_HAND},
                  {&extras->limit_stop.part, LIMIT_STOP}, {&extras->lit_stop.part, LIT_STOP},
                  {&extras->distance_needle.part, DISTANCE_NEEDLE}, {&extras->range_needle.part, RANGE_NEEDLE}, {&extras->light_needle.part, LIGHT_NEEDLE}, {&extras->rolling_wheel.part, ROLLING_WHEEL}, {&extras->tire_needle.part, TIRE_NEEDLE},
                  {&extras->low_tire, LOW_TIRE}, {&extras->low_tire_lamp, LOW_TIRE_LAMP}, {&extras->flat_tire, FLAT_TIRE}, {&extras->flat_tire_lamp, FLAT_TIRE_LAMP}, {&extras->take_a_break, TAKE_A_BREAK}, {&extras->power_flag, POWER_FLAG},
                  {&extras->ready, READY}, {&extras->battery_low, BATTERY_LOW}, {&extras->frost, FROST}, {&extras->much_power, MUCH_POWER}, {&extras->neutral_sign, NEUTRAL_SIGN}, {&extras->running_sign, RUNNING}, {&extras->reverse_sign, REVERSING}, {&extras->standing_in_neutral, STANDING_IN_NEUTRAL},
                  {&extras->power_wheels[0].part, FIRST_POWER_WHEEL}, {&extras->power_wheels[1].part, FIRST_POWER_WHEEL + 1},
                  {&extras->speed_wheels[0].part, FIRST_SPEED_WHEEL}, {&extras->speed_wheels[1].part, FIRST_SPEED_WHEEL + 1},
                  {&extras->neon[0].part, SECOND_COLOUR}, {&extras->neon[1].part, SECOND_COLOUR + 1}};
    bool any = false;
    for (size_t i = 0; i < sizeof wanted / sizeof *wanted; i++)
        any |= (*wanted[i].part = maker->find_part(screen, wanted[i].id)) != NULL;
    for (int i = 0; i < DISTANCE_WHEELS; i++) any |= (extras->distance_wheels[i].part = maker->find_part(screen, FIRST_DISTANCE_WHEEL + i)) != NULL;
    any |= find_wheels(&extras->odometer, &ODOMETER, maker, screen);
    any |= find_wheels(&extras->trip_counter, &TRIP_COUNTER, maker, screen);
    any |= find_wheels(&extras->range_counter, &RANGE_COUNTER, maker, screen);
    any |= find_wheels(&extras->clock, &CLOCK, maker, screen);
    any |= find_wheels(&extras->speed, &SPEED, maker, screen);
    any |= find_lit_numbers(&extras->lit_speed, &LIT_SPEED, maker, screen);
    any |= find_lit_numbers(&extras->lit_battery, &LIT_BATTERY, maker, screen);
    any |= find_lit_numbers(&extras->lit_outside, &LIT_OUTSIDE, maker, screen);
    any |= find_lit_numbers(&extras->lit_power, &LIT_POWER, maker, screen);
    any |= find_wheels(&extras->battery, &BATTERY, maker, screen);
    any |= find_wheels(&extras->outside, &OUTSIDE, maker, screen);
    any |= find_wheels(&extras->power_counter, &POWER_COUNTER, maker, screen);
    any |= find_wheels(&extras->light_counter, &LIGHT_COUNTER, maker, screen);
    any |= find_wheels(&extras->tire_counter, &TIRE_COUNTER, maker, screen);
    any |= find_wheels(&extras->speed_limit, &SPEED_LIMIT, maker, screen);
    any |= find_wheels(&extras->distance_number, &DISTANCE_NUMBER, maker, screen);
    any |= find_slider(&extras->horizon_ball, maker, screen, HORIZON_BALL);
    any |= find_slider(&extras->using_column, maker, screen, USING_COLUMN);
    any |= find_slider(&extras->charging_column, maker, screen, CHARGING_COLUMN);
    any |= find_slider(&extras->battery_column, maker, screen, BATTERY_COLUMN);
    any |= find_slider(&extras->distance_tape, maker, screen, DISTANCE_TAPE);
    any |= find_slider(&extras->distance_pulse, maker, screen, DISTANCE_PULSE);
    any |= find_slider(&extras->phosphor, maker, screen, PHOSPHOR);
    any |= find_slider(&extras->battery_pictures, maker, screen, BATTERY_PICTURES);
    any |= find_slider(&extras->power_ball, maker, screen, POWER_BALL);
    any |= find_slider(&extras->rising_charge, maker, screen, RISING_CHARGE);
    any |= find_slider(&extras->power_tape, maker, screen, POWER_TAPE);
    any |= find_slider(&extras->speed_tape, maker, screen, SPEED_TAPE);
    any |= find_slider(&extras->battery_tape, maker, screen, BATTERY_TAPE);
    any |= find_slider(&extras->temperature_column, maker, screen, TEMPERATURE_COLUMN);
    any |= find_slider(&extras->range_column, maker, screen, RANGE_COLUMN);
    any |= find_slider(&extras->speed_column, maker, screen, SPEED_COLUMN);
    any |= find_slider(&extras->tire_column, maker, screen, TIRE_COLUMN);
    any |= find_slider(&extras->low_battery_column, maker, screen, LOW_BATTERY_COLUMN);
    any |= find_slider(&extras->frost_column, maker, screen, FROST_COLUMN);
    any |= find_bars(&extras->speed_bars, &SPEED_BARS, maker, screen);
    any |= find_bars(&extras->power_bars, &POWER_BARS, maker, screen);
    any |= find_bars(&extras->battery_bars, &BATTERY_BARS, maker, screen);
    any |= find_bars(&extras->speed_lines, &SPEED_LINES, maker, screen);
    any |= find_bars(&extras->limit_lines, &LIMIT_LINES, maker, screen);
    any |= find_bars(&extras->power_lines, &POWER_LINES, maker, screen);
    any |= find_bars(&extras->temperature_bars, &TEMPERATURE_BARS, maker, screen);
    any |= find_bars(&extras->power_steps, &POWER_STEPS, maker, screen);
    any |= find_bars(&extras->low_battery_bars, &LOW_BATTERY_BARS, maker, screen);
    any |= find_bars(&extras->frost_bars, &FROST_BARS, maker, screen);
    any |= find_bars(&extras->tire_bars, &TIRE_BARS, maker, screen);
    for (int i = 0; i < MOST_DISTANCE_STEPS; i++) {
        any |= (extras->distance_marks[i].part = maker->find_part(screen, FIRST_DISTANCE_MARK + i)) != NULL;
        any |= (extras->distance_echoes[i].part = maker->find_part(screen, FIRST_DISTANCE_ECHO + i)) != NULL;
    }
    if (!any) return false;
    extras->speed_needle.dial = SPEED_DIAL;
    extras->power_needle.dial = POWER_DIAL;
    extras->battery_needle.dial = BATTERY_DIAL;
    extras->temperature_needle.dial = TEMPERATURE_DIAL;
    extras->distance_needle.dial = DISTANCE_DIAL;
    extras->range_needle.dial = RANGE_DIAL;
    extras->light_needle.dial = LIGHT_DIAL;
    extras->tire_needle.dial = TIRE_DIAL;
    for (int i = 0; i < TURNING_WHEELS; i++) {
        extras->power_wheels[i].dial = POWER_DIAL;
        extras->speed_wheels[i].dial = SPEED_DIAL;
    }
    for (int i = 0; i < DISTANCE_WHEELS; i++) extras->distance_wheels[i].dial = DISTANCE_DIAL;
    read_dials(extras, maker, maker->find_part(screen, DIALS));
    extras->limit_stop.dial = extras->lit_stop.dial = extras->speed_needle.dial;
    extras->makers_limit_sign = maker->find_part(screen, MAKERS_LIMIT_SIGN);
    extras->speed_window = maker->find_part(screen, SPEED_WINDOW);
    extras->limit_window = maker->find_part(screen, LIMIT_WINDOW);
    extras->number_window = maker->find_part(screen, NUMBER_WINDOW);
    extras->limit_to_the_end = maker->find_part(screen, LIMIT_TO_THE_END) != NULL;
    extras->limit_to_the_speed = maker->find_part(screen, LIMIT_TO_THE_SPEED) != NULL;
    extras->power_window = maker->find_part(screen, POWER_WINDOW);
    void *rail = maker->find_part(screen, POWER_RAIL);
    if (rail) extras->flag_rail = *maker->get_place(rail);
    extras->doors_stay = maker->find_part(screen, DOORS_STAY) != NULL;
    extras->doors_over_the_speed = maker->find_part(screen, DOORS_OVER_THE_SPEED) != NULL;
    extras->doors_leave_the_distance = extras->doors_stay || (extras->doors_over_the_speed && !maker->find_part(screen, DISTANCE_OVER_THE_SPEED));
    extras->distance_over_the_speed = maker->find_part(screen, DISTANCE_OVER_THE_SPEED) != NULL;
    extras->distance_only_while_set = maker->find_part(screen, DISTANCE_ONLY_WHILE_SET) != NULL;
    if (extras->power) extras->power_rail = *maker->get_place(extras->power);
    if (extras->charging) extras->charging_rail = *maker->get_place(extras->charging);
    bool ours = false;
    for (size_t i = 0; i < DOOR_COUNT; i++) ours |= maker->find_part(screen, DOORS[i].id_of_ours) != NULL;
    for (size_t i = 0; extras->door_car && i < DOOR_COUNT; i++)
        extras->doors[i] = (struct door){maker->find_part(screen, ours ? DOORS[i].id_of_ours : DOORS[i].id), ours};
    maker->prepare_values(extras->values);
    return true;
}

static void set_shown(const struct maker *maker, void *part, bool visible) {
    if (part && visible != maker->is_visible(part)) maker->set_visible(part, visible);
}

static double share_of(double value, double lowest, double highest) {
    return value <= lowest ? 0 : value >= highest ? 1 : (value - lowest) / (highest - lowest);
}

static double share_on(const struct dial *dial, double value) { return share_of(value, dial->lowest, dial->highest); }

static int reach(double value, double limit, int width) { return (int)(share_of(value, 0, limit) * width + 0.5); }

static double angle_on(const struct dial *dial, double value) {
    return dial->up * share_of(value, dial->rest, dial->highest) + dial->down * share_of(-value, -dial->rest, -dial->lowest);
}

static double share_of_round(double seconds, double round) {
    double rounds = seconds / round;
    return rounds - (double)(long long)rounds;
}

/* The interface draws a needle anew even if it is turned to where it stands. Its twin for the night has not been turned before. */
static void turn(const struct maker *maker, struct needle *needle, double angle) {
    if (needle->turned == needle->part && needle->angle == angle) return;
    needle->turned = needle->part;
    needle->angle = angle;
    maker->turn_needle(needle->part, (float)angle);
}

static void show_needle(const struct maker *maker, struct needle *needle, double value, double gap, bool running) {
    if (!needle->part) return;
    double angle = angle_on(&needle->dial, value);
    turn(maker, needle, running ? nearer(needle->angle, angle, CLOSE_IN_DEGREES, gap, GLIDE_SECONDS) : angle);
}

/* A hand goes on past the full round, never back. */
static void show_hand(const struct maker *maker, struct needle *hand, double angle, double gap, bool running) {
    if (!hand->part) return;
    if (angle < hand->angle) angle += FULL_ROUND;
    double next = running ? nearer(hand->angle, angle, CLOSE_IN_DEGREES, gap, GLIDE_SECONDS) : angle;
    turn(maker, hand, next >= FULL_ROUND ? next - FULL_ROUND : next);
}

/* While the car stands, the angle stays exactly the same, so that nothing is drawn. */
static void turn_rolling_wheel(const struct maker *maker, struct needle *wheel, const uint8_t *car, double gap, bool running) {
    if (!wheel->part) return;
    double rolled = running ? share_of_round(gap * read_int(car + CAR_SPEED), SPEED_FOR_A_ROUND_IN_A_SECOND) * FULL_ROUND : 0;
    double angle = read_int(car + CAR_GEAR) == REVERSE ? wheel->angle - rolled : wheel->angle + rolled;
    turn(maker, wheel, angle < 0 ? angle + FULL_ROUND : angle >= FULL_ROUND ? angle - FULL_ROUND : angle);
}

static double brightness(const uint8_t *car) { return 100 * share_of(car[CAR_LIGHT], DARKEST, BRIGHTEST); }

static double range_of(const uint8_t *car) { return read_int(car + CAR_RANGE_IN_MILES) * (read_int(car + CAR_UNIT) == MILES ? 1 : METRES_IN_A_MILE / 1000); }

/* A tire that has not answered holds zero. */
static void watch_tires(struct tires *tires, const uint8_t *car) {
    int lowest = 0, highest = 0;
    for (int i = 0; i < TIRES; i++) {
        int pressure = read_int(car + CAR_TIRES + i * sizeof pressure);
        if (pressure > 0 && (!lowest || pressure < lowest)) lowest = pressure;
        if (pressure > highest) highest = pressure;
    }
    tires->low = lowest && lowest < (tires->low ? TIRE_LOW_UNTIL : TIRE_LOW_BELOW);
    tires->flat = lowest && lowest < (tires->flat ? TIRE_FLAT_UNTIL : TIRE_FLAT_BELOW);
    tires->too_full = highest > (tires->too_full ? TIRE_TOO_FULL_UNTIL : TIRE_TOO_FULL_ABOVE);
    tires->shown = tires->too_full && !tires->low ? highest : lowest;
}

static void show_needles(struct extras *extras, const struct maker *maker, const uint8_t *car, double gap) {
    int speed = read_int(car + CAR_SPEED);
    double power = on_power_scale(kilowatts(car));
    show_needle(maker, &extras->speed_needle, speed, gap, extras->running);
    show_needle(maker, &extras->power_needle, power, gap, extras->running);
    for (int i = 0; i < TURNING_WHEELS; i++) {
        show_needle(maker, &extras->power_wheels[i], power, gap, extras->running);
        show_needle(maker, &extras->speed_wheels[i], speed, gap, extras->running);
    }
    show_needle(maker, &extras->battery_needle, car[CAR_BATTERY], gap, extras->running);
    show_needle(maker, &extras->temperature_needle, (int8_t)car[CAR_TEMPERATURE], gap, extras->running);
    show_needle(maker, &extras->range_needle, range_of(car), gap, extras->running);
    show_needle(maker, &extras->light_needle, brightness(car), gap, extras->running);
    show_needle(maker, &extras->tire_needle, extras->tires.shown / KILOPASCALS_IN_A_BAR, gap, extras->running);
    turn_rolling_wheel(maker, &extras->rolling_wheel, car, gap, extras->running);
    show_hand(maker, &extras->hour_hand, extras->minutes % (12 * 60) * (FULL_ROUND / (12 * 60)), gap, extras->running);
    show_hand(maker, &extras->minute_hand, extras->minutes % 60 * (FULL_ROUND / 60), gap, extras->running);
}

static void put(const struct maker *maker, struct slider *slider) {
    int *edge = slider->sideways ? &slider->place.left : &slider->place.top, at = -(int)(slider->shown + 0.5);
    if (at == *edge) return;
    *edge = at;
    maker->set_place(slider->part, &slider->place);
}

/* share is how much of the strip beyond its window has slid out, at the left if the strip is wider than its window, otherwise at the top. */
static void slide(const struct maker *maker, struct slider *slider, double share, double gap, bool running) {
    if (!slider->part) return;
    double target = share * slider->hidden;
    slider->shown = running ? nearer(slider->shown, target, CLOSE_IN_POINTS, gap, GLIDE_SECONDS) : target;
    put(maker, slider);
}

/* The strip holds pictures as high as its window, from empty to full. */
static void show_one_picture(const struct maker *maker, struct slider *slider, double share) {
    if (!slider->part) return;
    int height = maker->get_place(slider->window)->height, steps = slider->hidden / height;
    slider->shown = (int)(share * steps + 0.5) * height;
    put(maker, slider);
}

static bool battery_is_low(const uint8_t *car) { return car[CAR_BATTERY] <= HIGHEST_LOW_BATTERY; }

static bool freezes(const uint8_t *car) { return (int8_t)car[CAR_TEMPERATURE] <= WARMEST_FROST; }

static void show_sliders(struct extras *extras, const struct maker *maker, const uint8_t *car, double gap) {
    double power = on_power_scale(kilowatts(car));
    slide(maker, &extras->horizon_ball, share_of(-power, -POWER_LIMIT, CHARGING_LIMIT), gap, extras->running);
    slide(maker, &extras->using_column, share_of(power, 0, POWER_LIMIT), gap, extras->running);
    slide(maker, &extras->charging_column, share_of(power, -CHARGING_LIMIT, 0), gap, extras->running);
    slide(maker, &extras->rising_charge, share_of(-power, 0, CHARGING_LIMIT), gap, extras->running);
    set_shown(maker, extras->rising_charge.part, extras->rising_charge.shown >= 0.5);
    slide(maker, &extras->power_ball, share_on(&extras->power_needle.dial, power), gap, extras->running);
    slide(maker, &extras->battery_column, share_of(car[CAR_BATTERY], 0, 100), gap, extras->running);
    slide(maker, &extras->low_battery_column, share_of(car[CAR_BATTERY], 0, 100), gap, extras->running);
    set_shown(maker, extras->low_battery_column.part, battery_is_low(car));
    slide(maker, &extras->power_tape, 1 - share_of(power, -HIGHEST_POWER_NUMBER, HIGHEST_POWER_NUMBER), gap, extras->running);
    slide(maker, &extras->speed_tape, 1 - share_of(read_int(car + CAR_SPEED), SPEED_DIAL.lowest, SPEED_DIAL.highest), gap, extras->running);
    slide(maker, &extras->speed_column, share_of(read_int(car + CAR_SPEED), SPEED_DIAL.lowest, SPEED_DIAL.highest), gap, extras->running);
    slide(maker, &extras->battery_tape, 1 - share_of(car[CAR_BATTERY], 0, 100), gap, extras->running);
    slide(maker, &extras->temperature_column, share_on(&extras->temperature_needle.dial, (int8_t)car[CAR_TEMPERATURE]), gap, extras->running);
    slide(maker, &extras->frost_column, share_on(&extras->temperature_needle.dial, (int8_t)car[CAR_TEMPERATURE]), gap, extras->running);
    set_shown(maker, extras->frost_column.part, freezes(car));
    slide(maker, &extras->range_column, share_on(&extras->range_needle.dial, range_of(car)), gap, extras->running);
    slide(maker, &extras->tire_column, share_on(&extras->tire_needle.dial, extras->tires.shown / KILOPASCALS_IN_A_BAR), gap, extras->running);
    show_one_picture(maker, &extras->battery_pictures, share_of(car[CAR_BATTERY], 0, 100));
}

static void show_bar(const struct maker *maker, void *part, struct place place, int *shown, int width, bool grows_left) {
    if (!part || width == *shown) return;
    if (grows_left) place.left += place.width - width;
    place.width = width;
    if (width) maker->set_place(part, &place);
    if (!width != !*shown) maker->set_visible(part, width > 0);
    *shown = width;
}

static uint8_t alpha_of(double share) { return (uint8_t)(share * 255 + 0.5); }

static void show_faded(const struct maker *maker, void *part, double share) {
    if (!part) return;
    maker->set_alpha(part, alpha_of(share));
    maker->set_visible(part, share > 0);
}

static void light_mark(const struct extras *extras, const struct maker *maker, struct mark *mark, double light) {
    if (extras->running && light == mark->light) return;
    show_faded(maker, mark->part, light);
    mark->light = light;
}

/* They grow from zero to both sides, or fill from the lowest one on. Those that are not in use stay dark and follow all the same. */
static void show_bars(struct extras *extras, const struct maker *maker, struct bars *bars, const struct row *row, double value, double gap, bool from_the_lowest, bool in_use) {
    bars->shown = extras->running ? nearer(bars->shown, value, CLOSE_IN_DEGREES, gap, GLIDE_SECONDS) : value;
    for (int i = 0; i < row->count; i++) {
        int at = i - row->below_zero;
        double light = at < 0 && !from_the_lowest ? share_of(-bars->shown, (-at - 1) * row->step_below, -at * row->step_below) : share_of(bars->shown, at * row->step, (at + 1) * row->step);
        light_mark(extras, maker, &bars->marks[i], in_use ? light : 0);
    }
}

static bool has_bars(const struct bars *bars) {
    for (int i = 0; i < MOST_BARS; i++)
        if (bars->marks[i].part) return true;
    return false;
}

static void put_at_height(const struct maker *maker, void *part, int middle) {
    struct place place = *maker->get_place(part);
    int top = middle - place.height / 2;
    if (top == place.top) return;
    place.top = top;
    maker->set_place(part, &place);
}

static void show_flag(struct extras *extras, const struct maker *maker, double power, double gap) {
    if (!extras->power_flag || !extras->power_window) return;
    double target = extras->flag_rail.top + extras->flag_rail.height * (1 - share_of(power, -CHARGING_LIMIT, POWER_LIMIT));
    extras->flag_at = extras->running ? nearer(extras->flag_at, target, CLOSE_IN_POINTS, gap, GLIDE_SECONDS) : target;
    put_at_height(maker, extras->power_flag, (int)(extras->flag_at + 0.5));
    put_at_height(maker, extras->power_window, (int)(extras->flag_at + 0.5));
}

/* A line that climbs: of all lines only the one nearest to the value shines, and it moves the rest of the way. On a scale of bars it stays in its place. */
static void show_line(struct extras *extras, const struct maker *maker, struct bars *lines, const struct row *row, double value, double gap, double glide, bool climbs) {
    lines->shown = extras->running ? nearer(lines->shown, value, CLOSE_IN_DEGREES, gap, glide) : value;
    double at = share_of(lines->shown / row->step + row->below_zero, 0, row->count - 1) * (row->count - 1);
    int nearest = (int)(at + 0.5), beside = nearest ? nearest - 1 : 1;
    if (!lines->marks[nearest].part) return;
    for (int i = 0; i < row->count; i++) light_mark(extras, maker, &lines->marks[i], i == nearest);
    if (!climbs) return;
    struct place place = lines->places[nearest];
    const struct place *now = maker->get_place(lines->marks[nearest].part), *next = &lines->places[beside];
    double way = (at - nearest) / (beside - nearest);
    place.left = (int)(place.left + way * (next->left - place.left) + 0.5);
    place.top = (int)(place.top + way * (next->top - place.top) + 0.5);
    if (place.left != now->left || place.top != now->top) maker->set_place(lines->marks[nearest].part, &place);
}

/* Answers whether anything has to be drawn anew. */
static bool fade(double *share, bool in, const struct extras *extras, double gap, double seconds) {
    double step = extras->running ? gap / seconds : 1;
    double before = *share;
    *share = share_of(before + (in ? step : -step), 0, 1);
    return !extras->running || *share != before;
}

static void show_road(struct extras *extras, const struct maker *maker, bool driving, double gap) {
    if (!fade(&extras->road_share, driving, extras, gap, FADE_SECONDS)) return;
    show_faded(maker, extras->road, extras->road_share);
    show_faded(maker, extras->horizon, extras->road_share);
}

/* The open doors take on the strength of the car they belong to. The maker's program shows and hides its own,
 * ours stay until the car has faded out. In a place of their own, the car always stays.
 * While driving, an open door asks for more attention, and always begins by being seen. */
static void show_doors(struct extras *extras, const struct maker *maker, uint8_t open, bool driving, double seconds, double gap) {
    if (!extras->door_car) return;
    if (!open) extras->doors_opened = seconds;
    double since = seconds - extras->doors_opened;
    bool takes_turns = driving && extras->doors_over_the_speed, blinks = driving && extras->doors_stay;
    bool its_turn = !takes_turns || share_of_round(since, SECONDS_FOR_DOOR_AND_SPEED) < 0.5;
    if (blinks && share_of_round(since, SECONDS_FOR_A_BLINK) >= 0.5) open = 0;
    bool faded = fade(&extras->doors_share, (open && its_turn) || extras->doors_stay, extras, gap, takes_turns ? TURN_SECONDS : FADE_SECONDS);
    if (faded) show_faded(maker, extras->door_car, extras->doors_share);
    for (size_t i = 0; i < DOOR_COUNT; i++) {
        const struct door *door = &extras->doors[i];
        if (!door->part) continue;
        if (faded) maker->set_alpha(door->part, alpha_of(extras->doors_share));
        bool visible = open || extras->doors_stay ? open & DOORS[i].open : maker->is_visible(door->part) && extras->doors_share > 0;
        if (door->ours) set_shown(maker, door->part, visible);
    }
}

static void show_together(const struct maker *maker, void *const *parts, size_t count, bool visible) {
    for (size_t i = 0; i < count; i++)
        if (parts[i]) maker->set_visible(parts[i], visible);
}

/* Unless the doors have a place of their own or cover the speed, the distance shares it with them. It is gone at once when one opens, and back when the car has faded out.
 * A distance that covers the speed too is there only for a moment. */
static bool make_room(struct extras *extras, const struct maker *maker, bool known, bool just_set) {
    bool is_free = (extras->doors_leave_the_distance || !extras->doors_share) && (just_set || !extras->distance_over_the_speed), shown = is_free && known;
    void *const always[] = {extras->distance, extras->radar_beam, extras->phosphor.window};
    void *const only_known[] = {extras->distance_tape.window, extras->distance_pulse.window, extras->number_window, extras->distance_needle.part};
    if (!extras->running || is_free != extras->window_is_free) show_together(maker, always, sizeof always / sizeof *always, is_free);
    if (!extras->running || shown != extras->distance_is_shown) show_together(maker, only_known, sizeof only_known / sizeof *only_known, shown);
    extras->window_is_free = is_free;
    extras->distance_is_shown = shown;
    return is_free;
}

/* The marks light up one after another. */
static void show_marks(struct extras *extras, const struct maker *maker, int steps, double gap) {
    double most = extras->running ? gap / SECONDS_FOR_A_DISTANCE_STEP : MOST_DISTANCE_STEPS;
    double way = steps - extras->distance_steps;
    extras->distance_steps += way > most ? most : way < -most ? -most : way;
    if (!extras->window_is_free) extras->distance_steps = 0;
    for (int i = 0; i < MOST_DISTANCE_STEPS; i++) light_mark(extras, maker, &extras->distance_marks[i], share_of(extras->distance_steps, i, i + 1));
}

/* Zero once it was set long enough ago, for a look that shows the distance only then. */
static int steps_to_show(struct extras *extras, int steps, double seconds) {
    if (!extras->distance_only_while_set) return steps;
    if (steps && extras->distance_seen && steps != extras->distance_seen) extras->distance_goes = seconds + SECONDS_AFTER_SETTING_THE_DISTANCE;
    extras->distance_seen = steps;
    return seconds < extras->distance_goes ? steps : 0;
}

/* The echo shines as the beam passes the top, and grows fainter until it comes round again. Answers how strongly it shines. */
static double turn_beam(struct extras *extras, const struct maker *maker, double seconds) {
    if (!extras->radar_beam) return 1;
    double turned = share_of_round(seconds, SECONDS_FOR_A_ROUND), left = 1 - turned, echo = FAINTEST_ECHO + (1 - FAINTEST_ECHO) * left * left;
    maker->turn_needle(extras->radar_beam, (float)(turned * FULL_ROUND));
    if (extras->distance_tape.part) maker->set_alpha(extras->distance_tape.part, alpha_of(echo));
    return echo;
}

/* The strip lies over the trace of an oscilloscope. It repeats itself after as many points as it is longer than its window. */
static void run_beam(struct slider *phosphor, const struct maker *maker, double seconds) {
    if (!phosphor->part) return;
    phosphor->shown = (1 - share_of_round(seconds, SECONDS_FOR_A_TRACE)) * phosphor->hidden;
    put(maker, phosphor);
}

/* The first colour is drawn into the background, the others lie over it one above the other. Each stays for a while before the next one lights up. */
static void change_neon(struct extras *extras, const struct maker *maker, double seconds) {
    double passed = share_of_round(seconds, SECONDS_FOR_ALL_COLOURS) * (MORE_COLOURS + 1);
    int colour = (int)passed;
    double next = share_of(passed - colour, 0.5, 1);
    const double shares[MORE_COLOURS] = {colour == 0 ? next : colour == 1, colour == 1 ? next : colour == 2 ? 1 - next : 0};
    for (int i = 0; i < MORE_COLOURS; i++) {
        struct neon *neon = &extras->neon[i];
        int step = (int)(shares[i] * STEPS_TO_A_COLOUR + 0.5);
        if (!extras->running || step != neon->step) show_faded(maker, neon->part, (double)step / STEPS_TO_A_COLOUR);
        neon->step = step;
    }
}

static void show_distance(struct extras *extras, const struct maker *maker, const uint8_t *car, double seconds, double gap) {
    int steps = read_int(car + CAR_DISTANCE);
    if (steps < 0 || steps > MOST_DISTANCE_STEPS) steps = 0;
    int marks = steps_to_show(extras, steps, seconds);
    bool is_free = make_room(extras, maker, steps, marks);
    show_marks(extras, maker, marks, gap);
    double echo = is_free ? turn_beam(extras, maker, seconds) : 0;
    for (int i = 0; i < MOST_DISTANCE_STEPS; i++) light_mark(extras, maker, &extras->distance_echoes[i], i + 1 == steps ? echo : 0);
    if (!is_free) return;
    run_beam(&extras->phosphor, maker, seconds);
    if (!steps) return;
    double share = share_of(steps, 1, MOST_DISTANCE_STEPS);
    slide(maker, &extras->distance_tape, share, gap, extras->running);
    slide(maker, &extras->distance_pulse, 1 - share, gap, extras->running);
    roll(&extras->distance_number, &DISTANCE_NUMBER, maker, steps, gap);
    show_needle(maker, &extras->distance_needle, steps, gap, extras->running);
    for (int i = 0; i < DISTANCE_WHEELS; i++) show_needle(maker, &extras->distance_wheels[i], steps, gap, extras->running);
}

/* The first line stands one step above zero. */
static void show_limit_line(struct extras *extras, const struct maker *maker, bool visible, int speed, double gap) {
    struct bars *lines = &extras->limit_lines;
    double line = extras->limit + TOO_FAST_FROM - LIMIT_LINES.step;
    if (visible && (extras->limit_to_the_end || extras->limit_to_the_speed)) {
        double reached = speed - LIMIT_LINES.step, end = extras->limit_to_the_end ? LIMIT_LINES.count * LIMIT_LINES.step : reached > line ? reached : line;
        for (int i = 0; i < LIMIT_LINES.count; i++) light_mark(extras, maker, &lines->marks[i], i * LIMIT_LINES.step >= line && i * LIMIT_LINES.step <= end);
        return;
    }
    if (visible) {
        show_line(extras, maker, lines, &LIMIT_LINES, line, gap, GLIDE_SECONDS_FOR_A_LIMIT, extras->speed_lines.marks[0].part);
        return;
    }
    lines->shown = line;
    for (int i = 0; i < LIMIT_LINES.count; i++) light_mark(extras, maker, &lines->marks[i], 0);
}

/* The maker's program shows and hides the sign, the wheels stand inside it. */
static void show_speed_limit(struct extras *extras, const struct maker *maker, int limit, int speed, double gap) {
    if (!extras->makers_limit_sign || !extras->limit_window) return;
    bool has_limit = limit <= HIGHEST_LIMIT;
    if (limit && has_limit) extras->limit = limit;
    roll(&extras->speed_limit, &SPEED_LIMIT, maker, extras->limit, gap);
    bool visible = has_limit && maker->is_visible(extras->makers_limit_sign);
    set_shown(maker, extras->limit_window, visible);
    extras->too_fast = visible && limit && speed - limit >= (extras->too_fast ? TOO_FAST_UNTIL : TOO_FAST_FROM);
    show_needle(maker, &extras->limit_stop, extras->limit + TOO_FAST_FROM, gap, extras->running);
    show_needle(maker, &extras->lit_stop, extras->limit + TOO_FAST_FROM, gap, extras->running);
    show_limit_line(extras, maker, visible, speed, gap);
    set_shown(maker, extras->limit_stop.part, visible);
    set_shown(maker, extras->lit_stop.part, extras->too_fast);
}

/* Numbers that take on the colour of a warning. Answers whether the light has changed. */
static bool show_numbers(struct extras *extras, const struct maker *maker, struct wheels *usual, const struct counter *counter, struct lit_numbers *lit, const struct counter *lit_counter, double value, bool warns, double gap) {
    bool changed = fade(&lit->share, warns, extras, gap, FADE_SECONDS);
    /* Numbers that fade have no wheel to hide the usual ones, so those go out as the others light up. */
    if (lit->wheels.fades) {
        lit->wheels.strength = lit->share;
        usual->strength = 1 - lit->share;
        roll(&lit->wheels, lit_counter, maker, value, gap);
    }
    roll(usual, counter, maker, value, gap);
    if (!lit->wheels.strips[0].part) return changed;
    if (changed) set_shown(maker, lit->window, lit->share > 0);
    if (lit->wheels.fades) return changed;
    /* A second set of wheels lies over the usual ones and looks lit from inside. It turns only while it shines. */
    if (changed) shine(&lit->wheels, lit_counter, maker, alpha_of(lit->share));
    if (lit->share > 0) turn_alike(&lit->wheels, lit_counter, maker, usual);
    return changed;
}

static void show_speed(struct extras *extras, const struct maker *maker, int speed, double gap) {
    if (show_numbers(extras, maker, &extras->speed, &SPEED, &extras->lit_speed, &LIT_SPEED, speed, extras->too_fast, gap)) show_faded(maker, extras->too_fast_sign, extras->lit_speed.share);
}

/* The interface's own sign shines in N and D, which says little, so ours follow the gear and the speed. */
static void show_gear_signs(const struct extras *extras, const struct maker *maker, const uint8_t *car) {
    int gear = read_int(car + CAR_GEAR);
    bool stands = !read_int(car + CAR_SPEED), stands_in_neutral = stands && gear == NEUTRAL;
    set_shown(maker, extras->ready, stands && (gear == REVERSE || gear == DRIVE));
    set_shown(maker, extras->neutral_sign, gear == NEUTRAL);
    set_shown(maker, extras->running_sign, !stands && gear == DRIVE);
    set_shown(maker, extras->reverse_sign, gear == REVERSE);
    if (!extras->standing_in_neutral) return;
    set_shown(maker, extras->standing_in_neutral, stands_in_neutral);
    set_shown(maker, extras->speed_window, !stands_in_neutral);
}

/* Two hours of driving ask for a break. Every screen counts on, and only a real rest begins anew, such as one the display has slept through. */
static bool needs_a_break(const uint8_t *car, double seconds) {
    static struct {
        double driven, rested, last;
    } journey;
    double gap = seconds - journey.last;
    bool drives = in_gear(car) && gap >= 0 && gap < SECONDS_OF_REST;
    journey.last = seconds;
    journey.rested = drives ? 0 : gap < 0 ? SECONDS_OF_REST : journey.rested + gap;
    journey.driven = drives ? journey.driven + gap : journey.rested >= SECONDS_OF_REST ? 0 : journey.driven;
    return journey.driven >= SECONDS_UNTIL_A_BREAK;
}

static void show_warnings(struct extras *extras, const struct maker *maker, const uint8_t *car, double seconds) {
    set_shown(maker, extras->battery_low, battery_is_low(car));
    set_shown(maker, extras->frost, freezes(car));
    set_shown(maker, extras->take_a_break, needs_a_break(car, seconds));
    bool flat = extras->tires.flat, amber = !flat && (extras->tires.low || extras->tires.too_full);
    set_shown(maker, extras->low_tire, amber);
    set_shown(maker, extras->low_tire_lamp, amber);
    set_shown(maker, extras->flat_tire, flat);
    set_shown(maker, extras->flat_tire_lamp, flat);
    extras->needs_much_power = kilowatts(car) >= (extras->needs_much_power ? MUCH_POWER_UNTIL : MUCH_POWER_FROM);
    set_shown(maker, extras->much_power, extras->needs_much_power);
}

static void show_counters(struct extras *extras, const struct maker *maker, const uint8_t *car, double gap) {
    bool miles = read_int(car + CAR_UNIT) == MILES;
    double metres = miles ? METRES_IN_A_MILE : 1000;
    double range = (int)(range_of(car) + 0.5);
    roll(&extras->odometer, &ODOMETER, maker, (uint32_t)read_int(car + CAR_ODOMETER) * 10.0 / metres, gap);
    roll(&extras->trip_counter, &TRIP_COUNTER, maker, read_int(car + CAR_TRIP) * 10.0 / metres, gap);
    roll(&extras->range_counter, &RANGE_COUNTER, maker, range > 999 ? 999 : range, gap);
    roll(&extras->clock, &CLOCK, maker, extras->minutes, gap);
    show_numbers(extras, maker, &extras->battery, &BATTERY, &extras->lit_battery, &LIT_BATTERY, car[CAR_BATTERY], battery_is_low(car), gap);
    show_numbers(extras, maker, &extras->outside, &OUTSIDE, &extras->lit_outside, &LIT_OUTSIDE, (int8_t)car[CAR_TEMPERATURE], freezes(car), gap);
    roll(&extras->tire_counter, &TIRE_COUNTER, maker, (int)(extras->tires.shown / 10.0 + 0.5), gap);
    double power = power_in_digits(kilowatts(car));
    show_numbers(extras, maker, &extras->power_counter, &POWER_COUNTER, &extras->lit_power, &LIT_POWER, power, power < 0, gap);
    roll(&extras->light_counter, &LIGHT_COUNTER, maker, (int)(brightness(car) + 0.5), gap);
    show_speed_limit(extras, maker, read_int(car + CAR_SPEED_LIMIT), read_int(car + CAR_SPEED), gap);
    show_speed(extras, maker, read_int(car + CAR_SPEED), gap);
}

/* The interface knows the time zone and whether to count to 12 or 24. */
static void read_clock(struct extras *extras, const struct maker *maker) {
    int hours, minutes;
    const struct maker_string *written = maker->get_text(extras->time);
    if (written && written->text && sscanf(written->text, "%d:%d", &hours, &minutes) == 2) extras->minutes = hours * 60 + minutes;
}

static void show_texts(struct extras *extras, const struct maker *maker, const uint8_t *car) {
    memcpy(extras->values + VALUES_TRIP, car + CAR_TRIP, 4);
    memcpy(extras->values + VALUES_UNIT, car + CAR_UNIT, 4);
    extras->values[VALUES_TEMPERATURE] = car[CAR_TEMPERATURE];
    if (extras->trip) {
        struct maker_string name = {.size = sizeof TRIP_NAME - 1};
        memcpy(name.short_text, TRIP_NAME, sizeof TRIP_NAME);
        name.text = name.short_text;
        maker->show_distance(extras->values, &name, extras->trip);
    }
    if (extras->temperature) maker->show_temperature(extras->values, extras->temperature);
    if (extras->time) {
        maker->show_time(extras->values, extras->time);
        read_clock(extras, maker);
    }
}

void show_extras(struct extras *extras, const struct maker *maker, const uint8_t *car, double seconds) {
    if (!holds_values(car)) return;
    watch_tires(&extras->tires, car);
    double power = on_power_scale(kilowatts(car));
    show_bar(maker, extras->power, extras->power_rail, &extras->power_width,
             reach(power, POWER_LIMIT, extras->power_rail.width), false);
    show_bar(maker, extras->charging, extras->charging_rail, &extras->charging_width,
             reach(-power, CHARGING_LIMIT, extras->charging_rail.width), true);
    double gap = seconds - extras->last_seconds;
    show_road(extras, maker, in_gear(car), gap);
    for (int i = 0; i < BRAKE_LIGHTS; i++) set_shown(maker, extras->brake_lights[i], car[CAR_LAMPS] & BRAKING);
    show_doors(extras, maker, car[CAR_DOORS], read_int(car + CAR_SPEED), seconds, gap);
    show_distance(extras, maker, car, seconds, gap);
    change_neon(extras, maker, seconds);
    if (!extras->running || seconds - extras->texts_seconds >= SECONDS_BETWEEN_TEXTS) {
        extras->texts_seconds = seconds;
        show_texts(extras, maker, car);
    }
    show_needles(extras, maker, car, gap);
    show_sliders(extras, maker, car, gap);
    show_bars(extras, maker, &extras->speed_bars, &SPEED_BARS, read_int(car + CAR_SPEED), gap, true, true);
    show_bars(extras, maker, &extras->power_bars, &POWER_BARS, power, gap, false, true);
    show_bars(extras, maker, &extras->power_steps, &POWER_STEPS, power, gap, false, true);
    show_line(extras, maker, &extras->speed_lines, &SPEED_LINES, read_int(car + CAR_SPEED), gap, GLIDE_SECONDS, true);
    show_line(extras, maker, &extras->power_lines, &POWER_LINES, power, gap, GLIDE_SECONDS, true);
    bool low = battery_is_low(car) && extras->low_battery_bars.marks[0].part, cold = freezes(car) && has_bars(&extras->frost_bars);
    show_bars(extras, maker, &extras->battery_bars, &BATTERY_BARS, car[CAR_BATTERY], gap, true, !low);
    show_bars(extras, maker, &extras->low_battery_bars, &LOW_BATTERY_BARS, car[CAR_BATTERY], gap, true, low);
    /* A scale that begins above the coldest bar fills from its lowest one. */
    bool from_the_lowest = extras->temperature_needle.part || !extras->temperature_bars.marks[0].part;
    show_bars(extras, maker, &extras->temperature_bars, &TEMPERATURE_BARS, (int8_t)car[CAR_TEMPERATURE], gap, from_the_lowest, !cold);
    show_bars(extras, maker, &extras->frost_bars, &FROST_BARS, (int8_t)car[CAR_TEMPERATURE], gap, from_the_lowest, cold);
    show_bars(extras, maker, &extras->tire_bars, &TIRE_BARS, 100 * share_on(&extras->tire_needle.dial, extras->tires.shown / KILOPASCALS_IN_A_BAR), gap, true, true);
    show_flag(extras, maker, power, gap);
    show_counters(extras, maker, car, gap);
    show_gear_signs(extras, maker, car);
    show_warnings(extras, maker, car, seconds);
    extras->last_seconds = seconds;
    extras->running = true;
}

int show_tire(const struct maker *maker, makers_show_tire own, void *values, struct maker_string *which, void *warning,
              void *part) {
    char text[16];
    int has_warning = own(values, which, warning, part);
    if (part) {
        as_the_car_writes(maker->get_text(part)->text, text, sizeof text);
        maker->set_text(part, text);
    }
    return has_warning;
}
