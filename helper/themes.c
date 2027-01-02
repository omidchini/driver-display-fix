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
#define MORE "more"
#define BACK "back"
#define ALL "all"
#define GROUP "group"
#define AT_RANDOM "/random/"
#define DIALS "daymode.changes"

enum { NOT_SHOWN = -1, THEME_BUTTON = 20003, FIRST_TILE = 20011, TILE_THAT_TURNS = TILES - 1, LONGEST_SETTINGS = 4096, LONGEST_NAME = 64, MOST_FILES = 64 };
enum { FULL_STRENGTH = 255, GREY = 90 };
static const int MAKERS_OWN[MAKERS_BUTTONS] = {20001, 20002, 20004};
static const char *const PAGE_NAMES[PAGES] = {"old-school", "modern", "digital", "vehicles", "fantasy", "random"};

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

static int group_of(const char *settings) {
    char name[LONGEST_NAME];
    if (!read_setting(settings, GROUP, name, sizeof name)) return NO_GROUP;
    for (int group = 0; group < GROUPS; group++)
        if (!strcmp(name, PAGE_NAMES[group])) return group;
    return NO_GROUP;
}

bool asks_for_random(const char *screens) { return ends_with(screens, AT_RANDOM); }

static bool find_theme(struct theme *theme, const char *folder, const char *name, const char *screens_in_use, int group_in_use) {
    char screens[LONGEST_PATH];
    if (snprintf(theme->settings, sizeof theme->settings, "%s/%s", folder, name) >= (int)sizeof theme->settings) return false;
    if (!read_setting(theme->settings, OWN_SCREENS, screens, sizeof screens)) return false;
    theme->group = group_of(theme->settings);
    theme->at_random = asks_for_random(screens);
    theme->in_use = !strcmp(screens, screens_in_use) && (!theme->at_random || theme->group == group_in_use);
    int length = snprintf(theme->picture, sizeof theme->picture, "%s%s", screens, theme->in_use ? TILE_IN_USE : TILE);
    return length < (int)sizeof theme->picture && !access(theme->picture, F_OK);
}

/* Answers the group in use. */
static int find_screens_in_use(const char *folder, char *screens, size_t size) {
    char path[LONGEST_PATH];
    snprintf(path, sizeof path, "%s/" SETTINGS, folder);
    if (!read_setting(path, OWN_SCREENS, screens, size)) *screens = 0;
    return group_of(path);
}

int find_themes(const char *folder, struct theme *themes) {
    char path[LONGEST_PATH], in_use[LONGEST_PATH], names[MOST_FILES][LONGEST_NAME];
    int found = 0, group_in_use = find_screens_in_use(folder, in_use, sizeof in_use);
    snprintf(path, sizeof path, "%s/" LOOKS, folder);
    size_t count = names_of_settings(path, names);
    for (size_t i = 0; i < count && found < MOST_THEMES; i++) found += find_theme(&themes[found], path, names[i], in_use, group_in_use);
    return found;
}

static bool find_dials(const struct theme *theme, char *screens) {
    char dials[LONGEST_PATH + sizeof DIALS];
    if (!read_setting(theme->settings, OWN_SCREENS, screens, LONGEST_PATH)) return false;
    snprintf(dials, sizeof dials, "%s" DIALS, screens);
    return !access(dials, F_OK);
}

static uint32_t next_seed(uint32_t seed, uint32_t chance) { return (seed ^ chance) * 1664525 + 1013904223; }

/* The looks with dials of their own. Each is shown once before any of them comes back. */
struct round {
    char dials[MOST_THEMES][LONGEST_PATH];
    bool takes_part[MOST_THEMES], shown[MOST_THEMES];
    int count, last;
};

static void find_round(struct round *round, const char *folder) {
    static struct theme themes[MOST_THEMES];
    char now[LONGEST_PATH];
    int group = find_screens_in_use(folder, now, sizeof now);
    memset(round, 0, sizeof *round);
    round->last = NOT_SHOWN;
    for (int i = 0, found = find_themes(folder, themes); i < found; i++) {
        if (!find_dials(&themes[i], round->dials[round->count])) continue;
        round->takes_part[round->count++] = group == NO_GROUP || themes[i].group == group;
    }
}

static unsigned read_shown(struct round *round, const char *last) {
    unsigned seed = 0;
    char dials[LONGEST_PATH];
    FILE *file = fopen(last, "r");
    if (!file) return seed;
    fscanf(file, "%u", &seed);
    while (fscanf(file, "%511s", dials) == 1) {
        round->last = NOT_SHOWN;
        for (int i = 0; i < round->count; i++)
            if (!strcmp(round->dials[i], dials)) round->shown[round->last = i] = true;
    }
    fclose(file);
    return seed;
}

static void write_shown(const struct round *round, const char *last, unsigned seed) {
    FILE *file = fopen(last, "w");
    if (!file) return;
    fprintf(file, "%u\n", seed);
    for (int i = 0; i < round->count; i++)
        if (round->shown[i] && i != round->last) fprintf(file, "%s\n", round->dials[i]);
    fprintf(file, "%s\n", round->dials[round->last]);
    fclose(file);
}

static int find_open(const struct round *round, int *open) {
    int count = 0;
    for (int i = 0; i < round->count; i++)
        if (round->takes_part[i] && !round->shown[i]) open[count++] = i;
    return count;
}

bool pick_at_random(const char *folder, const char *last, uint32_t chance, char *screens, size_t size) {
    static struct round round;
    int open[MOST_THEMES];
    find_round(&round, folder);
    unsigned seed = next_seed(read_shown(&round, last), chance);
    int count = find_open(&round, open);
    if (!count) {
        for (int i = 0; i < round.count; i++) round.shown[i] &= !round.takes_part[i] || i == round.last;
        count = find_open(&round, open);
        if (round.last != NOT_SHOWN && round.takes_part[round.last]) {
            round.shown[round.last] = false;
            if (!count) open[count++] = round.last;
        }
    }
    if (!count) return false;
    round.last = open[(seed >> 16) % (uint32_t)count];
    round.shown[round.last] = true;
    if (snprintf(screens, size, "%s", round.dials[round.last]) >= (int)size) return false;
    write_shown(&round, last, seed);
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

static bool inside_a_group(const struct theme_picker *picker) { return picker->group != NO_GROUP; }

/* A group always needs a tile that leads out of it. */
static bool last_tile_leads_on(const struct theme_picker *picker) { return inside_a_group(picker) || picker->listed_count > TILES; }

static int entries_on_a_page(const struct theme_picker *picker) { return last_tile_leads_on(picker) ? TILE_THAT_TURNS : TILES; }

static int first_on_the_page(const struct theme_picker *picker) { return picker->page * entries_on_a_page(picker); }

static bool on_the_last_page(const struct theme_picker *picker) { return first_on_the_page(picker) + entries_on_a_page(picker) >= picker->listed_count; }

static int shown_on_the_page(const struct theme_picker *picker) {
    return on_the_last_page(picker) ? picker->listed_count - first_on_the_page(picker) : entries_on_a_page(picker);
}

static bool stands_on(const struct theme *theme, int page) { return theme->at_random ? page == RANDOM : theme->group == page; }

static bool holds(const struct theme_picker *picker, int page, bool in_use) {
    for (int i = 0; i < picker->count; i++)
        if (stands_on(&picker->themes[i], page) && (!in_use || picker->themes[i].in_use)) return true;
    return false;
}

static void show_leading_tile(const struct theme_picker *picker, const struct maker *maker, void *tile, const char *name, bool in_use) {
    char picture[LONGEST_PATH + LONGEST_NAME];
    snprintf(picture, sizeof picture, "%s%s%s.png", picker->screens, name, in_use ? "_in_use" : "");
    maker->set_picture(tile, picture);
}

static void show_entry(const struct theme_picker *picker, const struct maker *maker, void *tile, const struct entry *entry) {
    const struct theme *theme = entry->theme;
    if (!theme) show_leading_tile(picker, maker, tile, PAGE_NAMES[entry->group], holds(picker, entry->group, true));
    else if (theme->at_random) show_leading_tile(picker, maker, tile, theme->group == NO_GROUP ? ALL : PAGE_NAMES[theme->group], theme->in_use);
    else maker->set_picture(tile, theme->picture);
}

static void show_page(const struct theme_picker *picker, const struct maker *maker) {
    int shown = shown_on_the_page(picker);
    for (int i = 0; i < shown; i++) show_entry(picker, maker, picker->tiles[i], &picker->listed[first_on_the_page(picker) + i]);
    bool leads_on = last_tile_leads_on(picker);
    if (leads_on) show_leading_tile(picker, maker, picker->tiles[TILE_THAT_TURNS], inside_a_group(picker) && on_the_last_page(picker) ? BACK : MORE, false);
    for (int i = 0; i < TILES; i++) maker->set_visible(picker->tiles[i], i < shown || (leads_on && i == TILE_THAT_TURNS));
}

static void list_entry(struct theme_picker *picker, const struct theme *theme, int group) { picker->listed[picker->listed_count++] = (struct entry){theme, group}; }

static void list_looks(struct theme_picker *picker, int group) {
    for (int i = 0; i < picker->count; i++)
        if (stands_on(&picker->themes[i], picker->group) && picker->themes[i].group == group) list_entry(picker, &picker->themes[i], group);
}

/* First from all looks, then from each group that has any. */
static void list_random(struct theme_picker *picker) {
    for (int group = NO_GROUP; group < GROUPS; group++)
        if (group == NO_GROUP || holds(picker, group, false)) list_looks(picker, group);
}

static void open_group(struct theme_picker *picker, const struct maker *maker, int group) {
    picker->group = group;
    picker->page = picker->listed_count = 0;
    for (int page = 0; group == NO_GROUP && page < PAGES; page++)
        if (holds(picker, page, false)) list_entry(picker, NULL, page);
    if (group == RANDOM) list_random(picker);
    else list_looks(picker, group);
    show_page(picker, maker);
}

static void lead_on(struct theme_picker *picker, const struct maker *maker) {
    if (!on_the_last_page(picker)) picker->page++;
    else if (inside_a_group(picker)) return open_group(picker, maker, NO_GROUP);
    else picker->page = 0;
    show_page(picker, maker);
}

static void open_picker(struct theme_picker *picker, const struct maker *maker, bool open) {
    if (picker->open == open) return;
    picker->open = open;
    for (int i = 0; i < MAKERS_BUTTONS; i++) show_if_there(maker, picker->makers[i], !open);
    if (open) open_group(picker, maker, NO_GROUP);
    for (int i = 0; !open && i < TILES; i++) maker->set_visible(picker->tiles[i], false);
    show_if_there(maker, picker->button, !open);
}

void find_theme_picker(struct theme_picker *picker, const struct maker *maker, void *sidebar, const char *folder) {
    memset(picker, 0, sizeof *picker);
    picker->count = find_themes(folder, picker->themes);
    for (int i = 0; i < MAKERS_BUTTONS; i++) picker->makers[i] = maker->find_part(sidebar, MAKERS_OWN[i]);
    find_screens_in_use(folder, picker->screens, sizeof picker->screens);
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
    maker->set_alpha(picker->button, offered ? FULL_STRENGTH : GREY);
}

bool press_theme_picker(struct theme_picker *picker, const struct maker *maker, const void *button, const char **chosen) {
    *chosen = NULL;
    if (!picker->button) return false;
    if (button == picker->button) {
        if (picker->offered) open_picker(picker, maker, true);
        return true;
    }
    for (int i = 0; i < shown_on_the_page(picker); i++) {
        if (button != picker->tiles[i]) continue;
        const struct entry *entry = &picker->listed[first_on_the_page(picker) + i];
        const struct theme *theme = entry->theme;
        if (!theme) {
            open_group(picker, maker, entry->group);
            return true;
        }
        open_picker(picker, maker, false);
        if (!theme->in_use) *chosen = theme->settings;
        return true;
    }
    if (!last_tile_leads_on(picker) || button != picker->tiles[TILE_THAT_TURNS]) return false;
    lead_on(picker, maker);
    return true;
}
