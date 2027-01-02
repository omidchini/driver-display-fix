#pragma once
#include "wheels.h"

enum { SPEED_NEEDLE = 90101, POWER_NEEDLE, BATTERY_NEEDLE, TEMPERATURE_NEEDLE, HOUR_HAND, MINUTE_HAND, RADAR_BEAM, LIMIT_STOP, LIT_STOP, DISTANCE_NEEDLE, FIRST_POWER_WHEEL, FIRST_SPEED_WHEEL = 90113, RANGE_NEEDLE = 90115, LIGHT_NEEDLE, ROLLING_WHEEL, TIRE_NEEDLE, FIRST_DISTANCE_WHEEL = 90141 };

enum { MOST_BARS = 49, MORE_COLOURS = 2, BRAKE_LIGHTS = 3, MOST_DISTANCE_STEPS = 7, TURNING_WHEELS = 2, DISTANCE_WHEELS = 3 };

struct extras {
    void *trip, *time, *temperature;
    void *power, *charging, *road, *horizon;
    struct wheels odometer, trip_counter, range_counter, clock, speed, battery, outside, speed_limit, power_counter, distance_number, light_counter, tire_counter;
    /* A second set of numbers over the usual ones, in the colour of a warning. share says how strongly it shines. */
    struct lit_numbers {
        struct wheels wheels;
        void *window;
        double share;
    } lit_speed, lit_battery, lit_outside, lit_power;
    void *battery_low, *frost, *much_power, *low_tire, *low_tire_lamp, *flat_tire, *flat_tire_lamp, *take_a_break;
    bool needs_much_power;
    /* shown is the pressure of the lowest tire, or of the fullest one if only that one is worth a look. */
    struct tires {
        bool low, flat, too_full;
        int shown;
    } tires;
    void *ready, *neutral_sign, *running_sign, *reverse_sign, *standing_in_neutral, *speed_window;
    void *makers_limit_sign, *limit_window;
    int limit;
    bool too_fast, limit_to_the_end, limit_to_the_speed;
    void *door_car, *brake_lights[BRAKE_LIGHTS], *distance, *number_window, *radar_beam, *too_fast_sign;
    struct mark {
        void *part;
        double light;
    } distance_marks[MOST_DISTANCE_STEPS], distance_echoes[MOST_DISTANCE_STEPS];
    struct neon {
        void *part;
        int step;
    } neon[MORE_COLOURS];
    struct bars {
        struct mark marks[MOST_BARS];
        struct place places[MOST_BARS];
        double shown;
    } speed_bars, power_bars, battery_bars, speed_lines, limit_lines, power_lines, temperature_bars, power_steps, low_battery_bars, frost_bars, tire_bars;
    struct door {
        void *part;
        bool ours;
    } doors[6];
    bool doors_stay, doors_leave_the_distance, doors_over_the_speed;
    double doors_opened;
    struct needle {
        void *part, *turned;
        double angle;
        /* The degrees it turns from where it rests down to its lowest value and up to its highest. */
        struct dial {
            double lowest, rest, highest, down, up;
        } dial;
    } speed_needle, power_needle, battery_needle, temperature_needle, hour_hand, minute_hand, limit_stop, lit_stop, distance_needle, range_needle, light_needle, rolling_wheel, tire_needle, power_wheels[TURNING_WHEELS], speed_wheels[TURNING_WHEELS], distance_wheels[DISTANCE_WHEELS];
    struct slider {
        void *part, *window;
        struct place place;
        bool sideways;
        int hidden;
        double shown;
    } horizon_ball, using_column, charging_column, battery_column, distance_tape, distance_pulse, phosphor, battery_pictures, power_ball, rising_charge, power_tape, speed_tape, battery_tape, temperature_column, range_column, speed_column, tire_column, low_battery_column, frost_column;
    struct place power_rail, charging_rail;
    /* A flag that climbs beside a scale together with the number of the power. */
    void *power_flag, *power_window;
    struct place flag_rail;
    double flag_at;
    int power_width, charging_width;
    double road_share, doors_share, distance_steps;
    /* Some looks show the distance only for a moment after it was set. */
    bool distance_only_while_set, distance_over_the_speed;
    int distance_seen;
    double distance_goes;
    bool window_is_free, distance_is_shown;
    int minutes;
    double last_seconds, texts_seconds;
    bool running, night;
    _Alignas(8) uint8_t values[128];
};

enum { CAR_SIZE = 0x7C };

/* The interface marks its collection once it has values from the car. */
bool holds_values(const uint8_t *car);
bool in_gear(const uint8_t *car);
/* Whether the screen has any part of ours. Parts it lacks stay out of use. */
bool find_extras(struct extras *extras, const struct maker *maker, void *screen);
/* car is the interface's own collection of the car's values. */
void show_extras(struct extras *extras, const struct maker *maker, const uint8_t *car, double seconds);
/* "3.0Bar" becomes "3.0 bar". */
void as_the_car_writes(const char *written, char *text, size_t size);
typedef int (*makers_show_tire)(void *values, struct maker_string *which, void *warning, void *part);
/* Answers whether the tire has a warning, as the maker's own function does. */
int show_tire(const struct maker *maker, makers_show_tire own, void *values, struct maker_string *which, void *warning,
              void *part);
size_t extras_size(void);
