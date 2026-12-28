#pragma once
#include "extras.h"

#define SETTINGS "EasyUI.cfg"

enum { MOST_THEMES = 6, MAKERS_BUTTONS = 3, LONGEST_PATH = 512 };

struct theme {
    char settings[LONGEST_PATH], picture[LONGEST_PATH];
    bool in_use;
};

/* The sidebar's button THEME puts a tile for each look in the place of the sidebar's own buttons. */
struct theme_picker {
    void *button, *makers[MAKERS_BUTTONS], *tiles[MOST_THEMES];
    struct theme themes[MOST_THEMES];
    int count;
    bool offered, open;
};

/* Finds the looks in the folder looks, by name, whose screens bring a picture for their tile. */
int find_themes(const char *folder, struct theme *themes);
void find_theme_picker(struct theme_picker *picker, const struct maker *maker, void *sidebar, const char *folder);
/* Switching blanks the screen for some seconds, so there is no choice while the car is in gear. */
void show_theme_picker(struct theme_picker *picker, const struct maker *maker, const uint8_t *car, bool sidebar_is_open);
/* Answers whether the button was one of ours, and in chosen the settings of another look if its tile was pressed. */
bool press_theme_picker(struct theme_picker *picker, const struct maker *maker, const void *button, const char **chosen);
