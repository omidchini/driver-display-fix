#pragma once
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

struct place {
    int left, top, width, height;
};

/* A std::string as the maker's compiler lays it out. */
struct maker_string {
    const char *text;
    size_t size;
    union {
        char short_text[16];
        size_t room;
    };
};

struct maker {
    void *(*find_part)(void *screen, int id);
    void (*set_visible)(void *part, bool visible);
    void (*set_alpha)(void *part, uint8_t alpha);
    void (*set_place)(void *part, const struct place *place);
    const struct place *(*get_place)(const void *part);
    void (*prepare_values)(void *values);
    void (*show_distance)(void *values, struct maker_string *which, void *part);
    void (*show_temperature)(void *values, void *part);
    void (*show_time)(void *values, void *part);
    /* In degrees from where the needle rests. */
    void (*turn_needle)(void *part, float angle);
    void (*set_text)(void *part, const char *text);
    const struct maker_string *(*get_text)(const void *part);
};

struct extras {
    void *trip, *time, *temperature;
    void *power, *charging, *road, *horizon;
    void *trip_counter, *range_counter;
    void *door_car, *doors[6];
    void *speed_needle, *power_needle, *battery_needle, *temperature_needle;
    struct place power_rail, charging_rail;
    int power_width, charging_width;
    double road_share, doors_share;
    double last_seconds, texts_seconds;
    bool running;
    _Alignas(8) uint8_t values[128];
};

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
