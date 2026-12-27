#include "correct.h"
#include <stdlib.h>
#include <string.h>

enum { HEADER = 6, RANGE = 0x11, BATTERY = 0x12, TIRE_PRESSURE = 0x15, POWER_AND_SPEED = 0x18 };

enum { NO_SPEED_IN_DIGITS = 0xFF, HIGHEST_NO_SPEED = 25000 };

enum { STEADY_MESSAGES = 3, METRES_BETWEEN_MESSAGES = 500 };

enum { METRES_PER_STORE = 1000, TIRE_STEP_PER_STORE = 5 };

static const double FULL_RANGE_MILES = 330.5;
static const double MASS_KG = 1900, ROLLING_NEWTON = 190, AIR_KG_PER_M = 0.32;
static const double SMOOTHING_SECONDS = 1.5, LONGEST_GAP_SECONDS = 1;
static const double DIAL_LIMIT = 84, KW_PER_DIAL_STEP = 1.7, KW_PER_REGEN_DIAL_STEP = 0.7;

size_t corrector_size(void) { return sizeof(struct corrector); }

static uint32_t read_big(const uint8_t *bytes, int count, uint8_t key) {
    uint32_t value = 0;
    while (count--) value = value << 8 | (uint8_t)(*bytes++ - key);
    return value;
}

static void write_big(uint8_t *bytes, int count, uint32_t value, uint8_t key) {
    while (count--) *bytes++ = (uint8_t)(value >> (8 * count)) + key;
}

static double within(double value, double low, double high) {
    return value < low ? low : value > high ? high : value;
}

static int battery_percent(int range_miles) {
    return (int)within(range_miles / FULL_RANGE_MILES * 100 + 0.5, 0, 100);
}

/* The car's own power is unreadable since Tesla 2026.38.6.1, so this is what moving the car takes. */
static double estimated_dial(struct corrector *state, double metres_per_second, double seconds) {
    double gap = seconds - state->last_seconds;
    state->last_seconds = seconds;
    if (metres_per_second == 0 || gap <= 0 || gap > LONGEST_GAP_SECONDS) {
        state->smooth_speed = metres_per_second;
    } else {
        state->smooth_speed += (metres_per_second - state->smooth_speed) * gap / (SMOOTHING_SECONDS + gap);
    }
    double speed = state->smooth_speed;
    if (speed == 0) return 0;
    double acceleration = (metres_per_second - speed) / SMOOTHING_SECONDS;
    double kilowatts = (MASS_KG * acceleration + ROLLING_NEWTON + AIR_KG_PER_M * speed * speed) * speed / 1000;
    return within(kilowatts / (kilowatts < 0 ? KW_PER_REGEN_DIAL_STEP : KW_PER_DIAL_STEP), -DIAL_LIMIT, DIAL_LIMIT);
}

void remember(struct corrector *state, const struct remembered *stored) { state->known = *stored; }

int worth_storing(const struct remembered *known, const struct remembered *stored) {
    for (int i = 0; i < TIRES; i++)
        if (abs(known->tires[i] - stored->tires[i]) >= TIRE_STEP_PER_STORE) return 1;
    return known->odometer_metres - stored->odometer_metres >= METRES_PER_STORE;
}

/* The chip falls back to an old stored value whenever the car is parked, and an odometer never runs backwards. */
static uint32_t true_odometer(struct corrector *state, uint32_t metres) {
    int steady = metres >= state->last_odometer_metres
                 && metres - state->last_odometer_metres <= METRES_BETWEEN_MESSAGES;
    state->steady_odometer_messages = steady ? state->steady_odometer_messages + 1 : 1;
    state->last_odometer_metres = metres;
    if (metres > state->known.odometer_metres && state->steady_odometer_messages >= STEADY_MESSAGES)
        state->known.odometer_metres = metres;
    return metres > state->known.odometer_metres ? metres : state->known.odometer_metres;
}

/* The car sends each tire only after it has driven, and 0 until then. */
static void fill_in_tires(struct corrector *state, uint8_t *payload, uint8_t key) {
    for (int i = 0; i < TIRES; i++) {
        uint16_t pressure = (uint16_t)read_big(payload + 2 * i, 2, key);
        if (pressure) state->known.tires[i] = pressure;
        write_big(payload + 2 * i, 2, state->known.tires[i], key);
    }
}

/* With the drive system off, the chip sends 237 km/h and 255 in digits. In a real speed the two agree. */
static void stand_still_without_a_speed(uint8_t *payload, uint8_t key) {
    if (read_big(payload + 8, 1, key) == NO_SPEED_IN_DIGITS && read_big(payload + 4, 4, key) < HIGHEST_NO_SPEED)
        for (int i = 4; i < 9; i++) payload[i] = key;
}

static uint8_t checksum(const uint8_t *message, size_t payload_size, uint8_t key) {
    uint8_t sum = 0x55 + 0xAA + key;
    for (size_t i = 3; i < HEADER + payload_size; i++) sum += (uint8_t)(message[i] - key);
    return sum + key;
}

static void correct_message(struct corrector *state, uint8_t *message, size_t payload_size, double seconds) {
    uint8_t key = ~message[2];
    uint8_t *payload = message + HEADER;
    uint8_t *check = payload + payload_size;
    if (*check != checksum(message, payload_size, key)) return;

    uint8_t command = message[3] - key;
    if (command == RANGE && payload_size >= 10) {
        state->range_miles = (int)read_big(payload + 8, 2, key);
        write_big(payload, 4, true_odometer(state, read_big(payload, 4, key)), key);
    } else if (command == BATTERY && payload_size >= 4 && state->range_miles) {
        payload[3] = battery_percent(state->range_miles) + key;
    } else if (command == TIRE_PRESSURE && payload_size >= 2 * TIRES) {
        fill_in_tires(state, payload, key);
    } else if (command == POWER_AND_SPEED && payload_size >= 9) {
        stand_still_without_a_speed(payload, key);
        double metres_per_second = read_big(payload + 4, 4, key) / 360.0;
        uint32_t dial = (uint32_t)((int32_t)estimated_dial(state, metres_per_second, seconds) * 100);
        write_big(payload, 4, dial, key);
    }
    *check = checksum(message, payload_size, key);
}

/* How many bytes at the start of pending are finished, or 0 to wait for more. */
static size_t finished(struct corrector *state, double seconds) {
    uint8_t *message = state->pending;
    size_t size = state->pending_size;
    if (message[0] != 0x55) return 1;
    if (size < 2) return 0;
    if (message[1] != 0xAA) return 1;
    if (size < HEADER) return 0;
    uint8_t key = ~message[2];
    size_t payload_size = read_big(message + 4, 2, key);
    if (HEADER + payload_size + 1 > MAX_MESSAGE) return 1;
    if (size < HEADER + payload_size + 1) return 0;
    if (message[HEADER + payload_size] != checksum(message, payload_size, key)) return 1;
    correct_message(state, message, payload_size, seconds);
    return HEADER + payload_size + 1;
}

size_t correct(struct corrector *state, const uint8_t *in, size_t size, uint8_t *out, double seconds) {
    size_t written = 0;
    for (size_t i = 0; i < size; i++) {
        state->pending[state->pending_size++] = in[i];
        size_t done;
        while (state->pending_size && (done = finished(state, seconds))) {
            memcpy(out + written, state->pending, done);
            written += done;
            state->pending_size -= done;
            memmove(state->pending, state->pending + done, state->pending_size);
        }
    }
    return written;
}
