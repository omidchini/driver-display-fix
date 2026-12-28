#include "colour_numbers.h"
#include <ctype.h>
#include <stdlib.h>

enum { HIGHEST = 100 };

bool read_colour_numbers(const char *text, uint32_t numbers[COLOUR_NUMBERS]) {
    for (int i = 0; i < COLOUR_NUMBERS; i++) {
        char *end;
        long number = strtol(text, &end, 10);
        if (end == text || number < 0 || number > HIGHEST) return false;
        numbers[i] = (uint32_t)number;
        text = end;
    }
    while (isspace((unsigned char)*text)) text++;
    return !*text;
}
