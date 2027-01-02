#pragma once
#include "maker.h"

enum { MOST_WHEELS = 7 };

/* A strip of numbers that slides behind a window as high as one number. */
struct strip {
    void *part;
    struct place place;
    int light;
};

/* A counter such as an odometer. With a second strip for every wheel, numbers fade from one to the next instead of rolling,
   or, on flaps, the second strip shows them falling to the number below. */
struct wheels {
    struct strip strips[MOST_WHEELS];
    struct fading {
        struct strip *stays, *goes;
        int number;
        double share;
    } fading[MOST_WHEELS];
    struct strip second_strips[MOST_WHEELS];
    bool fades;
    /* How strongly numbers that fade shine, from 0 to 1. */
    double strength;
    /* On flaps, every number is followed by the pictures of it falling to the next one. A strip then stands still at one of them. */
    int flaps;
    bool fall_both_ways;
    /* The number a card is falling to. It falls to the end before the next one starts. */
    double falls_to;
    double shown;
    bool running;
};

struct counter {
    int first_id, count, window_id;
    /* Where each wheel stands, 1.5 being halfway between 1 and 2. */
    void (*turn)(double value, int count, double *wheels);
    int numbers_on[MOST_WHEELS];
    double roll_seconds;
    /* How long a card falls, if not as long as on most counters. */
    double fall_seconds;
};

extern const struct counter ODOMETER, TRIP_COUNTER, RANGE_COUNTER, CLOCK, SPEED, LIT_SPEED, BATTERY, LIT_BATTERY, OUTSIDE, LIT_OUTSIDE, SPEED_LIMIT, POWER_COUNTER, LIT_POWER, DISTANCE_NUMBER, LIGHT_COUNTER, TIRE_COUNTER;

/* Goes part of the way from shown to target, and all of it once they are close. */
double nearer(double shown, double target, double close, double gap, double seconds);
/* Whether the screen has every wheel of the counter. */
bool find_wheels(struct wheels *wheels, const struct counter *counter, const struct maker *maker, void *screen);
/* The value counts in steps of the last wheel. */
void roll(struct wheels *wheels, const struct counter *counter, const struct maker *maker, double value, double gap);
/* How strongly the strips of a counter shine that lies over another one. */
void shine(const struct wheels *wheels, const struct counter *counter, const struct maker *maker, uint8_t alpha);
/* For wheels that lie over others that roll, and have to stand exactly as they do. */
void turn_alike(struct wheels *wheels, const struct counter *counter, const struct maker *maker, const struct wheels *others);
