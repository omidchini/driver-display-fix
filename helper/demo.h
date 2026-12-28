#pragma once
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

struct demo {
    bool running, over;
    double start;
};

/* Moves needles and numbers of a parked car, to look at them without driving. messages is what the relay passes on.
 * The odometer always stays what the car sent. Ends for good once the car leaves park or moves. */
void move_everything(struct demo *demo, uint8_t *messages, size_t size, double seconds);
size_t demo_size(void);
