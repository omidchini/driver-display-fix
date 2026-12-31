/* Shows the panel's colour settings and changes them until the display restarts.
 *
 * colours [<brightness> <contrast> <hue> <saturation> [<table>]]   each from 0 to 100, the table 3 or 4
 * colours start <file>                                             takes the numbers from a file while the interface starts
 */
#include "colour_numbers.h"
#include <dlfcn.h>
#include <stdio.h>
#include <string.h>
#include <unistd.h>

enum { DISPLAY = 0, SECONDS_THE_INTERFACE_STARTS = 15 };

struct colours {
    uint32_t table, levels[LEVELS], sharpness;
};

static int (*get)(int, struct colours *);
static int (*set)(int, const struct colours *);

static bool reach_the_chip(void) {
    dlopen("libmi_sys.so", RTLD_LAZY | RTLD_GLOBAL);
    void *chip = dlopen("libmi_disp.so", RTLD_LAZY);
    if (!chip) return false;
    get = (int (*)(int, struct colours *))dlsym(chip, "MI_DISP_GetLcdParam");
    set = (int (*)(int, const struct colours *))dlsym(chip, "MI_DISP_SetLcdParam");
    return get && set;
}

static bool show(void) {
    struct colours now = {0};
    if (get(DISPLAY, &now)) return false;
    printf("brightness %u, contrast %u, hue %u, saturation %u, table %u\n", now.levels[BRIGHTNESS], now.levels[CONTRAST],
           now.levels[HUE], now.levels[SATURATION], now.table);
    return true;
}

static bool change(const uint32_t wanted[COLOUR_NUMBERS]) {
    struct colours now = {0};
    if (get(DISPLAY, &now)) return false;
    struct colours then = now;
    memcpy(then.levels, wanted, sizeof then.levels);
    if (wanted[TABLE] != KEEP_THE_TABLE) then.table = wanted[TABLE];
    return !memcmp(&now, &then, sizeof now) || !set(DISPLAY, &then);
}

static bool read_file(const char *path, uint32_t numbers[COLOUR_NUMBERS]) {
    char text[64] = "";
    FILE *file = fopen(path, "r");
    if (!file) return false;
    text[fread(text, 1, sizeof text - 1, file)] = 0;
    fclose(file);
    return read_colour_numbers(text, numbers);
}

int main(int argc, char **argv) {
    uint32_t wanted[COLOUR_NUMBERS];
    char text[64] = "";
    bool starting = argc == 3 && !strcmp(argv[1], "start");
    for (int i = 1; i < argc && !starting; i++) {
        strncat(text, argv[i], sizeof text - strlen(text) - 1);
        strncat(text, " ", sizeof text - strlen(text) - 1);
    }
    if (starting ? !read_file(argv[2], wanted) : argc > 1 && !read_colour_numbers(text, wanted)) {
        printf("four numbers from 0 to 100 are needed, and 3 or 4 for the table if it shall change\n");
        return 2;
    }
    if (starting) sleep(1);
    if (!reach_the_chip()) {
        printf("cannot reach the chip: %s\n", dlerror());
        return 1;
    }
    if (starting) {
        for (int second = 0; second < SECONDS_THE_INTERFACE_STARTS; second++) {
            change(wanted);
            sleep(1);
        }
        return 0;
    }
    if (argc > 1 && !change(wanted)) {
        printf("cannot change the colours\n");
        return 1;
    }
    return !show();
}
