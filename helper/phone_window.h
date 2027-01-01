#pragma once
#include <stdbool.h>
#include <stdint.h>

/* The name of the window in the settings of a look. Without it, the maker's stays. */
#define PHONE_WINDOW "phoneWindow"

/* Where the phone's picture stands on the screen, in points. */
struct phone_window {
    uint16_t left, top, width, height;
};

/* What the interface tells the program for the phone when it starts it. Touches follow the same numbers.
 * From the size in millimetres the phone works out how large its writing has to be. */
struct phone_link {
    uint32_t other;
    uint16_t width, height, millimetres_wide, millimetres_high;
    uint32_t more[7];
    uint16_t left, top;
};

/* Reads "left top width height". The answer is false if the window does not fit on the screen. */
bool read_phone_window(const char *text, struct phone_window *window);
/* The writing stays as large on the screen as the maker has it. */
void place_phone_link(struct phone_link *link, const struct phone_window *window);
