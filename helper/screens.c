#include "screens.h"
#include <dirent.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>
#include <unistd.h>

#define SCREEN ".ftu"
#define CHANGES ".changes"
#define CHANGED ".changed"

/* A screen: start, three sizes, in the maker's some more bytes, the packed text and the end. The first size says where the text starts. */
#define START "ZKSW\xaa\x55"
#define END "\x55\xaaZKSW"

enum { MARK = 6, SIZES = 12, BEFORE_TEXT = MARK + SIZES, COUNTED_BEFORE = 8, COUNTED_TEXT = 8, COUNTED_PACKED = 16 };
enum { LONGEST_PATH_HERE = 512, MOST_BYTES = 4 << 20 };

struct bytes {
    uint8_t *data;
    size_t size;
};

struct changes {
    uint32_t size_before, sum_before, size_after, sum_after;
};

/* This much of the maker's text from this place on, and then so many bytes of ours. */
struct piece {
    uint32_t from, copied, own;
};

static struct bytes read_file(const char *path) {
    struct bytes read = {0};
    FILE *file = fopen(path, "rb");
    if (!file) return read;
    if (!fseek(file, 0, SEEK_END)) {
        long size = ftell(file);
        rewind(file);
        if (size > 0 && size <= MOST_BYTES && (read.data = malloc((size_t)size))) read.size = fread(read.data, 1, (size_t)size, file);
    }
    fclose(file);
    return read;
}

static uint32_t add_to_sum(uint32_t sum, const uint8_t *data, size_t size) {
    sum = ~sum;
    while (size--) {
        sum ^= *data++;
        for (int bit = 0; bit < 8; bit++) sum = sum >> 1 ^ (sum & 1 ? 0xEDB88320u : 0);
    }
    return ~sum;
}

static bool is(struct bytes text, uint32_t size, uint32_t sum) { return text.data && text.size == size && add_to_sum(0, text.data, text.size) == sum; }

bool checksum_of(const char *path, uint32_t *size, uint32_t *sum) {
    uint8_t part[4096];
    FILE *file = fopen(path, "rb");
    if (!file) return false;
    *size = *sum = 0;
    for (size_t read; (read = fread(part, 1, sizeof part, file)) > 0; *size += (uint32_t)read) *sum = add_to_sum(*sum, part, read);
    bool whole = !ferror(file);
    fclose(file);
    return whole;
}

static struct bytes unpack_screen(const struct platform *platform, struct bytes file, uint32_t size) {
    struct bytes text = {0};
    uint32_t before;
    if (file.size < BEFORE_TEXT + MARK || memcmp(file.data, START, MARK)) return text;
    memcpy(&before, file.data + MARK, sizeof before);
    if (before < BEFORE_TEXT - COUNTED_BEFORE || before > file.size - MARK - COUNTED_BEFORE) return text;
    const size_t start = before + COUNTED_BEFORE;
    unsigned long unpacked = size;
    text.data = malloc((size_t)size + 1);
    if (text.data && !platform->unpack(text.data, &unpacked, file.data + start, (unsigned long)(file.size - start - MARK))) text.size = unpacked;
    return text;
}

static struct bytes change(struct bytes text, struct bytes ours, uint32_t size) {
    struct bytes changed = {malloc((size_t)size + 1), 0};
    struct piece piece;
    for (size_t at = sizeof(struct changes); changed.data && at + sizeof piece <= ours.size; at += piece.own) {
        memcpy(&piece, ours.data + at, sizeof piece);
        at += sizeof piece;
        bool fits = piece.from <= text.size && piece.copied <= text.size - piece.from && piece.own <= ours.size - at && (uint64_t)changed.size + piece.copied + piece.own <= size;
        if (!fits) break;
        memcpy(changed.data + changed.size, text.data + piece.from, piece.copied);
        memcpy(changed.data + changed.size + piece.copied, ours.data + at, piece.own);
        changed.size += piece.copied + piece.own;
    }
    return changed;
}

static bool write_screen(const struct platform *platform, struct bytes text, const char *path) {
    unsigned long size = (unsigned long)(text.size + text.size / 500 + 64);
    uint8_t *packed = malloc(size);
    FILE *file = packed && !platform->pack(packed, &size, text.data, (unsigned long)text.size) ? fopen(path, "wb") : NULL;
    bool written = false;
    if (file) {
        const uint32_t sizes[] = {BEFORE_TEXT - COUNTED_BEFORE, (uint32_t)text.size + COUNTED_TEXT, (uint32_t)size + COUNTED_PACKED};
        written = fwrite(START, 1, MARK, file) == MARK && fwrite(sizes, 1, SIZES, file) == SIZES && fwrite(packed, 1, size, file) == size && fwrite(END, 1, MARK, file) == MARK;
        written = !fclose(file) && written;
    }
    free(packed);
    return written;
}

static bool change_screen(const struct platform *platform, const char *makers, const char *changes, const char *into) {
    struct bytes ours = read_file(changes), file = read_file(makers), text = {0}, changed = {0};
    struct changes about;
    bool done = false;
    if (ours.size >= sizeof about && file.data) {
        memcpy(&about, ours.data, sizeof about);
        if (about.size_before <= MOST_BYTES && about.size_after <= MOST_BYTES) text = unpack_screen(platform, file, about.size_before);
        if (is(text, about.size_before, about.sum_before)) changed = change(text, ours, about.size_after);
        done = is(changed, about.size_after, about.sum_after) && write_screen(platform, changed, into);
    }
    free(ours.data), free(file.data), free(text.data), free(changed.data);
    return done;
}

static bool join(char *path, const char *folder, const char *name, const char *ending) {
    return snprintf(path, LONGEST_PATH_HERE, "%s/%s%s", folder, name, ending) < LONGEST_PATH_HERE;
}

/* Answers the name without the ending in its length, or 0 if it ends otherwise. */
static size_t length_before(const char *name, const char *ending) {
    size_t length = strlen(name), end = strlen(ending);
    return length > end && !strcmp(name + length - end, ending) ? length - end : 0;
}

/* What is linked stays where it is: this removes only the link. */
static void remove_everything(const char *path) {
    char name[LONGEST_PATH_HERE];
    if (!remove(path)) return;
    DIR *folder = opendir(path);
    if (!folder) return;
    for (struct dirent *entry; (entry = readdir(folder));)
        if (strcmp(entry->d_name, ".") && strcmp(entry->d_name, "..") && join(name, path, entry->d_name, "")) remove_everything(name);
    closedir(folder);
    rmdir(path);
}

static bool is_folder(const char *path) {
    struct stat about;
    return !stat(path, &about) && S_ISDIR(about.st_mode);
}

/* Every link takes memory, so a folder that the other side does not have becomes a single one. */
static bool link_everything(const struct platform *platform, const char *from, const char *other, const char *into) {
    char file[LONGEST_PATH_HERE], name[LONGEST_PATH_HERE], same[LONGEST_PATH_HERE] = "";
    DIR *folder = opendir(from);
    if (!folder) return false;
    platform->make_folder(into);
    bool all = true;
    for (struct dirent *entry; (entry = readdir(folder));) {
        if (*entry->d_name == '.' || length_before(entry->d_name, CHANGES)) continue;
        if (!join(file, from, entry->d_name, "") || !join(name, into, entry->d_name, "") || (other && !join(same, other, entry->d_name, ""))) {
            all = false;
        } else if (is_folder(file) && other && is_folder(same)) {
            all &= link_everything(platform, file, same, name);
        } else {
            remove(name);
            all &= !platform->link(file, name);
        }
    }
    closedir(folder);
    return all;
}

/* All or none: the screens belong together. First every changed screen is written beside its place, then each moves there. */
static bool for_every_change(const struct platform *platform, const char *makers, const char *ours, const char *into, bool move) {
    char screen[LONGEST_PATH_HERE], changes[LONGEST_PATH_HERE], changed[LONGEST_PATH_HERE], place[LONGEST_PATH_HERE], name[128];
    DIR *folder = opendir(ours);
    if (!folder) return false;
    int found = 0;
    bool all = true;
    for (struct dirent *entry; all && (entry = readdir(folder));) {
        size_t length = length_before(entry->d_name, CHANGES);
        if (!length) continue;
        found++;
        all = snprintf(name, sizeof name, "%.*s", (int)length, entry->d_name) < (int)sizeof name && join(screen, makers, name, SCREEN) && join(changes, ours, entry->d_name, "") && join(changed, into, name, CHANGED)
              && join(place, into, name, SCREEN);
        if (all && move) {
            remove(place);
            all = !rename(changed, place);
        } else if (all) {
            all = change_screen(platform, screen, changes, changed);
        }
    }
    closedir(folder);
    return all && found;
}

bool gather_screens(const struct platform *platform, const char *makers, const char *ours, const char *into) {
    remove_everything(into);
    link_everything(platform, makers, ours, into);
    return ours && for_every_change(platform, makers, ours, into, false) && for_every_change(platform, makers, ours, into, true) && link_everything(platform, ours, makers, into);
}
