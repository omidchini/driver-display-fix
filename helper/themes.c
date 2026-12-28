#include "themes.h"
#include <dirent.h>
#include <stdio.h>
#include <string.h>
#include <unistd.h>

#define LOOKS "looks"
#define ENDING ".cfg"
#define SCREENS "\"resPath\""

enum { THEME_BUTTON = 20003 };
enum { LONGEST_PATH = 512, LONGEST_SETTINGS = 4096 };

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

static bool comes_first(const char *name, const char *best) { return !*best || strcmp(name, best) < 0; }

bool next_theme(const char *folder, char *settings, size_t size) {
    char path[LONGEST_PATH], in_use[LONGEST_PATH] = "", screens[LONGEST_PATH], current[LONGEST_PATH] = "";
    char names[64][64];
    size_t count = 0;
    snprintf(path, sizeof path, "%s/" SETTINGS, folder);
    read_screens_folder(path, in_use, sizeof in_use);
    snprintf(path, sizeof path, "%s/" LOOKS, folder);
    DIR *looks = opendir(path);
    if (!looks) return false;
    for (struct dirent *entry; count < sizeof names / sizeof *names && (entry = readdir(looks));) {
        if (!names_settings(entry->d_name) || strlen(entry->d_name) >= sizeof *names) continue;
        snprintf(path, sizeof path, "%s/" LOOKS "/%s", folder, entry->d_name);
        if (!read_screens_folder(path, screens, sizeof screens) || access(screens, F_OK)) continue;
        if (!strcmp(screens, in_use)) snprintf(current, sizeof current, "%s", entry->d_name);
        else strcpy(names[count++], entry->d_name);
    }
    closedir(looks);
    const char *first = "", *after = "";
    for (size_t i = 0; i < count; i++) {
        if (comes_first(names[i], first)) first = names[i];
        if (strcmp(names[i], current) > 0 && comes_first(names[i], after)) after = names[i];
    }
    const char *next = *after ? after : first;
    return *next && snprintf(settings, size, "%s/" LOOKS "/%s", folder, next) < (int)size;
}

static void set_shown(struct theme_button *button, const struct maker *maker, bool shown) {
    if (!button->part || button->shown == shown) return;
    button->shown = shown;
    maker->set_visible(button->part, shown);
}

void find_theme_button(struct theme_button *button, const struct maker *maker, void *sidebar, bool any_other_theme) {
    button->part = any_other_theme ? maker->find_part(sidebar, THEME_BUTTON) : NULL;
    button->shown = false;
    set_shown(button, maker, true);
}

void show_theme_button(struct theme_button *button, const struct maker *maker, const uint8_t *car) {
    set_shown(button, maker, !in_gear(car));
}
