#include "correct.h"
#include "message.h"
#include <ctype.h>
#include <stdlib.h>
#include <string.h>

enum { NO_SPEED_IN_DIGITS = 0xFF, HIGHEST_NO_SPEED = 25000 };

enum { STEADY_MESSAGES = 3, METRES_BETWEEN_MESSAGES = 500 };

enum { METRES_PER_STORE = 1000, TIRE_STEP_PER_STORE = 5 };

static const double FULL_RANGE_MILES = 336.2, PERCENT_LEFT_AT_NO_RANGE = 1.7;
static const double SHORTEST_FULL_RANGE = 100, LONGEST_FULL_RANGE = 600, LEAST_PERCENT_TO_TRUST = 20, KM_PER_MILE = 1.609344;
static const double MASS_KG = 1900, ROLLING_NEWTON = 190, AIR_KG_PER_M = 0.32;
static const double NEEDLE_DEGREES_PER_KMH = 1.2;
static const double SMOOTHING_SECONDS = 1.5, ACCELERATION_SMOOTHING_SECONDS = 1, LONGEST_GAP_SECONDS = 1;
static const double DIAL_LIMIT = 84, KW_PER_DIAL_STEP = 1.7, KW_PER_REGEN_DIAL_STEP = 0.7;

size_t corrector_size(void) { return sizeof(struct corrector); }

static double within(double value, double low, double high) {
    return value < low ? low : value > high ? high : value;
}

void expect_full_range(struct corrector *state, double miles) { state->full_range_miles = miles; }

static double read_number(const char **text) {
    double number = 0, digit = 1;
    for (; isdigit((unsigned char)**text); (*text)++) number = number * 10 + (**text - '0');
    if ((**text == '.' || **text == ',') && isdigit((unsigned char)(*text)[1]))
        for ((*text)++; isdigit((unsigned char)**text); (*text)++) number += (**text - '0') * (digit /= 10);
    return number;
}

double full_range_from(const char *reading) {
    double percent = 0, miles = 0;
    while (*reading) {
        if (*reading == '-') return 0;
        if (!isdigit((unsigned char)*reading)) {
            reading++;
            continue;
        }
        double number = read_number(&reading);
        while (*reading == ' ') reading++;
        int unit = tolower((unsigned char)*reading);
        if (unit == '%') percent = number;
        if (unit == 'k') miles = number / KM_PER_MILE;
        if (unit == 'm') miles = number;
    }
    if (percent < LEAST_PERCENT_TO_TRUST || percent > 100) return 0;
    double full = miles / (percent - PERCENT_LEFT_AT_NO_RANGE) * (100 - PERCENT_LEFT_AT_NO_RANGE);
    return full >= SHORTEST_FULL_RANGE && full <= LONGEST_FULL_RANGE ? full : 0;
}

static int battery_percent(const struct corrector *state) {
    double share = state->range_miles / (state->full_range_miles > 0 ? state->full_range_miles : FULL_RANGE_MILES);
    return (int)within(PERCENT_LEFT_AT_NO_RANGE + share * (100 - PERCENT_LEFT_AT_NO_RANGE) + 0.5, 0, 100);
}

/* The car's own power is unreadable since Tesla 2026.38.6.1, so this is what moving the car takes. */
static double estimated_dial(struct corrector *state, double metres_per_second, double seconds) {
    double gap = seconds - state->last_seconds;
    state->last_seconds = seconds;
    if (metres_per_second == 0 || gap <= 0 || gap > LONGEST_GAP_SECONDS) {
        state->smooth_speed = metres_per_second;
        state->smooth_acceleration = 0;
    } else {
        state->smooth_speed += (metres_per_second - state->smooth_speed) * gap / (SMOOTHING_SECONDS + gap);
        double acceleration = (metres_per_second - state->smooth_speed) / SMOOTHING_SECONDS;
        state->smooth_acceleration += (acceleration - state->smooth_acceleration) * gap / (ACCELERATION_SMOOTHING_SECONDS + gap);
    }
    double speed = state->smooth_speed;
    if (speed == 0) return 0;
    double kilowatts = (MASS_KG * state->smooth_acceleration + ROLLING_NEWTON + AIR_KG_PER_M * speed * speed) * speed / 1000;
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
        payload[3] = battery_percent(state) + key;
    } else if (command == TIRE_PRESSURE && payload_size >= 2 * TIRES) {
        fill_in_tires(state, payload, key);
    } else if (command == POWER_AND_SPEED && payload_size >= 9) {
        stand_still_without_a_speed(payload, key);
        double kmh = read_big(payload + 4, 4, key) / 100.0 / NEEDLE_DEGREES_PER_KMH;
        uint32_t dial = (uint32_t)((int32_t)estimated_dial(state, kmh / 3.6, seconds) * 100);
        write_big(payload, 4, dial, key);
        write_big(payload + 4, 4, (uint32_t)(kmh * 100 + 0.5), key);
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
