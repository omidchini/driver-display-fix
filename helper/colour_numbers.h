#pragma once
#include <stdbool.h>
#include <stdint.h>

enum { BRIGHTNESS, CONTRAST, HUE, SATURATION, LEVELS, TABLE = LEVELS, COLOUR_NUMBERS };
enum { KEEP_THE_TABLE = 0, OLDER_TABLE = 3, NEWER_TABLE = 4 };

bool read_colour_numbers(const char *text, uint32_t numbers[COLOUR_NUMBERS]);
