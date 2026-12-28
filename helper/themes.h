#pragma once
#include "extras.h"

#define SETTINGS "EasyUI.cfg"

struct theme_button {
    void *part;
    bool shown;
};

/* Finds the settings of the look after the one in use, among those in the folder looks whose screens are there. */
bool next_theme(const char *folder, char *settings, size_t size);
void find_theme_button(struct theme_button *button, const struct maker *maker, void *sidebar, bool any_other_theme);
/* Switching blanks the screen for some seconds, so the button is there only while the car is not in gear. */
void show_theme_button(struct theme_button *button, const struct maker *maker, const uint8_t *car);
