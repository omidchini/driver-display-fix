/* Sits between the controller chip's serial line and the display's interface program and corrects what passes.
 *
 * relay <serial line> <link to create for the interface program> <file that keeps odometer and tires>
 */
#define _GNU_SOURCE
#include "correct.h"
#ifdef DEMO
#include "demo.h"
#endif
#include <errno.h>
#include <fcntl.h>
#include <poll.h>
#include <stdio.h>
#include <stdlib.h>
#include <termios.h>
#include <time.h>
#include <unistd.h>

enum { CHUNK = 512, HIGHEST_ODOMETER_METRES = 2000000000, HIGHEST_TIRE_KILOPASCALS = 1000 };

static double now(void) {
    struct timespec time;
    clock_gettime(CLOCK_MONOTONIC, &time);
    return time.tv_sec + time.tv_nsec / 1e9;
}

static int make_raw(int line, speed_t speed) {
    struct termios settings;
    if (tcgetattr(line, &settings)) return -1;
    cfmakeraw(&settings);
    settings.c_cflag |= CLOCAL | CREAD;
    if (speed) cfsetspeed(&settings, speed);
    return tcsetattr(line, TCSANOW, &settings);
}

/* A reader that stops reading must not block the other direction, so what does not fit is dropped. */
static void send_all(int line, const uint8_t *data, size_t size) {
    while (size) {
        ssize_t sent = write(line, data, size);
        if (sent < 0 && errno == EINTR) continue;
        if (sent <= 0) return;
        data += sent;
        size -= (size_t)sent;
    }
}

static struct remembered read_stored(const char *path) {
    unsigned metres = 0, tires[TIRES] = {0};
    struct remembered stored = {0};
    FILE *file = fopen(path, "r");
    if (!file) return stored;
    fscanf(file, "%u %u %u %u %u", &metres, &tires[0], &tires[1], &tires[2], &tires[3]);
    fclose(file);
    if (metres <= HIGHEST_ODOMETER_METRES) stored.odometer_metres = metres;
    for (int i = 0; i < TIRES; i++)
        if (tires[i] <= HIGHEST_TIRE_KILOPASCALS) stored.tires[i] = (uint16_t)tires[i];
    return stored;
}

/* A loss of power while writing must not cost the old value, so the new file replaces it in one step. */
static void store(const char *path, const struct remembered *known) {
    char fresh[256];
    snprintf(fresh, sizeof fresh, "%s.new", path);
    FILE *file = fopen(fresh, "w");
    if (!file) return;
    const uint16_t *tires = known->tires;
    int written = fprintf(file, "%u %u %u %u %u\n", known->odometer_metres, tires[0], tires[1], tires[2], tires[3]) > 0 && !fflush(file) && !fsync(fileno(file));
    if (!fclose(file) && written) rename(fresh, path);
}

static int give_up(const char *step) {
    perror(step);
    return 1;
}

int main(int argc, char **argv) {
    if (argc != 4 && argc != 5) {
        fprintf(stderr, "relay <serial line> <link to create> <file to remember in> [<what the car shows, such as 72 %% 388 km>]\n");
        return 2;
    }
    int chip = open(argv[1], O_RDWR | O_NOCTTY | O_NONBLOCK);
    if (chip < 0 || make_raw(chip, B460800)) return give_up(argv[1]);

    int interface = posix_openpt(O_RDWR | O_NOCTTY | O_NONBLOCK);
    if (interface < 0 || grantpt(interface) || unlockpt(interface)) return give_up("pseudo terminal");
    const char *name = ptsname(interface);
    int kept_open = name ? open(name, O_RDWR | O_NOCTTY) : -1;
    if (kept_open < 0 || make_raw(kept_open, 0)) return give_up("pseudo terminal");
    if (symlink(name, argv[2])) return give_up(argv[2]);

    static struct corrector state;
    static uint8_t in[CHUNK], out[CHUNK + MAX_MESSAGE];
    struct remembered stored = read_stored(argv[3]);
    remember(&state, &stored);
    if (argc == 5) expect_full_range(&state, full_range_from(argv[4]));
    struct pollfd lines[] = {{chip, POLLIN, 0}, {interface, POLLIN, 0}};
    for (;;) {
        if (poll(lines, 2, -1) < 0 && errno != EINTR) return give_up("poll");
        if (lines[0].revents & (POLLERR | POLLHUP | POLLNVAL)) return give_up("the chip's line closed");
        ssize_t size = lines[0].revents & POLLIN ? read(chip, in, sizeof in) : 0;
        if (size > 0) {
            size_t corrected = correct(&state, in, (size_t)size, out, now());
#ifdef DEMO
            static struct demo demo;
            move_everything(&demo, out, corrected, now());
#endif
            send_all(interface, out, corrected);
        }
        if (worth_storing(&state.known, &stored)) {
            stored = state.known;
            store(argv[3], &stored);
        }
        size = lines[1].revents & POLLIN ? read(interface, in, sizeof in) : 0;
        if (size > 0) send_all(chip, in, (size_t)size);
    }
}
