#include "demo.h"
#include "message.h"
#include <math.h>

enum { NO_GEAR, PARK };
enum { SPEED_LIMIT_AT = 4 };

static const double FULL_CIRCLE = 6.283185307179586;
static const double SPEED_SWEEP_SECONDS = 20, BATTERY_SWEEP_SECONDS = 40, SECONDS_PER_MILE_OF_RANGE = 3;
static const double HIGHEST_KMH = 140, HIGHEST_POWER = 70, TRIP_METRES_PER_SECOND = 100;
static const uint8_t SPEED_LIMITS[] = {100, 50, 130};

size_t demo_size(void) { return sizeof(struct demo); }

/* From 0 to 1 and back. */
static double sweep(double seconds, double whole) { return (1 - cos(FULL_CIRCLE * seconds / whole)) / 2; }

static void watch_the_car(struct demo *demo, uint8_t command, const uint8_t *payload, uint8_t key, double seconds) {
    if (command == GEAR) {
        uint32_t gear = read_big(payload, 1, key);
        if (gear == PARK && !demo->running) *demo = (struct demo){.running = true, .over = demo->over, .start = seconds};
        if (gear != PARK && gear != NO_GEAR) demo->over = true;
    }
    if (command == POWER_AND_SPEED && read_big(payload + 4, 4, key)) demo->over = true;
}

static void move(uint8_t command, uint8_t *payload, uint8_t key, double seconds) {
    if (command == POWER_AND_SPEED) {
        double kmh = HIGHEST_KMH * sweep(seconds, SPEED_SWEEP_SECONDS);
        double power = HIGHEST_POWER * sin(FULL_CIRCLE * seconds / SPEED_SWEEP_SECONDS);
        write_big(payload, 4, (uint32_t)(int32_t)(power * 100), key);
        write_big(payload + 4, 4, (uint32_t)(kmh * 100), key);
        write_big(payload + 8, 1, (uint32_t)kmh, key);
    } else if (command == RANGE) {
        uint32_t left = read_big(payload + 8, 2, key), driven = (uint32_t)(seconds / SECONDS_PER_MILE_OF_RANGE);
        write_big(payload + 4, 4, read_big(payload + 4, 4, key) + (uint32_t)(seconds * TRIP_METRES_PER_SECOND), key);
        write_big(payload + 8, 2, left > driven ? left - driven : 0, key);
    } else if (command == GEAR) {
        write_big(payload + SPEED_LIMIT_AT, 1, SPEED_LIMITS[(int)(seconds / SPEED_SWEEP_SECONDS) % (int)sizeof SPEED_LIMITS], key);
    } else if (command == BATTERY) {
        write_big(payload + 3, 1, (uint32_t)(100 * (1 - sweep(seconds, BATTERY_SWEEP_SECONDS))), key);
    }
}

static size_t shortest_payload(uint8_t command) {
    return command == RANGE ? 10 : command == POWER_AND_SPEED ? 9 : command == BATTERY ? 4 : command == GEAR ? SPEED_LIMIT_AT + 1 : 1;
}

void move_everything(struct demo *demo, uint8_t *messages, size_t size, double seconds) {
    for (size_t at = 0; at + HEADER < size; at++) {
        uint8_t *message = messages + at, *payload = message + HEADER;
        if (message[0] != 0x55 || message[1] != 0xAA) continue;
        uint8_t key = ~message[2], command = message[3] - key;
        size_t payload_size = read_big(message + 4, 2, key);
        if (at + HEADER + payload_size >= size || payload[payload_size] != checksum(message, payload_size, key)) continue;
        if (payload_size >= shortest_payload(command)) {
            watch_the_car(demo, command, payload, key, seconds);
            if (demo->running && !demo->over) move(command, payload, key, seconds - demo->start);
            payload[payload_size] = checksum(message, payload_size, key);
        }
        at += HEADER + payload_size;
    }
}
