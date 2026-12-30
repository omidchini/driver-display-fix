#pragma once
#include "extras.h"

#define SETTINGS "EasyUI.cfg"
/* Where the interface looks for its screens, and where our own part of them lies. The interface does not know the second. */
#define OWN_SCREENS "ownScreens"

enum { MOST_THEMES = 24, TILES = 6, MAKERS_BUTTONS = 3, LONGEST_PATH = 512 };

struct theme {
    char settings[LONGEST_PATH], picture[LONGEST_PATH];
    bool in_use;
};

/* The sidebar's button THEME puts a tile for each look in the place of the sidebar's own buttons.
 * If there are more looks than tiles, the last tile turns to the next page. */
struct theme_picker {
    void *button, *makers[MAKERS_BUTTONS], *tiles[TILES];
    struct theme themes[MOST_THEMES];
    char more[LONGEST_PATH];
    int count, page;
    bool offered, open;
};

bool read_setting(const char *settings, const char *name, char *value, size_t size);
/* Finds the looks in the folder looks, by name, whose screens bring a picture for their tile. */
int find_themes(const char *folder, struct theme *themes);
bool asks_for_random(const char *screens);
/* Finds the screens of a look with dials of its own, never the same twice in a row. The file last keeps the seed and the look shown,
 * because right after a start the display has no clock and may give the same chance each time. */
bool pick_at_random(const char *folder, const char *last, uint32_t chance, char *screens, size_t size);
void find_theme_picker(struct theme_picker *picker, const struct maker *maker, void *sidebar, const char *folder);
/* Switching blanks the screen for some seconds, so there is no choice while the car is in gear. */
void show_theme_picker(struct theme_picker *picker, const struct maker *maker, const uint8_t *car, bool sidebar_is_open);
/* Answers whether the button was one of ours, and in chosen the settings of another look if its tile was pressed. */
bool press_theme_picker(struct theme_picker *picker, const struct maker *maker, const void *button, const char **chosen);
