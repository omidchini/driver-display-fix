#include "colour_numbers.h"
#include <ctype.h>
#include <stdlib.h>

enum { HIGHEST = 100 };

static bool read_number(const char **text, long lowest, long highest, uint32_t *number) {
    char *end;
    long read = strtol(*text, &end, 10);
    if (end == *text || read < lowest || read > highest) return false;
    *number = (uint32_t)read;
    *text = end;
    return true;
}

static bool nothing_left(const char *text) {
    while (isspace((unsigned char)*text)) text++;
    return !*text;
}

bool read_colour_numbers(const char *text, uint32_t numbers[COLOUR_NUMBERS]) {
    for (int i = 0; i < LEVELS; i++)
        if (!read_number(&text, 0, HIGHEST, &numbers[i])) return false;
    numbers[TABLE] = KEEP_THE_TABLE;
    return nothing_left(text) || (read_number(&text, OLDER_TABLE, NEWER_TABLE, &numbers[TABLE]) && nothing_left(text));
}
