#pragma once
#include <stdbool.h>
#include <stdint.h>

enum { BRIGHTNESS, CONTRAST, HUE, SATURATION, COLOUR_NUMBERS };

bool read_colour_numbers(const char *text, uint32_t numbers[COLOUR_NUMBERS]);
