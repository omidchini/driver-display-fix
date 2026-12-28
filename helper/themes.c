#include "themes.h"
#include <dirent.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

#define LOOKS "looks"
#define ENDING ".cfg"
#define SCREENS "\"resPath\""
#define TILE "theme.png"
#define TILE_IN_USE "theme_in_use.png"

enum { THEME_BUTTON = 20003, FIRST_TILE = 20011, LONGEST_SETTINGS = 4096, LONGEST_NAME = 64, MOST_FILES = 64 };
static const int MAKERS_OWN[MAKERS_BUTTONS] = {20001, 20002, 20004};

static bool read_screens_folder(const char *settings, char *screens, size_t size) {
    char text[LONGEST_SETTINGS];
    FILE *file = fopen(settings, "r");
    if (!file) return false;
    text[fread(text, 1, sizeof text - 1, file)] = 0;
    fclose(file);
    const char *name = strstr(text, SCREENS);
    const char *start = name ? strchr(name + strlen(SCREENS), '"') : NULL;
    const char *end = start ? strchr(start + 1, '"') : NULL;
    return end && snprintf(screens, size, "%.*s", (int)(end - start - 1), start + 1) < (int)size;
}

static bool names_settings(const char *file) {
    size_t length = strlen(file);
    return *file != '.' && length > strlen(ENDING) && !strcmp(file + length - strlen(ENDING), ENDING);
}

static int by_name(const void *one, const void *other) { return strcmp(one, other); }

static size_t names_of_settings(const char *folder, char names[MOST_FILES][LONGEST_NAME]) {
    size_t count = 0;
    DIR *looks = opendir(folder);
    if (!looks) return 0;
    for (struct dirent *entry; count < MOST_FILES && (entry = readdir(looks));)
        if (names_settings(entry->d_name) && strlen(entry->d_name) < LONGEST_NAME) strcpy(names[count++], entry->d_name);
    closedir(looks);
    qsort(names, count, sizeof *names, by_name);
    return count;
}

static bool find_theme(struct theme *theme, const char *folder, const char *name, const char *screens_in_use) {
    char screens[LONGEST_PATH];
    if (snprintf(theme->settings, sizeof theme->settings, "%s/%s", folder, name) >= (int)sizeof theme->settings) return false;
    if (!read_screens_folder(theme->settings, screens, sizeof screens)) return false;
    theme->in_use = !strcmp(screens, screens_in_use);
    int length = snprintf(theme->picture, sizeof theme->picture, "%s%s", screens, theme->in_use ? TILE_IN_USE : TILE);
    return length < (int)sizeof theme->picture && !access(theme->picture, F_OK);
}

int find_themes(const char *folder, struct theme *themes) {
    char path[LONGEST_PATH], in_use[LONGEST_PATH] = "", names[MOST_FILES][LONGEST_NAME];
    int found = 0;
    snprintf(path, sizeof path, "%s/" SETTINGS, folder);
    read_screens_folder(path, in_use, sizeof in_use);
    snprintf(path, sizeof path, "%s/" LOOKS, folder);
    size_t count = names_of_settings(path, names);
    for (size_t i = 0; i < count && found < MOST_THEMES; i++) found += find_theme(&themes[found], path, names[i], in_use);
    return found;
}

static bool any_other(const struct theme_picker *picker) {
    for (int i = 0; i < picker->count; i++)
        if (!picker->themes[i].in_use) return true;
    return false;
}

static void show_if_there(const struct maker *maker, void *part, bool visible) {
    if (part) maker->set_visible(part, visible);
}

static void open_picker(struct theme_picker *picker, const struct maker *maker, bool open) {
    if (picker->open == open) return;
    picker->open = open;
    for (int i = 0; i < MAKERS_BUTTONS; i++) show_if_there(maker, picker->makers[i], !open);
    for (int i = 0; i < picker->count; i++) show_if_there(maker, picker->tiles[i], open);
    show_if_there(maker, picker->button, picker->offered && !open);
}

void find_theme_picker(struct theme_picker *picker, const struct maker *maker, void *sidebar, const char *folder) {
    memset(picker, 0, sizeof *picker);
    picker->count = find_themes(folder, picker->themes);
    for (int i = 0; i < MAKERS_BUTTONS; i++) picker->makers[i] = maker->find_part(sidebar, MAKERS_OWN[i]);
    for (int i = 0; i < picker->count; i++) {
        picker->tiles[i] = maker->find_part(sidebar, FIRST_TILE + i);
        if (!picker->tiles[i]) return;
        maker->set_picture(picker->tiles[i], picker->themes[i].picture);
    }
    if (!any_other(picker) || !(picker->button = maker->find_part(sidebar, THEME_BUTTON))) return;
    picker->offered = true;
    maker->set_visible(picker->button, true);
}

void show_theme_picker(struct theme_picker *picker, const struct maker *maker, const uint8_t *car, bool sidebar_is_open) {
    if (!picker->button) return;
    bool offered = !in_gear(car);
    if (!offered || !sidebar_is_open) open_picker(picker, maker, false);
    if (picker->offered == offered) return;
    picker->offered = offered;
    maker->set_visible(picker->button, offered);
}

bool press_theme_picker(struct theme_picker *picker, const struct maker *maker, const void *button, const char **chosen) {
    *chosen = NULL;
    if (!picker->button) return false;
    if (button == picker->button) {
        open_picker(picker, maker, true);
        return true;
    }
    for (int i = 0; i < picker->count; i++) {
        if (button != picker->tiles[i]) continue;
        open_picker(picker, maker, false);
        if (!picker->themes[i].in_use) *chosen = picker->themes[i].settings;
        return true;
    }
    return false;
}
