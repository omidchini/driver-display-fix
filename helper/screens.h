#pragma once
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

/* What the display and the tests bring along: zlib's uncompress and compress, and how to link a file and make a folder. */
struct platform {
    int (*unpack)(uint8_t *to, unsigned long *size, const uint8_t *from, unsigned long from_size);
    int (*pack)(uint8_t *to, unsigned long *size, const uint8_t *from, unsigned long from_size);
    int (*link)(const char *file, const char *name);
    int (*make_folder)(const char *name);
};

/* The stick holds only what is ours: pictures, and for each screen what differs from the maker's.
 * This puts them together with the maker's own files, which every display has, in one folder made of links. Whatever was in that folder goes.
 * If one of the maker's screens is not the one we know, the folder shows the maker's look and the answer is false. */
bool gather_screens(const struct platform *platform, const char *makers, const char *ours, const char *into);

bool checksum_of(const char *path, uint32_t *size, uint32_t *sum);
