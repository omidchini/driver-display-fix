/* The display's interface loads this library in place of its own, and gets its own as a dependency.
 * Before the interface opens the chip's line, this puts the relay in between. If that fails, nothing changes.
 * It also stands in front of a few of the interface's functions, to fill the parts our own look adds to its screens,
 * and loads the font of that look.
 */
#define _GNU_SOURCE
#include "extras.h"
#include <dlfcn.h>
#include <fcntl.h>
#include <signal.h>
#include <stdio.h>
#include <string.h>
#include <sys/stat.h>
#include <time.h>
#include <unistd.h>

#define INTERFACE "libzkgui.so"
#define LINE "/dev/ttyS1"
#define CHIP_LINE "/dev/ttyS1.chip"
#define CORRECTED_LINE "/dev/ttyS1.corrected"
#define RELAY "/tmp/relay"
#define REMEMBERED "/data/odometer"
#define PHONE_ADDRESSES "/data/udhcpd.conf"
#define LOOK_FONT "font.ttf"
#define FONT "/tmp/look.ttf"
#define MAKERS_FONT "/etc/font/fzcircle.ttf"
#define SHORT_LEASE "option  lease 30 \n"

enum { SECONDS_TO_WATCH_PHONE_ADDRESSES = 120 };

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

static int next_to_this_library(const char *name, char *path, size_t size) {
    Dl_info library;
    if (!dladdr((void *)next_to_this_library, &library)) return 0;
    const char *end = strrchr(library.dli_fname, '/');
    return end && snprintf(path, size, "%.*s/%s", (int)(end - library.dli_fname), library.dli_fname, name) < (int)size;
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

__attribute__((constructor)) static void start(void) {
    char relay[256];
    watch_phone_addresses();
    use_the_font_of_the_look();
    if (!access(CHIP_LINE, F_OK)) return;
    if (!next_to_this_library("relay", relay, sizeof relay)) return;
    if (strcmp(relay, RELAY) && !copy(relay, RELAY)) return;
    start_relay();
    for (int tries = 0; tries < 50 && access(CORRECTED_LINE, F_OK); tries++) usleep(20000);
    if (access(CORRECTED_LINE, F_OK) || rename(LINE, CHIP_LINE)) return;
    if (rename(CORRECTED_LINE, LINE)) rename(CHIP_LINE, LINE);
}

typedef void (*listener)(const uint8_t *car);

static struct open_screen {
    listener own;
    struct extras extras;
} screens[4];
static struct maker maker;
static listener latest;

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
    };
    return known = interface() && find_all(interface(), wanted, sizeof wanted / sizeof *wanted);
}

static void show_all(const uint8_t *car) {
    struct timespec time;
    clock_gettime(CLOCK_MONOTONIC, &time);
    for (struct open_screen *screen = screens; screen < screens + 4; screen++)
        if (screen->own) show_extras(&screen->extras, &maker, car, time.tv_sec + time.tv_nsec / 1e9);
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

/* While show_all is not registered it does not run either, because the interface registers and calls under one lock. */
static void change_screen(listener own, void *created) {
    struct open_screen *slot = NULL;
    for (struct open_screen *screen = screens; screen < screens + 4; screen++)
        if (screen->own == own || (created && !slot && !screen->own)) slot = screen;
    if (!slot) return;
    call_maker(NAME_OF(UNREGISTER), show_all);
    slot->own = created && find_extras(&slot->extras, &maker, created) ? own : NULL;
    for (struct open_screen *screen = screens; screen < screens + 4; screen++)
        if (screen->own) {
            call_maker(NAME_OF(REGISTER), show_all);
            break;
        }
}

void UNREGISTER(listener own) {
    call_maker(NAME_OF(UNREGISTER), own);
    if (own) change_screen(own, NULL);
}

static void create(const char *function, void *screen) {
    void (*own)(void *) = (void (*)(void *))makers_own(function);
    latest = NULL;
    if (own) own(screen);
    if (latest && know_the_maker()) change_screen(latest, screen);
}

void _ZN17phonelinkActivity8onCreateEv(void *screen) { create(__func__, screen); }
void _ZN15daymodeActivity8onCreateEv(void *screen) { create(__func__, screen); }
void _ZN17nightmodeActivity8onCreateEv(void *screen) { create(__func__, screen); }

int SHOW_TIRE(void *values, struct maker_string *which, void *warning, void *part) {
    makers_show_tire own = (makers_show_tire)makers_own(NAME_OF(SHOW_TIRE));
    if (!own) return 0;
    return know_the_maker() ? show_tire(&maker, own, values, which, warning, part) : own(values, which, warning, part);
}
