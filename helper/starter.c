/* The display's interface loads this library in place of its own, and gets its own as a dependency.
 * Before the interface opens the chip's line, this puts the relay in between. If that fails, nothing changes.
 * It also stands in front of a few of the interface's functions, to fill the parts our own look adds to its screens,
 * loads the font of that look, lets the sidebar switch to another look, and sets the colours of the panel.
 */
#define _GNU_SOURCE
#include "night.h"
#include "themes.h"
#include <dlfcn.h>
#include <fcntl.h>
#include <pthread.h>
#include <signal.h>
#include <stdatomic.h>
#include <stdio.h>
#include <string.h>
#include <sys/reboot.h>
#include <sys/stat.h>
#include <time.h>
#include <unistd.h>

#define INTERFACE "libzkgui.so"
#define LINE "/dev/ttyS1"
#define CHIP_LINE "/dev/ttyS1.chip"
#define CORRECTED_LINE "/dev/ttyS1.corrected"
#define MEMORY "/tmp"
#define RELAY MEMORY "/relay"
#define RESTART MEMORY "/restart"
#define COLOURS MEMORY "/colours"
#define COLOUR_NUMBERS "colours.txt"
#define NEW_SETTINGS SETTINGS ".new"
#define REMEMBERED "/data/odometer"
#define PHONE_ADDRESSES "/data/udhcpd.conf"
#define LOOK_FONT "font.ttf"
#define FONT "/tmp/look.ttf"
#define MAKERS_FONT "/etc/font/fzcircle.ttf"
#define SHORT_LEASE "option  lease 30 \n"

enum { SECONDS_TO_WATCH_PHONE_ADDRESSES = 120 };
enum { TICK = 90, TICK_MILLISECONDS = 20 };
enum { LISTENER_IN_SCREEN = 4 };

struct wanted {
    void *function;
    const char *name;
};

static int copy(const char *from, const char *to) {
    char data[4096];
    ssize_t size = 0;
    int in = open(from, O_RDONLY);
    int out = open(to, O_WRONLY | O_CREAT | O_TRUNC, 0755);
    int copied = in >= 0 && out >= 0;
    while (copied && (size = read(in, data, sizeof data)) > 0) copied = write(out, data, (size_t)size) == size;
    if (in >= 0) close(in);
    if (out >= 0) close(out);
    return copied && size == 0;
}

/* The maker sets the lease twice and the first one, 30 seconds, wins. The interface restores the file at every start. */
static void give_phones_a_lasting_address(void) {
    char settings[1024];
    int file = open(PHONE_ADDRESSES, O_RDWR);
    if (file < 0) return;
    ssize_t size = read(file, settings, sizeof settings - 1);
    if (size > 0) {
        settings[size] = 0;
        char *lease = strstr(settings, SHORT_LEASE);
        if (lease) {
            memset(lease, '#', strlen(SHORT_LEASE) - 1);
            pwrite(file, lease, strlen(SHORT_LEASE), lease - settings);
        }
    }
    close(file);
}

static void leave_the_interface(void) {
    setsid();
    signal(SIGHUP, SIG_IGN);
    for (int file = 3; file < 256; file++) close(file);
}

static void start_relay(void) {
    if (fork()) return;
    leave_the_interface();
    execl(RELAY, RELAY, LINE, CORRECTED_LINE, REMEMBERED, (char *)NULL);
    _exit(127);
}

static void watch_phone_addresses(void) {
    if (fork()) return;
    leave_the_interface();
    for (int second = 0; second < SECONDS_TO_WATCH_PHONE_ADDRESSES; second++) {
        give_phones_a_lasting_address();
        sleep(1);
    }
    _exit(0);
}

static int folder_of_this_library(char *folder, size_t size) {
    Dl_info library;
    if (!dladdr((void *)folder_of_this_library, &library)) return 0;
    const char *end = strrchr(library.dli_fname, '/');
    return end && snprintf(folder, size, "%.*s", (int)(end - library.dli_fname), library.dli_fname) < (int)size;
}

static int next_to_this_library(const char *name, char *path, size_t size) {
    char folder[256];
    return folder_of_this_library(folder, sizeof folder) && snprintf(path, size, "%s/%s", folder, name) < (int)size;
}

/* The program runs from memory, because the stick may be pulled out. */
static int bring_into_memory(const char *name, const char *program) {
    char path[256];
    return next_to_this_library(name, path, sizeof path) && (!strcmp(path, program) || copy(path, program));
}

static bool find_all(void *library, const struct wanted *wanted, size_t count) {
    bool all = true;
    for (size_t i = 0; i < count; i++) {
        void *found = dlsym(library, wanted[i].name);
        memcpy(wanted[i].function, &found, sizeof found);
        all = all && found;
    }
    return all;
}

/* No screen is open yet, so no part holds the old font. The maker's font stays behind ours in case ours does not load. */
static void use_the_font_of_the_look(void) {
    void *(*settings)(void);
    void (*find_file)(struct maker_string *path, const void *settings, const struct maker_string *name);
    void (*forget_fonts)(void);
    void (*choose_fonts)(const char *paths);
    int (*load_fonts)(void);
    const struct wanted wanted[] = {
        {&settings, "_ZN13ConfigManager11getInstanceEv"},
        {&find_file, "_ZNK13ConfigManager14getResFilePathERKNSt7__cxx1112basic_stringIcSt11char_traitsIcESaIcEEE"},
        {&forget_fonts, "zk_font_deinit"},
        {&choose_fonts, "zk_font_set_truetype"},
        {&load_fonts, "zk_font_init"},
    };
    if (!find_all(RTLD_DEFAULT, wanted, sizeof wanted / sizeof *wanted)) return;
    struct maker_string path, name = {.size = sizeof LOOK_FONT - 1, .short_text = LOOK_FONT};
    name.text = name.short_text;
    find_file(&path, settings(), &name);
    if (access(path.text, R_OK) || !copy(path.text, FONT)) return;
    forget_fonts();
    choose_fonts(FONT ":" MAKERS_FONT);
    load_fonts();
}

/* The interface sets the maker's brightness once while it starts, so this program tries for some seconds. */
static void set_the_colours(void) {
    char numbers[256];
    if (!next_to_this_library(COLOUR_NUMBERS, numbers, sizeof numbers) || access(numbers, R_OK)) return;
    if (!bring_into_memory("colours", COLOURS) || fork()) return;
    leave_the_interface();
    execl(COLOURS, COLOURS, "start", numbers, (char *)NULL);
    _exit(127);
}

__attribute__((constructor)) static void start(void) {
    watch_phone_addresses();
    set_the_colours();
    use_the_font_of_the_look();
    if (!access(CHIP_LINE, F_OK)) return;
    if (!bring_into_memory("relay", RELAY)) return;
    start_relay();
    for (int tries = 0; tries < 50 && access(CORRECTED_LINE, F_OK); tries++) usleep(20000);
    if (access(CORRECTED_LINE, F_OK) || rename(LINE, CHIP_LINE)) return;
    if (rename(CORRECTED_LINE, LINE)) rename(CHIP_LINE, LINE);
}

typedef void (*listener)(const uint8_t *car);

static struct open_screen {
    listener own;
    void *screen;
    struct extras extras;
} screens[4];
static struct maker maker;
enum { NIGHT_MODE = 1 };
static atomic_bool beside_phone_at_night;
static void (*start_timer)(void *screen, int id, int milliseconds);
static struct {
    pthread_mutex_t lock;
    uint8_t values[CAR_SIZE];
} newest = {.lock = PTHREAD_MUTEX_INITIALIZER};
static listener latest;
static struct theme_picker theme_picker;
static void *open_sidebar;
static bool (*is_open)(const void *screen);

static void *interface(void) {
    static void *library;
    if (!library) library = dlopen(INTERFACE, RTLD_NOLOAD | RTLD_LAZY);
    return library;
}

static void *makers_own(const char *function) { return interface() ? dlsym(interface(), function) : NULL; }

static bool know_the_maker(void) {
    static bool looked, known;
    if (looked) return known;
    looked = true;
    const struct wanted wanted[] = {
        {&maker.find_part, "_ZN7BaseApp15findControlByIDEi"},
        {&maker.set_visible, "_ZN6ZKBase10setVisibleEb"},
        {&maker.set_alpha, "_ZN6ZKBase8setAlphaEh"},
        {&maker.set_place, "_ZN6ZKBase11setPositionERK14LayoutPosition"},
        {&maker.get_place, "_ZNK6ZKBase11getPositionEv"},
        {&maker.prepare_values, "_ZN19CanDisPlayNameSpace6CanDisC1Ev"},
        {&maker.show_distance, "_ZN19CanDisPlayNameSpace6CanDis10MileageDisENSt7__cxx1112basic_stringIcSt11char_traitsIcESaIcEEEP10ZKTextView"},
        {&maker.show_temperature, "_ZN19CanDisPlayNameSpace6CanDis7TempDisEP10ZKTextView"},
        {&maker.show_time, "_ZN19CanDisPlayNameSpace6CanDis7TimeDisEP10ZKTextView"},
        {&maker.turn_needle, "_ZN9ZKPointer14setTargetAngleEf"},
        {&maker.get_text, "_ZNK10ZKTextView7getTextB5cxx11Ev"},
        {&maker.set_text, "_ZN10ZKTextView7setTextEPKc"},
        {&maker.is_visible, "_ZNK6ZKBase9isVisibleEv"},
        {&maker.set_picture, "_ZN6ZKBase16setBackgroundPicEPKc"},
        {&is_open, "_ZNK7BaseApp6isShowEv"},
        {&start_timer, "_ZN7BaseApp13registerTimerEii"},
    };
    return known = interface() && find_all(interface(), wanted, sizeof wanted / sizeof *wanted);
}

/* The car's values arrive on a thread of their own, while everything on a screen moves on the thread that draws it. */
static void keep_newest(const uint8_t *car) {
    if (!holds_values(car)) return;
    pthread_mutex_lock(&newest.lock);
    memcpy(newest.values, car, sizeof newest.values);
    pthread_mutex_unlock(&newest.lock);
}

static void show_newest(struct open_screen *open) {
    uint8_t car[CAR_SIZE];
    struct timespec time;
    pthread_mutex_lock(&newest.lock);
    memcpy(car, newest.values, sizeof car);
    pthread_mutex_unlock(&newest.lock);
    clock_gettime(CLOCK_MONOTONIC, &time);
    change_light(&open->extras, &maker, open->screen, beside_phone_at_night);
    show_extras(&open->extras, &maker, car, time.tv_sec + time.tv_nsec / 1e9);
}

static void call_maker(const char *function, listener argument) {
    void (*own)(listener) = (void (*)(listener))makers_own(function);
    if (own) own(argument);
}

#define REGISTER _Z34registerProtocolDataUpdateListenerPFvRK13SProtocolDataE
#define UNREGISTER _Z36unregisterProtocolDataUpdateListenerPFvRK13SProtocolDataE
#define SHOW_TIRE _ZN19CanDisPlayNameSpace6CanDis10TirePreDisENSt7__cxx1112basic_stringIcSt11char_traitsIcESaIcEEEP10ZKTextViewS8_
#define NAME_OF(function) NAME(function)
#define NAME(function) #function

void REGISTER(listener own) {
    latest = own;
    call_maker(NAME_OF(REGISTER), own);
}

static struct open_screen *free_place(void) {
    for (struct open_screen *open = screens; open < screens + 4; open++)
        if (!open->own) return open;
    return NULL;
}

static void open_screen(listener own, void *screen) {
    static bool listening;
    struct open_screen *slot = free_place();
    if (!slot || !find_extras(&slot->extras, &maker, screen)) return;
    slot->own = own;
    slot->screen = screen;
    if (!listening) call_maker(NAME_OF(REGISTER), keep_newest);
    listening = true;
    start_timer(screen, TICK, TICK_MILLISECONDS);
}

void UNREGISTER(listener own) {
    call_maker(NAME_OF(UNREGISTER), own);
    for (struct open_screen *open = screens; own && open < screens + 4; open++)
        if (open->own == own) *open = (struct open_screen){0};
}

/* Answers whether the timer goes on, as the maker's own function does. */
static bool tick(const char *function, void *listener_in_screen, int id) {
    if (id == TICK) {
        void *screen = (char *)listener_in_screen - LISTENER_IN_SCREEN;
        for (struct open_screen *open = screens; open < screens + 4; open++)
            if (open->own && open->screen == screen) show_newest(open);
        return true;
    }
    bool (*own)(void *, int) = (bool (*)(void *, int))makers_own(function);
    return own && own(listener_in_screen, id);
}

/* The maker's program calls this whenever it changes the screen beside the phone between day and night. */
void _Z22SetCarplayDayNightModeh(uint8_t mode) {
    beside_phone_at_night = mode == NIGHT_MODE;
    void (*own)(uint8_t) = (void (*)(uint8_t))makers_own(__func__);
    if (own) own(mode);
}

bool _ZThn4_N17phonelinkActivity7onTimerEi(void *screen, int id) { return tick(__func__, screen, id); }
bool _ZThn4_N15daymodeActivity7onTimerEi(void *screen, int id) { return tick(__func__, screen, id); }
bool _ZThn4_N17nightmodeActivity7onTimerEi(void *screen, int id) { return tick(__func__, screen, id); }

static void call_on_create(const char *function, void *screen) {
    void (*own)(void *) = (void (*)(void *))makers_own(function);
    if (own) own(screen);
}

static void create(const char *function, void *screen) {
    latest = NULL;
    call_on_create(function, screen);
    if (latest && know_the_maker()) open_screen(latest, screen);
}

void _ZN17phonelinkActivity8onCreateEv(void *screen) { create(__func__, screen); }
void _ZN15daymodeActivity8onCreateEv(void *screen) { create(__func__, screen); }
void _ZN17nightmodeActivity8onCreateEv(void *screen) { create(__func__, screen); }

int SHOW_TIRE(void *values, struct maker_string *which, void *warning, void *part) {
    makers_show_tire own = (makers_show_tire)makers_own(NAME_OF(SHOW_TIRE));
    if (!own) return 0;
    return know_the_maker() ? show_tire(&maker, own, values, which, warning, part) : own(values, which, warning, part);
}

static void follow_the_sidebar(const uint8_t *car) {
    if (holds_values(car)) show_theme_picker(&theme_picker, &maker, car, is_open(open_sidebar));
}

void _ZN7navibar8onCreateEv(void *sidebar) {
    char folder[256];
    call_on_create(__func__, sidebar);
    if (!know_the_maker() || !folder_of_this_library(folder, sizeof folder)) return;
    call_maker(NAME_OF(UNREGISTER), follow_the_sidebar);
    open_sidebar = sidebar;
    find_theme_picker(&theme_picker, &maker, sidebar, folder);
    if (theme_picker.button) call_maker(NAME_OF(REGISTER), follow_the_sidebar);
}

/* The old settings stay in place until the new ones are written completely. */
static bool use_settings(const char *settings) {
    char now[256], new[256];
    if (!next_to_this_library(SETTINGS, now, sizeof now) || !next_to_this_library(NEW_SETTINGS, new, sizeof new)) return false;
    if (!copy(settings, new)) return false;
    sync();
    if (rename(new, now)) return false;
    sync();
    return true;
}

/* After a restart of the interface alone, the phone does not connect again. A trial from memory would not survive more. */
static void switch_theme(const char *settings) {
    static bool switching;
    char folder[256];
    if (switching || !folder_of_this_library(folder, sizeof folder) || !use_settings(settings)) return;
    switching = true;
    if (strcmp(folder, MEMORY)) {
        reboot(RB_AUTOBOOT);
        return;
    }
    if (fork()) return;
    leave_the_interface();
    execl(RESTART, RESTART, (char *)NULL);
    _exit(127);
}

void _ZN7navibar7onClickEP6ZKBase(void *sidebar, void *button) {
    void (*own)(void *, void *) = (void (*)(void *, void *))makers_own(__func__);
    const char *chosen;
    if (!press_theme_picker(&theme_picker, &maker, button, &chosen)) {
        if (own) own(sidebar, button);
    } else if (chosen) switch_theme(chosen);
}
