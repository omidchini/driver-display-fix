#include "themes.h"
#include <dirent.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

#define LOOKS "looks"
#define ENDING ".cfg"
#define TILE "theme.png"
#define TILE_IN_USE "theme_in_use.png"
#define TILE_FOR_MORE "more.png"
#define AT_RANDOM "/random/"
#define DIALS "daymode.changes"

enum { THEME_BUTTON = 20003, FIRST_TILE = 20011, TILE_THAT_TURNS = TILES - 1, LONGEST_SETTINGS = 4096, LONGEST_NAME = 64, MOST_FILES = 64 };
static const int MAKERS_OWN[MAKERS_BUTTONS] = {20001, 20002, 20004};

bool read_setting(const char *settings, const char *name, char *value, size_t size) {
    char text[LONGEST_SETTINGS], quoted[LONGEST_NAME];
    FILE *file = fopen(settings, "r");
    if (!file) return false;
    text[fread(text, 1, sizeof text - 1, file)] = 0;
    fclose(file);
    snprintf(quoted, sizeof quoted, "\"%s\"", name);
    const char *found = strstr(text, quoted);
    const char *start = found ? strchr(found + strlen(quoted), '"') : NULL;
    const char *end = start ? strchr(start + 1, '"') : NULL;
    return end && snprintf(value, size, "%.*s", (int)(end - start - 1), start + 1) < (int)size;
}

static bool ends_with(const char *text, const char *ending) {
    size_t length = strlen(text), expected = strlen(ending);
    return length >= expected && !strcmp(text + length - expected, ending);
}

static bool names_settings(const char *file) {
    return *file != '.' && strlen(file) > strlen(ENDING) && ends_with(file, ENDING);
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
    if (!read_setting(theme->settings, OWN_SCREENS, screens, sizeof screens)) return false;
    theme->in_use = !strcmp(screens, screens_in_use);
    int length = snprintf(theme->picture, sizeof theme->picture, "%s%s", screens, theme->in_use ? TILE_IN_USE : TILE);
    return length < (int)sizeof theme->picture && !access(theme->picture, F_OK);
}

static void find_screens_in_use(const char *folder, char *screens, size_t size) {
    char path[LONGEST_PATH];
    snprintf(path, sizeof path, "%s/" SETTINGS, folder);
    if (!read_setting(path, OWN_SCREENS, screens, size)) *screens = 0;
}

int find_themes(const char *folder, struct theme *themes) {
    char path[LONGEST_PATH], in_use[LONGEST_PATH], names[MOST_FILES][LONGEST_NAME];
    int found = 0;
    find_screens_in_use(folder, in_use, sizeof in_use);
    snprintf(path, sizeof path, "%s/" LOOKS, folder);
    size_t count = names_of_settings(path, names);
    for (size_t i = 0; i < count && found < MOST_THEMES; i++) found += find_theme(&themes[found], path, names[i], in_use);
    return found;
}

bool asks_for_random(const char *screens) { return ends_with(screens, AT_RANDOM); }

static bool find_dials(const struct theme *theme, char *screens) {
    char dials[LONGEST_PATH + sizeof DIALS];
    if (!read_setting(theme->settings, OWN_SCREENS, screens, LONGEST_PATH)) return false;
    snprintf(dials, sizeof dials, "%s" DIALS, screens);
    return !access(dials, F_OK);
}

static uint32_t next_seed(uint32_t seed, uint32_t chance) { return (seed ^ chance) * 1664525 + 1013904223; }

bool pick_at_random(const char *folder, const char *last, uint32_t chance, char *screens, size_t size) {
    static struct theme themes[MOST_THEMES];
    char dials[MOST_THEMES][LONGEST_PATH], shown[LONGEST_PATH] = "";
    unsigned seed = 0;
    int count = 0, before = -1;
    FILE *file = fopen(last, "r");
    if (file) {
        fscanf(file, "%u %511s", &seed, shown);
        fclose(file);
    }
    for (int i = 0, found = find_themes(folder, themes); i < found; i++) {
        if (!find_dials(&themes[i], dials[count])) continue;
        if (!strcmp(dials[count], shown)) before = count;
        count++;
    }
    if (!count) return false;
    seed = next_seed(seed, chance);
    bool repeats = before >= 0 && count > 1;
    int picked = (int)((seed >> 16) % (uint32_t)(count - repeats));
    if (repeats && picked >= before) picked++;
    if (snprintf(screens, size, "%s", dials[picked]) >= (int)size) return false;
    if ((file = fopen(last, "w"))) {
        fprintf(file, "%u %s\n", seed, screens);
        fclose(file);
    }
    return true;
}

static bool any_other(const struct theme_picker *picker) {
    for (int i = 0; i < picker->count; i++)
        if (!picker->themes[i].in_use) return true;
    return false;
}

static void show_if_there(const struct maker *maker, void *part, bool visible) {
    if (part) maker->set_visible(part, visible);
}

static bool has_more(const struct theme_picker *picker) { return picker->count > TILES; }

static int looks_on_a_page(const struct theme_picker *picker) { return has_more(picker) ? TILE_THAT_TURNS : TILES; }

static int first_on_the_page(const struct theme_picker *picker) { return picker->page * looks_on_a_page(picker); }

static int shown_on_the_page(const struct theme_picker *picker) {
    int left = picker->count - first_on_the_page(picker), most = looks_on_a_page(picker);
    return left < most ? left : most;
}

static void show_page(struct theme_picker *picker, const struct maker *maker) {
    int shown = shown_on_the_page(picker);
    for (int i = 0; i < shown; i++) maker->set_picture(picker->tiles[i], picker->themes[first_on_the_page(picker) + i].picture);
    if (has_more(picker)) maker->set_picture(picker->tiles[TILE_THAT_TURNS], picker->more);
    for (int i = 0; i < TILES; i++) maker->set_visible(picker->tiles[i], i < shown || (has_more(picker) && i == TILE_THAT_TURNS));
}

static void turn_page(struct theme_picker *picker, const struct maker *maker) {
    picker->page++;
    if (first_on_the_page(picker) >= picker->count) picker->page = 0;
    show_page(picker, maker);
}

static void open_picker(struct theme_picker *picker, const struct maker *maker, bool open) {
    if (picker->open == open) return;
    picker->open = open;
    for (int i = 0; i < MAKERS_BUTTONS; i++) show_if_there(maker, picker->makers[i], !open);
    picker->page = 0;
    if (open) show_page(picker, maker);
    for (int i = 0; !open && i < TILES; i++) maker->set_visible(picker->tiles[i], false);
    show_if_there(maker, picker->button, picker->offered && !open);
}

void find_theme_picker(struct theme_picker *picker, const struct maker *maker, void *sidebar, const char *folder) {
    memset(picker, 0, sizeof *picker);
    picker->count = find_themes(folder, picker->themes);
    for (int i = 0; i < MAKERS_BUTTONS; i++) picker->makers[i] = maker->find_part(sidebar, MAKERS_OWN[i]);
    char screens[LONGEST_PATH];
    find_screens_in_use(folder, screens, sizeof screens);
    if (snprintf(picker->more, sizeof picker->more, "%s" TILE_FOR_MORE, screens) >= (int)sizeof picker->more) return;
    for (int i = 0; i < TILES; i++)
        if (!(picker->tiles[i] = maker->find_part(sidebar, FIRST_TILE + i))) return;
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
    for (int i = 0; i < shown_on_the_page(picker); i++) {
        if (button != picker->tiles[i]) continue;
        const struct theme *theme = &picker->themes[first_on_the_page(picker) + i];
        open_picker(picker, maker, false);
        if (!theme->in_use) *chosen = theme->settings;
        return true;
    }
    if (!has_more(picker) || button != picker->tiles[TILE_THAT_TURNS]) return false;
    turn_page(picker, maker);
    return true;
}
