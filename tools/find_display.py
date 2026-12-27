"""Waits for the display on the home network and shows which ways in are open. Connects only, sends nothing.

Usage: python tools/find_display.py <display address> [minutes to wait]
"""
import concurrent.futures
import socket
import sys
import time

WAYS_IN = {5555: "ADB over Wi-Fi", 22: "SSH", 23: "Telnet", 80: "web page", 8080: "web page"}
ANSWER_SECONDS = 2


def answer(address, port, seconds=ANSWER_SECONDS):
    """'open', 'refused' (the device is there, the port is closed) or 'silent'."""
    try:
        with socket.create_connection((address, port), seconds):
            return "open"
    except ConnectionRefusedError:
        return "refused"
    except OSError:
        return "silent"


def answers(address, ports=WAYS_IN):
    with concurrent.futures.ThreadPoolExecutor(len(ports)) as pool:
        return dict(zip(ports, pool.map(lambda port: answer(address, port), ports)))


def main(address, minutes):
    deadline = time.monotonic() + minutes * 60
    while True:
        found = answers(address)
        if set(found.values()) != {"silent"}:
            for port, result in found.items():
                print(f"{WAYS_IN[port]} ({port}): {result}")
            return 0
        if time.monotonic() > deadline:
            print("No answer. Is the car awake, the display on the Wi-Fi, and the address right?")
            return 1
        time.sleep(1)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 10))
