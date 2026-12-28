#pragma once
#include <stddef.h>
#include <stdint.h>

#define MAX_MESSAGE 300
#define TIRES 4

struct remembered {
    uint32_t odometer_metres;
    uint16_t tires[TIRES];
};

struct corrector {
    uint8_t pending[MAX_MESSAGE];
    size_t pending_size;
    int range_miles;
    struct remembered known;
    uint32_t last_odometer_metres;
    int steady_odometer_messages;
    double smooth_speed;
    double smooth_acceleration;
    double last_seconds;
};

/* out must hold size + MAX_MESSAGE bytes. A zeroed corrector is ready to use. */
size_t correct(struct corrector *state, const uint8_t *in, size_t size, uint8_t *out, double seconds);
/* What a restarted helper continues from. state->known holds the values to store. */
void remember(struct corrector *state, const struct remembered *stored);
int worth_storing(const struct remembered *known, const struct remembered *stored);
size_t corrector_size(void);
