#pragma once
#include "wheels.h"

struct extras {
    void *trip, *time, *temperature;
    void *power, *charging, *road, *horizon;
    struct wheels odometer, trip_counter, range_counter, clock, speed, battery, outside, speed_limit, power_counter;
    void *makers_limit_sign, *limit_window;
    int limit;
    void *door_car, *doors[6];
    struct needle {
        void *part;
        double angle;
    } speed_needle, power_needle, battery_needle, temperature_needle;
    struct place power_rail, charging_rail;
    int power_width, charging_width;
    double road_share, doors_share;
    int minutes;
    double last_seconds, texts_seconds;
    bool running;
    _Alignas(8) uint8_t values[128];
};

enum { CAR_SIZE = 0x60 };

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
