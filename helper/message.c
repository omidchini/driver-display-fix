#include "message.h"

uint32_t read_big(const uint8_t *bytes, int count, uint8_t key) {
    uint32_t value = 0;
    while (count--) value = value << 8 | (uint8_t)(*bytes++ - key);
    return value;
}

void write_big(uint8_t *bytes, int count, uint32_t value, uint8_t key) {
    while (count--) *bytes++ = (uint8_t)(value >> (8 * count)) + key;
}

uint8_t checksum(const uint8_t *message, size_t payload_size, uint8_t key) {
    uint8_t sum = 0x55 + 0xAA + key;
    for (size_t i = 3; i < HEADER + payload_size; i++) sum += (uint8_t)(message[i] - key);
    return sum + key;
}
