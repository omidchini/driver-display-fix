#pragma once
#include "maker.h"

enum { MOST_WHEELS = 7 };

/* A counter such as an odometer. Every wheel is a strip of numbers that slides behind a window as high as one number. */
struct wheels {
    void *strips[MOST_WHEELS];
    struct place places[MOST_WHEELS];
    double shown;
    bool running;
};

struct counter {
    int first_id, count;
    /* Where each wheel stands, 1.5 being halfway between 1 and 2. */
    void (*turn)(double value, int count, double *wheels);
    int numbers_on[MOST_WHEELS];
    double roll_seconds;
};

extern const struct counter ODOMETER, TRIP_COUNTER, RANGE_COUNTER, CLOCK, SPEED, BATTERY, OUTSIDE, SPEED_LIMIT, POWER_COUNTER;

/* Goes part of the way from shown to target, and all of it once they are close. */
double nearer(double shown, double target, double close, double gap, double seconds);
/* Whether the screen has every wheel of the counter. */
bool find_wheels(struct wheels *wheels, const struct counter *counter, const struct maker *maker, void *screen);
/* The value counts in steps of the last wheel. */
void roll(struct wheels *wheels, const struct counter *counter, const struct maker *maker, double value, double gap);
