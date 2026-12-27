"""Tries the helper on the display over ADB. A restart of the display undoes it, only the small odometer file stays.

Usage: python tools/trial.py <adb program> <display address> check   copies the helper to memory and tests it there,
                                                                     the screen does not notice
       python tools/trial.py <adb program> <display address> start   loads the helper from memory, the screen restarts
       python tools/trial.py <adb program> <display address> look    copies our own look to the stick and starts with it,
                                                                     the settings on the stick stay as they are
       python tools/trial.py <adb program> <display address> keep    stops the automatic restart after 10 minutes
       python tools/trial.py <adb program> <display address> stay    makes the stick start with our own look from now on,
                                                                     its old files stay on it in the folder before
       python tools/trial.py <adb program> <display address> undo    restarts the display, everything is as before

The steps look and stay take the name of a look at the end, plain if there is none.
"""
import pathlib
import subprocess
import sys

BUILD = pathlib.Path(__file__).resolve().parent.parent / "build"
KEEP = "/tmp/keep"
STICK = "/mnt/usb1"
ON_THE_STICK = "relay starter.so EasyUI.cfg"
STEPS = {
    "check": "/tmp/check/relay_test /tmp/check/relay /tmp/test_line",
    "start": f"/tmp/trial {KEEP}",
    "look": f"/tmp/trial {KEEP}",
    "keep": f"touch {KEEP}",
    "stay": "sync",
    "undo": "sync; reboot",
}


def main(adb, address, step, look="plain"):
    settings = {"start": BUILD, "look": BUILD / look / BUILD.name}

    def run(*arguments):
        return subprocess.run([adb, *arguments], check=True, timeout=240)

    device = ["-s", f"{address}:5555"]
    run("connect", f"{address}:5555")
    if step == "check":
        run(*device, "shell", "mkdir -p /tmp/check")
        for program in ("relay", "relay_test"):
            run(*device, "push", str(BUILD / program), f"/tmp/check/{program}")
            run(*device, "shell", f"chmod 755 /tmp/check/{program}")
    if step == "look":
        run(*device, "shell", f"mkdir -p {STICK}/{look}")
        run(*device, "push", str(BUILD / look / "ui"), f"{STICK}/{look}/")
    if step == "stay":
        run(*device, "shell", f"cd {STICK} && mkdir -p before && cp {ON_THE_STICK} before/")
        for part in (BUILD / "relay", BUILD / "starter.so", BUILD / look / "stick" / "EasyUI.cfg"):
            run(*device, "push", str(part), f"{STICK}/{part.name}")
    if step in settings:
        for part in (BUILD / "trial", BUILD / "relay", BUILD / "starter.so", settings[step] / "EasyUI.cfg"):
            run(*device, "push", str(part), f"/tmp/{part.name}.new")
            run(*device, "shell", f"chmod 755 /tmp/{part.name}.new; mv -f /tmp/{part.name}.new /tmp/{part.name}")
    run(*device, "shell", STEPS[step])


if __name__ == "__main__":
    main(*sys.argv[1:])
