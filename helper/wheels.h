#pragma once
#include "maker.h"

enum { MOST_WHEELS = 7 };

/* A strip of numbers that slides behind a window as high as one number. */
struct strip {
    void *part;
    struct place place;
    int light;
};

/* A counter such as an odometer. With a second strip for every wheel, numbers fade from one to the next instead of rolling. */
struct wheels {
    struct strip strips[MOST_WHEELS];
    struct fading {
        struct strip *stays, *goes;
        int number;
        double share;
    } fading[MOST_WHEELS];
    struct strip second_strips[MOST_WHEELS];
    bool fades;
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

extern const struct counter ODOMETER, TRIP_COUNTER, RANGE_COUNTER, CLOCK, SPEED, BATTERY, OUTSIDE, SPEED_LIMIT, POWER_COUNTER, DISTANCE_NUMBER;

/* Goes part of the way from shown to target, and all of it once they are close. */
double nearer(double shown, double target, double close, double gap, double seconds);
/* Whether the screen has every wheel of the counter. */
bool find_wheels(struct wheels *wheels, const struct counter *counter, const struct maker *maker, void *screen);
/* The value counts in steps of the last wheel. */
void roll(struct wheels *wheels, const struct counter *counter, const struct maker *maker, double value, double gap);
