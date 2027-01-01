/* The display's interface loads this library in place of its own, and gets its own as a dependency.
 * Before the interface opens the chip's line, this puts the relay in between. If that fails, nothing changes.
 * It puts the screens of the look together in memory, from the maker's files on the display and our own beside this library.
 * On a display with another version of the interface it does nothing but leave a note.
 * It also stands in front of a few of the interface's functions, to fill the parts our own look adds to its screens,
 * loads the font of that look, lets the sidebar switch to another look, sets the colours of the panel,
 * and gives the phone's picture the place and the size the look has for it.
 */
#define _GNU_SOURCE
#include "night.h"
#include "phone_window.h"
#include "screens.h"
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
#define INTERFACE_FILE "/res/lib/" INTERFACE
#define MAKERS_SCREENS "/res/ui"
#define PACKER "libz.so.1"
#define LINE "/dev/ttyS1"
#define CHIP_LINE "/dev/ttyS1.chip"
#define CORRECTED_LINE "/dev/ttyS1.corrected"
#define MEMORY "/tmp"
#define RELAY MEMORY "/relay"
#define RESTART MEMORY "/restart"
#define SCREENS_IN_USE MEMORY "/screens" /* The settings of every look name this folder. */
#define COLOURS MEMORY "/colours"
#define COLOUR_NUMBERS "colours.txt"
#define BATTERY_READING "battery.txt"
#define NOTE "not_changed.txt"
#define NEW_SETTINGS SETTINGS ".new"
#define REMEMBERED "/data/odometer"
#define LAST_LOOK "/data/last_look"
#define CHANCE "/dev/urandom"
#define PHONE_ADDRESSES "/data/udhcpd.conf"
#define LOOK_FONT "font.ttf"
#define FONT "/tmp/look.ttf"
#define MAKERS_FONT "/etc/font/fzcircle.ttf"
#define SHORT_LEASE "option  lease 30 \n"

/* Everything here was made for interface 1.0.7 UI02. In another one the car's values lie elsewhere. */
enum { KNOWN_INTERFACE_SIZE = 602628 };
static const uint32_t KNOWN_INTERFACE_SUM = 0xC5B40FA1;
enum { PHONE_LINK = 0x72014 }; /* From the start of the interface in memory. */
enum { PHONE_PICTURE = 95001 };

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

/* The interface is too large for a copy of itself when memory runs short. This way it lends its memory to the new program for a moment. */
static bool start_program(const char *program, char *const arguments[]) {
    pid_t started = vfork();
    if (started) return started > 0;
    leave_the_interface();
    execv(program, arguments);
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

static void read_battery_reading(char *reading, size_t size) {
    char path[256];
    FILE *file = next_to_this_library(BATTERY_READING, path, sizeof path) ? fopen(path, "r") : NULL;
    reading[file ? fread(reading, 1, size - 1, file) : 0] = 0;
    if (file) fclose(file);
}

static void start_relay(void) {
    char reading[256];
    read_battery_reading(reading, sizeof reading);
    start_program(RELAY, (char *[]){RELAY, LINE, CORRECTED_LINE, REMEMBERED, reading, NULL});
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

static int make_folders(const char *path) {
    char part[256];
    if (snprintf(part, sizeof part, "%s", path) >= (int)sizeof part) return -1;
    for (char *end = part + 1; (end = strchr(end, '/')); *end++ = '/') {
        *end = 0;
        mkdir(part, 0755);
    }
    return mkdir(part, 0755);
}

static uint32_t some_chance(void) {
    uint32_t chance = 0;
    int source = open(CHANCE, O_RDONLY);
    if (source < 0) return chance;
    read(source, &chance, sizeof chance);
    close(source);
    return chance;
}

/* Without our own screens this leaves the maker's in the folder the interface reads. */
static bool gather_the_look(bool with_ours) {
    char settings[256], ours[256], folder[256];
    struct platform platform = {.link = symlink, .make_folder = make_folders};
    void *packer = dlopen(PACKER, RTLD_LAZY);
    const struct wanted wanted[] = {{&platform.unpack, "uncompress"}, {&platform.pack, "compress"}};
    if (!next_to_this_library(SETTINGS, settings, sizeof settings)) return true;
    if (!read_setting(settings, OWN_SCREENS, ours, sizeof ours)) return true;
    if (with_ours && asks_for_random(ours) && folder_of_this_library(folder, sizeof folder)) pick_at_random(folder, LAST_LOOK, some_chance(), ours, sizeof ours);
    bool ready = with_ours && packer && find_all(packer, wanted, sizeof wanted / sizeof *wanted);
    return gather_screens(&platform, MAKERS_SCREENS, ready ? ours : NULL, SCREENS_IN_USE);
}

static bool know_this_interface(uint32_t *size, uint32_t *sum) {
    return checksum_of(INTERFACE_FILE, size, sum) && *size == KNOWN_INTERFACE_SIZE && *sum == KNOWN_INTERFACE_SUM;
}

/* Written once, so that the stick is not written to at every start. */
static void leave_a_note(const char *what, uint32_t size, uint32_t sum) {
    char path[256];
    if (!next_to_this_library(NOTE, path, sizeof path) || !access(path, F_OK)) return;
    FILE *note = fopen(path, "w");
    if (!note) return;
    fprintf(note, "%s\r\nInterface: %u bytes, checksum %08X\r\n", what, size, sum);
    fclose(note);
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
    if (bring_into_memory("colours", COLOURS)) start_program(COLOURS, (char *[]){COLOURS, "start", numbers, NULL});
}

static bool interface_is_known;

__attribute__((constructor)) static void start(void) {
    uint32_t size = 0, sum = 0;
    interface_is_known = know_this_interface(&size, &sum);
    bool gathered = gather_the_look(interface_is_known);
    if (!interface_is_known) {
        leave_a_note("This display runs another version of the interface, so nothing was changed.", size, sum);
        return;
    }
    if (!gathered) leave_a_note("The look could not be put together, so the display shows the maker's. The values are corrected.", size, sum);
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
static void *screen_beside_phone;
static listener listener_beside_phone;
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
    return known = interface_is_known && interface() && find_all(interface(), wanted, sizeof wanted / sizeof *wanted);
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
    if (own == listener_beside_phone) screen_beside_phone = NULL;
    for (struct open_screen *open = screens; own && open < screens + 4; open++)
        if (open->own == own) *open = (struct open_screen){0};
}

/* Answers whether the timer goes on, as the maker's own function does. */
static bool tick(const char *function, void *listener_in_screen, int id) {
    if (id == TICK) {
        void *screen = (char *)listener_in_screen - LISTENER_IN_SCREEN;
        for (struct open_screen *open = screens; open < screens + 4; open++)
            if (open->own && open->screen == screen && is_open(screen)) show_newest(open);
        return true;
    }
    bool (*own)(void *, int) = (bool (*)(void *, int))makers_own(function);
    return own && own(listener_in_screen, id);
}

static const struct phone_window *phone_window(void) {
    static bool looked, found;
    static struct phone_window window;
    char settings[256], text[64];
    if (!looked) found = interface_is_known && next_to_this_library(SETTINGS, settings, sizeof settings) && read_setting(settings, PHONE_WINDOW, text, sizeof text) && read_phone_window(text, &window);
    looked = true;
    return found ? &window : NULL;
}

/* The interface asks for this after it has written down its window for the phone, and before it hands it over. */
void *_ZN6lylink7ILyLink11getInstanceEv(void) {
    void *(*own)(void) = (void *(*)(void))makers_own(__func__);
    void *in_the_interface = makers_own("_Z13onPhoneHitDisv");
    Dl_info library;
    if (phone_window() && in_the_interface && dladdr(in_the_interface, &library)) place_phone_link((struct phone_link *)((char *)library.dli_fbase + PHONE_LINK), phone_window());
    return own ? own() : NULL;
}

/* The maker's program makes the part behind which the phone's picture lies as wide as its own window, again and again. */
static void place_phone_picture(void) {
    const struct phone_window *window = phone_window();
    void *part = window && screen_beside_phone && know_the_maker() ? maker.find_part(screen_beside_phone, PHONE_PICTURE) : NULL;
    void (*set_place)(void *, const struct place *) = (void (*)(void *, const struct place *))makers_own("_ZN11ZKVideoView11setPositionERK14LayoutPosition");
    if (part && set_place) set_place(part, &(struct place){window->left, window->top, window->width, window->height});
}

void _Z13onPhoneHitDisv(void) {
    void (*own)(void) = (void (*)(void))makers_own(__func__);
    if (own) own();
    place_phone_picture();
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

void _ZN17phonelinkActivity8onCreateEv(void *screen) {
    screen_beside_phone = screen;
    create(__func__, screen);
    listener_beside_phone = latest;
    place_phone_picture();
}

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
    if (strcmp(folder, MEMORY)) {
        switching = !reboot(RB_AUTOBOOT);
        return;
    }
    switching = start_program(RESTART, (char *[]){RESTART, NULL});
}

void _ZN7navibar7onClickEP6ZKBase(void *sidebar, void *button) {
    void (*own)(void *, void *) = (void (*)(void *, void *))makers_own(__func__);
    const char *chosen;
    if (!press_theme_picker(&theme_picker, &maker, button, &chosen)) {
        if (own) own(sidebar, button);
    } else if (chosen) switch_theme(chosen);
}
