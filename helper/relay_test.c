/* Runs the relay between two pseudo terminals on the display itself, without touching the real serial line. */
#define _GNU_SOURCE
#include <fcntl.h>
#include <signal.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/wait.h>
#include <termios.h>
#include <unistd.h>

#define REMEMBERED "/tmp/test_remembered"

static const uint8_t RANGE_153_MILES[] = {0x55, 0xAA, 0xFF, 0x11, 0, 10, 0, 0, 0, 0, 0, 0, 0, 0, 0, 153, 0xB3};
static const uint8_t RANGE_AND_5000_METRES[] = {0x55, 0xAA, 0xFF, 0x11, 0, 10, 0, 0, 0x13, 0x88, 0, 0, 0, 0, 0, 153, 0x4E};
static const uint8_t BATTERY_100[] = {0x55, 0xAA, 0xFF, 0x12, 0, 4, 0, 0, 0, 100, 0x79};
static const uint8_t BATTERY_46[] = {0x55, 0xAA, 0xFF, 0x12, 0, 4, 0, 0, 0, 46, 0x43};
static const uint8_t TIRES_NOT_SENT[] = {0x55, 0xAA, 0xFF, 0x15, 0x00, 0x08, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x01, 0x33, 0x50};
static const uint8_t TIRES_REMEMBERED[] = {0x55, 0xAA, 0xFF, 0x15, 0x00, 0x08, 0x01, 0x22, 0x01, 0x23, 0x01, 0x24, 0x01, 0x33, 0xBC};
static const uint8_t COMMAND[] = {0x55, 0xAA, 0x0D, 0x0A, 0x03, 0x11};

static int read_exactly(int line, uint8_t *data, size_t size) {
    for (size_t got = 0; got < size;) {
        ssize_t part = read(line, data + got, size - got);
        if (part <= 0) return 0;
        got += (size_t)part;
    }
    return 1;
}

static int check(const char *what, int passed) {
    printf("%s: %s\n", passed ? "ok" : "FAILED", what);
    return !passed;
}

int main(int argc, char **argv) {
    if (argc != 3) return 2;
    const char *link = argv[2];
    alarm(10);
    int chip = posix_openpt(O_RDWR | O_NOCTTY);
    if (chip < 0 || grantpt(chip) || unlockpt(chip)) return 2;
    int chip_side = open(ptsname(chip), O_RDWR | O_NOCTTY);
    unlink(link);
    FILE *stored = fopen(REMEMBERED, "w");
    if (!stored || fprintf(stored, "5000 290 291 292 293\n") < 0 || fclose(stored)) return 2;
    pid_t relay = fork();
    if (!relay) {
        execl(argv[1], argv[1], ptsname(chip), link, REMEMBERED, (char *)NULL);
        _exit(127);
    }
    int interface = -1;
    for (int tries = 0; tries < 50 && interface < 0; tries++) {
        usleep(20000);
        interface = open(link, O_RDWR | O_NOCTTY);
    }
    int failures = check("the relay offers a line", interface >= 0);
    if (!failures) {
        uint8_t got[64];
        write(chip, RANGE_153_MILES, sizeof RANGE_153_MILES);
        failures += check("range passes, the stored odometer is added", read_exactly(interface, got, sizeof RANGE_AND_5000_METRES)
                          && !memcmp(got, RANGE_AND_5000_METRES, sizeof RANGE_AND_5000_METRES));
        write(chip, BATTERY_100, sizeof BATTERY_100);
        failures += check("battery is corrected to 46", read_exactly(interface, got, sizeof BATTERY_46)
                          && !memcmp(got, BATTERY_46, sizeof BATTERY_46));
        write(chip, TIRES_NOT_SENT, sizeof TIRES_NOT_SENT);
        failures += check("tires the car has not sent are filled in", read_exactly(interface, got, sizeof TIRES_REMEMBERED)
                          && !memcmp(got, TIRES_REMEMBERED, sizeof TIRES_REMEMBERED));
        char line[64] = "";
        for (int tries = 0; tries < 50 && strcmp(line, "5000 290 291 292 307\n"); tries++) {
            usleep(20000);
            stored = fopen(REMEMBERED, "r");
            if (stored && fgets(line, sizeof line, stored)) {}
            if (stored) fclose(stored);
        }
        failures += check("the new tire value is stored", !strcmp(line, "5000 290 291 292 307\n"));
        write(interface, COMMAND, sizeof COMMAND);
        failures += check("the other direction passes unchanged", read_exactly(chip, got, sizeof COMMAND)
                          && !memcmp(got, COMMAND, sizeof COMMAND));
    }
    kill(relay, SIGTERM);
    waitpid(relay, NULL, 0);
    unlink(link);
    unlink(REMEMBERED);
    close(chip_side);
    return failures;
}
