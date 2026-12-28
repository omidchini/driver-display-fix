#pragma once
#include "extras.h"

/* One screen serves day and night, and the maker's program changes only its background. A look names the rest in a hidden part:
   each picture in a folder "Day", followed by the ids of its parts. Its twin has the same name in the folder "Night".
   A needle cannot change its picture, so it has a twin of its own. */
void change_light(struct extras *extras, const struct maker *maker, void *screen, bool night);
