/* A message of the controller chip: 55 AA, a key, the command, two bytes of length, the payload and a checksum. */
#pragma once
#include <stddef.h>
#include <stdint.h>

enum { HEADER = 6, RANGE = 0x11, BATTERY = 0x12, GEAR = 0x14, TIRE_PRESSURE = 0x15, POWER_AND_SPEED = 0x18 };

uint32_t read_big(const uint8_t *bytes, int count, uint8_t key);
void write_big(uint8_t *bytes, int count, uint32_t value, uint8_t key);
uint8_t checksum(const uint8_t *message, size_t payload_size, uint8_t key);
