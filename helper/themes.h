#pragma once
#include "extras.h"

#define SETTINGS "EasyUI.cfg"
/* Where the interface looks for its screens, and where our own part of them lies. The interface does not know the second. */
#define OWN_SCREENS "ownScreens"

enum { MOST_THEMES = 64, TILES = 6, MAKERS_BUTTONS = 3, LONGEST_PATH = 512 };
enum { NO_GROUP = -1, OLD_SCHOOL, MODERN, DIGITAL, VEHICLES, FANTASY, GROUPS, RANDOM = GROUPS, PAGES };

struct theme {
    char settings[LONGEST_PATH], picture[LONGEST_PATH];
    int group;
    bool in_use, at_random;
};

/* A tile leads to a look, or without one to the page of a group or of RANDOM. */
struct entry {
    const struct theme *theme;
    int group;
};

/* The sidebar's button THEME puts a tile for each look in the place of the sidebar's own buttons.
 * First come the groups, RANDOM and the looks without a group. If they do not all fit, the last tile turns to the next page.
 * On the last page of a group and of RANDOM it leads back. */
struct theme_picker {
    void *button, *makers[MAKERS_BUTTONS], *tiles[TILES];
    struct theme themes[MOST_THEMES];
    struct entry listed[PAGES + MOST_THEMES];
    char screens[LONGEST_PATH];
    int count, listed_count, group, page;
    bool offered, open;
};

bool read_setting(const char *settings, const char *name, char *value, size_t size);
/* Finds the looks in the folder looks, by name, whose screens bring a picture for their tile. */
int find_themes(const char *folder, struct theme *themes);
bool asks_for_random(const char *screens);
/* Finds the screens of a look with dials of its own, each once before any comes back, and only in the group the settings name. The file last keeps the seed and the looks shown, the last one at the end,
 * because right after a start the display has no clock and may give the same chance each time. */
bool pick_at_random(const char *folder, const char *last, uint32_t chance, char *screens, size_t size);
void find_theme_picker(struct theme_picker *picker, const struct maker *maker, void *sidebar, const char *folder);
/* Switching blanks the screen for some seconds, so the button is grey and does nothing while the car is in gear. */
void show_theme_picker(struct theme_picker *picker, const struct maker *maker, const uint8_t *car, bool sidebar_is_open);
/* Answers whether the button was one of ours, and in chosen the settings of another look if its tile was pressed. */
bool press_theme_picker(struct theme_picker *picker, const struct maker *maker, const void *button, const char **chosen);
