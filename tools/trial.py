"""Tries the helper on the display over ADB. A restart of the display undoes it, only the small odometer file stays.

Usage: python tools/trial.py <adb program> <display address> check   copies the helper to memory and tests it there,
                                                                     the screen does not notice
       python tools/trial.py <adb program> <display address> start   loads the helper from memory, the screen restarts
       python tools/trial.py <adb program> <display address> look    copies our own looks to the folder trial on the stick and starts with the first,
                                                                     the settings on the stick stay as they are
       python tools/trial.py <adb program> <display address> demo    like look, and moves needles and numbers while the car is
                                                                     parked. The odometer keeps its true value
       python tools/trial.py <adb program> <display address> colours [brightness contrast hue saturation]
                                                                     shows or changes the panel's colours, each 0 to 100
       python tools/trial.py <adb program> <display address> keep    stops the automatic restart after 10 minutes
       python tools/trial.py <adb program> <display address> stay    makes the stick start with our own look from now on,
                                                                     its old files stay on it in the folder before
       python tools/trial.py <adb program> <display address> undo    restarts the display, everything is as before

The steps look, demo and stay take the names of looks at the end, plain if there is none. With several, the sidebar can switch.
"""
import pathlib
import subprocess
import sys

from build_helper import OWN_NUMBERS, SCREENS, STICK, TRIAL

BUILD = pathlib.Path(__file__).resolve().parent.parent / "build"
KEEP = "/tmp/keep"
ON_THE_STICK = "relay starter.so EasyUI.cfg"
STEPS = {
    "check": "/tmp/check/relay_test /tmp/check/relay /tmp/test_line",
    "start": f"/tmp/trial {KEEP}",
    "look": f"/tmp/trial {KEEP}",
    "demo": f"/tmp/trial {KEEP}",
    "colours": "/tmp/colours",
    "keep": f"touch {KEEP}",
    "stay": "sync",
    "undo": "sync; reboot",
}


def main(adb, address, step, *names):
    looks = names or ("plain",)
    with_look = pathlib.Path("looks", f"{looks[0]}.cfg")
    settings = {"start": BUILD / "EasyUI.cfg", "look": BUILD / with_look, "demo": BUILD / with_look}

    def run(*arguments):
        return subprocess.run([adb, *arguments], check=True, timeout=240)

    device = ["-s", f"{address}:5555"]

    def put(source, target):
        """The connection drops often, so a copy takes its place only once it is whole. The last one stays beside it."""
        run(*device, "shell", f"rm -rf {target}.new")
        run(*device, "push", str(source), f"{target}.new")
        run(*device, "shell", f"chmod 755 {target}.new; rm -rf {target}.old; mv {target} {target}.old; mv {target}.new {target}")

    run("connect", f"{address}:5555")
    def put_all(folder, target, names):
        for name in (*names, "colours", *(numbers for numbers in OWN_NUMBERS if (folder / numbers).exists())):
            put(folder / name, f"{target}/{name}")

    if step == "check":
        run(*device, "shell", "mkdir -p /tmp/check")
        for program in ("relay", "relay_test"):
            put(BUILD / program, f"/tmp/check/{program}")
    if step == "colours":
        put(BUILD / "colours", "/tmp/colours")
        run(*device, "shell", " ".join((STEPS[step], *map(str, map(int, names)))))
        return
    def put_screens(target):
        for look in looks:
            run(*device, "shell", f"mkdir -p {target}/{SCREENS}")
            put(BUILD / "stick" / SCREENS / look, f"{target}/{SCREENS}/{look}")

    if step in ("look", "demo"):
        put_screens(TRIAL)
    if step == "stay":
        put_screens(STICK)
        run(*device, "shell", f"cd {STICK} && mkdir -p before && cp {ON_THE_STICK} before/")
        put_all(BUILD / "stick", STICK, ("relay", "starter.so", "looks"))
        put(BUILD / "stick" / with_look, f"{STICK}/EasyUI.cfg")
    if step in settings:
        put_all(BUILD, "/tmp", ("looks", "trial", "restart", "starter.so"))
        put(BUILD / ("demo" if step == "demo" else "relay"), "/tmp/relay")
        put(settings[step], "/tmp/EasyUI.cfg")
    run(*device, "shell", STEPS[step])


if __name__ == "__main__":
    main(*sys.argv[1:])
