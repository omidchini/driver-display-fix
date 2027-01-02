#include "night.h"
#include <ctype.h>
#include <stdio.h>
#include <string.h>

enum { NIGHT_PICTURES = 50108, NIGHT_NEEDLES = 20 };
static const char DAY[] = "/Day/", NIGHT[] = "/Night/";

static void name_twin(const char *day, char *night, size_t size) {
    const char *folder = strstr(day, DAY);
    if (folder) snprintf(night, size, "%.*s%s%s", (int)(folder - day), day, NIGHT, folder + strlen(DAY));
    else snprintf(night, size, "%s", day);
}

static void change_pictures(const struct maker *maker, void *screen, const char *written, bool night) {
    char word[128], picture[sizeof word + 2] = "";
    int id;
    for (int length; sscanf(written, "%127s%n", word, &length) == 1; written += length) {
        if (!isdigit((unsigned char)*word)) {
            if (night) name_twin(word, picture, sizeof picture);
            else strcpy(picture, word);
        } else if (sscanf(word, "%d", &id) == 1) {
            void *part = maker->find_part(screen, id);
            if (part) maker->set_picture(part, picture);
        }
    }
}

static void change_needle(const struct maker *maker, void *screen, void **needle, int id, bool night) {
    void *twin = maker->find_part(screen, night ? id + NIGHT_NEEDLES : id);
    if (!*needle || !twin || twin == *needle) return;
    maker->set_visible(twin, maker->is_visible(*needle));
    maker->set_visible(*needle, false);
    *needle = twin;
}

void change_light(struct extras *extras, const struct maker *maker, void *screen, bool night) {
    if (night == extras->night) return;
    extras->night = night;
    void *part = maker->find_part(screen, NIGHT_PICTURES);
    const struct maker_string *written = part ? maker->get_text(part) : NULL;
    if (!written || !written->text) return;
    change_pictures(maker, screen, written->text, night);
    void **needles[] = {&extras->speed_needle.part, &extras->power_needle.part, &extras->battery_needle.part, &extras->temperature_needle.part,
                        &extras->hour_hand.part, &extras->minute_hand.part, &extras->radar_beam, &extras->limit_stop.part, &extras->lit_stop.part, &extras->distance_needle.part,
                        &extras->power_wheels[0].part, &extras->power_wheels[1].part, &extras->speed_wheels[0].part, &extras->speed_wheels[1].part, &extras->range_needle.part, &extras->light_needle.part, &extras->rolling_wheel.part, &extras->tire_needle.part};
    for (size_t i = 0; i < sizeof needles / sizeof *needles; i++) change_needle(maker, screen, needles[i], SPEED_NEEDLE + (int)i, night);
    for (int i = 0; i < DISTANCE_WHEELS; i++) change_needle(maker, screen, &extras->distance_wheels[i].part, FIRST_DISTANCE_WHEEL + i, night);
}
