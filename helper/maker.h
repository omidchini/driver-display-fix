/* What the helper uses of the maker's interface. */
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
    bool (*is_visible)(const void *part);
    void (*set_picture)(void *part, const char *path);
};
