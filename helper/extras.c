#include "extras.h"
#include <ctype.h>
#include <stdio.h>
#include <string.h>

enum { TRIP = 50101, TIME, TEMPERATURE, POWER, CHARGING, ROAD, HORIZON, TRIP_COUNTER, RANGE_COUNTER, DOOR_CAR };
enum { SPEED_NEEDLE = 90101, POWER_NEEDLE, BATTERY_NEEDLE, TEMPERATURE_NEEDLE };

enum {
    CAR_IS_NEW = 0,
    CAR_SPEED = 0x08,
    CAR_POWER = 0x14,
    CAR_GEAR = 0x1C,
    CAR_RANGE_IN_MILES = 0x24,
    CAR_TRIP = 0x28,
    CAR_DOORS = 0x30,
    CAR_UNIT = 0x3C,
    CAR_BATTERY = 0x41,
    CAR_TEMPERATURE = 0x5C
};
enum { VALUES_TEMPERATURE = 0x28, VALUES_TRIP = 0x34, VALUES_UNIT = 0x54 };
enum { REVERSE = 2, DRIVE = 4 };
enum { MILES = 1 };

static const int MAKERS_DOORS[] = {50035, 50036, 50037, 50039, 50040, 50041};
static const char TRIP_NAME[] = "\xE5\x8D\x95\xE7\xA8\x8B";
static const double POWER_LIMIT = 84, CHARGING_LIMIT = 84;
static const double METRES_IN_A_MILE = 1609.344;
static const double FADE_SECONDS = 0.6, SECONDS_BETWEEN_TEXTS = 1;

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

bool find_extras(struct extras *extras, const struct maker *maker, void *screen) {
    memset(extras, 0, sizeof *extras);
    const struct {
        void **part;
        int id;
    } wanted[] = {{&extras->trip, TRIP}, {&extras->time, TIME}, {&extras->temperature, TEMPERATURE}, {&extras->power, POWER},
                  {&extras->charging, CHARGING}, {&extras->road, ROAD}, {&extras->horizon, HORIZON},
                  {&extras->trip_counter, TRIP_COUNTER}, {&extras->range_counter, RANGE_COUNTER},
                  {&extras->door_car, DOOR_CAR},
                  {&extras->speed_needle, SPEED_NEEDLE}, {&extras->power_needle, POWER_NEEDLE},
                  {&extras->battery_needle, BATTERY_NEEDLE}, {&extras->temperature_needle, TEMPERATURE_NEEDLE}};
    bool any = false;
    for (size_t i = 0; i < sizeof wanted / sizeof *wanted; i++)
        any |= (*wanted[i].part = maker->find_part(screen, wanted[i].id)) != NULL;
    if (!any) return false;
    if (extras->power) extras->power_rail = *maker->get_place(extras->power);
    if (extras->charging) extras->charging_rail = *maker->get_place(extras->charging);
    for (size_t i = 0; extras->door_car && i < sizeof MAKERS_DOORS / sizeof *MAKERS_DOORS; i++)
        extras->doors[i] = maker->find_part(screen, MAKERS_DOORS[i]);
    maker->prepare_values(extras->values);
    return true;
}

static double share_of(double value, double lowest, double highest) {
    return value <= lowest ? 0 : value >= highest ? 1 : (value - lowest) / (highest - lowest);
}

static int reach(double value, double limit, int width) { return (int)(share_of(value, 0, limit) * width + 0.5); }

static void show_needle(const struct maker *maker, void *needle, double angle) {
    if (needle) maker->turn_needle(needle, (float)angle);
}

static void show_needles(const struct extras *extras, const struct maker *maker, const uint8_t *car) {
    int power = read_int(car + CAR_POWER);
    show_needle(maker, extras->speed_needle, 240 * share_of(read_int(car + CAR_SPEED), 0, 240));
    show_needle(maker, extras->power_needle,
                170 * share_of(power, 0, POWER_LIMIT) - 70 * share_of(-power, 0, CHARGING_LIMIT));
    show_needle(maker, extras->battery_needle, -110 * share_of(car[CAR_BATTERY], 0, 100));
    show_needle(maker, extras->temperature_needle, -110 * share_of((int8_t)car[CAR_TEMPERATURE], -20, 40));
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

/* Answers whether anything has to be drawn anew. */
static bool fade(double *share, bool in, const struct extras *extras, double gap) {
    double step = extras->running ? gap / FADE_SECONDS : 1;
    double before = *share;
    *share = share_of(before + (in ? step : -step), 0, 1);
    return !extras->running || *share != before;
}

static void show_road(struct extras *extras, const struct maker *maker, bool driving, double gap) {
    if (!fade(&extras->road_share, driving, extras, gap)) return;
    show_faded(maker, extras->road, extras->road_share);
    show_faded(maker, extras->horizon, extras->road_share);
}

/* The maker's program shows and hides the open doors. They only take on the strength of the car they belong to. */
static void show_doors(struct extras *extras, const struct maker *maker, bool open, double gap) {
    if (!extras->door_car || !fade(&extras->doors_share, open, extras, gap)) return;
    show_faded(maker, extras->door_car, extras->doors_share);
    for (size_t i = 0; i < sizeof extras->doors / sizeof *extras->doors; i++)
        if (extras->doors[i]) maker->set_alpha(extras->doors[i], alpha_of(extras->doors_share));
}

/* The wheel for tenths is written as a letter, "a" for 0, because it looks different. */
static void show_counters(const struct extras *extras, const struct maker *maker, const uint8_t *car) {
    bool miles = read_int(car + CAR_UNIT) == MILES;
    char wheels[16];
    if (extras->trip_counter) {
        int tenths = (int)(read_int(car + CAR_TRIP) * 10.0 / (miles ? METRES_IN_A_MILE : 1000));
        snprintf(wheels, sizeof wheels, "%03d%c", tenths / 10 % 1000, 'a' + tenths % 10);
        maker->set_text(extras->trip_counter, wheels);
    }
    if (extras->range_counter) {
        int left = (int)(read_int(car + CAR_RANGE_IN_MILES) * (miles ? 1 : METRES_IN_A_MILE / 1000) + 0.5);
        snprintf(wheels, sizeof wheels, "%03d", left > 999 ? 999 : left);
        maker->set_text(extras->range_counter, wheels);
    }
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
    if (extras->time) maker->show_time(extras->values, extras->time);
}

void show_extras(struct extras *extras, const struct maker *maker, const uint8_t *car, double seconds) {
    if (!car[CAR_IS_NEW]) return;
    int power = read_int(car + CAR_POWER), gear = read_int(car + CAR_GEAR);
    show_bar(maker, extras->power, extras->power_rail, &extras->power_width,
             reach(power, POWER_LIMIT, extras->power_rail.width), false);
    show_bar(maker, extras->charging, extras->charging_rail, &extras->charging_width,
             reach(-power, CHARGING_LIMIT, extras->charging_rail.width), true);
    show_needles(extras, maker, car);
    double gap = seconds - extras->last_seconds;
    show_road(extras, maker, gear >= REVERSE && gear <= DRIVE, gap);
    show_doors(extras, maker, car[CAR_DOORS] != 0, gap);
    if (!extras->running || seconds - extras->texts_seconds >= SECONDS_BETWEEN_TEXTS) {
        extras->texts_seconds = seconds;
        show_texts(extras, maker, car);
        show_counters(extras, maker, car);
    }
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
