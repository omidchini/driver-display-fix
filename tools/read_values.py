"""Shows the car values the controller chip sends to the display's interface program. Reads only.

The display's own numbers may freeze while this runs, because both read the same line.

Usage: python tools/read_values.py <adb program> <display address> [seconds]
       python tools/read_values.py <recording>
"""
import subprocess
import sys

HEADER = b"\x55\xaa"
HEADER_LENGTH = 6
INTERFACE_LINE = "/dev/ttyS1"


def from_adb(recording):
    """This display's ADB turns every line end into three bytes."""
    return recording.replace(b"\r\r\n", b"\n")


def messages(data):
    """(command, payload) of every message whose checksum is right.

    The line itself turns 0x0D into 0x0A, so a message holding 0x0D fails its checksum and is skipped.
    """
    start = data.find(HEADER)
    while start >= 0 and start + HEADER_LENGTH < len(data):
        key = ~data[start + 2] & 0xFF
        command, high, low = ((byte - key) & 0xFF for byte in data[start + 3:start + HEADER_LENGTH])
        end = start + HEADER_LENGTH + (high << 8 | low)
        plain = bytes([*HEADER, key, command, high, low]) + bytes(
            (byte - key) & 0xFF for byte in data[start + HEADER_LENGTH:end])
        intact = end < len(data) and (data[end] - key) & 0xFF == sum(plain) & 0xFF
        if intact:
            yield command, plain[HEADER_LENGTH:]
        start = data.find(HEADER, end + 1 if intact else start + 1)


def values(data):
    for command, payload in messages(data):
        if command == 0x18:
            yield "power", int.from_bytes(payload[:4], "big", signed=True) / 100
        elif command == 0x11:
            yield "odometer_km", int.from_bytes(payload[:4], "big") / 1000
            yield "range_miles", int.from_bytes(payload[8:10], "big")
        elif command == 0x12:
            yield "battery_percent", payload[3]


def record(adb, address, seconds):
    command = [adb, "-s", f"{address}:5555", "shell", f"cat {INTERFACE_LINE}"]
    try:
        return subprocess.run(command, stdout=subprocess.PIPE, timeout=seconds).stdout
    except subprocess.TimeoutExpired as stopped:
        return stopped.stdout or b""


def main(arguments):
    if len(arguments) == 1:
        with open(arguments[0], "rb") as file:
            recording = file.read()
    else:
        recording = record(arguments[0], arguments[1], float(arguments[2]) if len(arguments) > 2 else 10)
    last = {}
    for name, value in values(from_adb(recording)):
        if last.get(name) != value:
            print(name, value)
            last[name] = value


if __name__ == "__main__":
    main(sys.argv[1:])
