#include "phone_window.h"
#include <stddef.h>
#include <stdio.h>

enum { SCREEN_WIDTH = 1600, SCREEN_HEIGHT = 600, LEAST_WIDTH = 320, LEAST_HEIGHT = 192 };
/* From this size on, the program for the phone asks for a picture 1280 points wide, below it for one of 800. */
enum { LARGE_WIDTH = 1000, LARGE_HEIGHT = 600, LARGE_PICTURE = 1280, SMALL_PICTURE = 800 };
/* The maker's window is 1024 points wide, shows a large picture and counts as 68 millimetres. */
enum { POINTS_FOR_A_MILLIMETRE = 12 };

_Static_assert(offsetof(struct phone_link, width) == 4 && offsetof(struct phone_link, left) == 0x28, "the maker's order");

bool read_phone_window(const char *text, struct phone_window *window) {
    int left, top, width, height;
    if (sscanf(text, "%4d %4d %4d %4d", &left, &top, &width, &height) != 4) return false;
    if (left < 0 || top < 0 || width < LEAST_WIDTH || height < LEAST_HEIGHT || left + width > SCREEN_WIDTH || top + height > SCREEN_HEIGHT) return false;
    *window = (struct phone_window){(uint16_t)left, (uint16_t)top, (uint16_t)width, (uint16_t)height};
    return true;
}

static uint16_t divided(uint32_t value, uint32_t by) { return (uint16_t)((value + by / 2) / by); }

void place_phone_link(struct phone_link *link, const struct phone_window *window) {
    uint32_t picture = window->width >= LARGE_WIDTH && window->height >= LARGE_HEIGHT ? LARGE_PICTURE : SMALL_PICTURE;
    uint32_t points = POINTS_FOR_A_MILLIMETRE * picture;
    link->left = window->left;
    link->top = window->top;
    link->width = window->width;
    link->height = window->height;
    link->millimetres_wide = divided((uint32_t)window->width * window->width, points);
    link->millimetres_high = divided((uint32_t)window->width * window->height, points);
}
