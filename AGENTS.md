# Driver display fix: guide for AI agents

The full working knowledge of this repository: how the display works, how the correction and the looks work, what limits them,
and why things are the way they are. [README.md](README.md) is the short guide for people; keep both true to the current state.
Facts only: what is, and why; no history of how it got there.

## Rules for agents

- **Write to the display only with the owner's go-ahead for that exact step.** Reading is free. Try everything from memory
  first (`tools/trial.py`): a restart undoes it.
- **Never load controller firmware onto the display.** The version it runs is not available, and no way back is known.
- **On the car's CAN lines only listen, never send.** Nothing here touches the car.
- **The mileage may only be corrected to what the car itself sent, and never downwards.** No function that lets anyone choose
  a mileage. Falsifying mileage is forbidden (Austria: KFG section 24 paragraph 11; Germany: StVG section 22b, which also
  covers programs made for it).
- **Never commit anything of the maker**: programs, screens, pictures, or code translated from them. The same goes for finished
  looks in `build/`, because they contain the maker's pictures. Of the maker's program, write down only what our own program
  needs to work with it.
- **No brands in a look**: no names, logos or pictures of car makers, and no copy of a car maker's screen.
  Brand names appear only where they say which car or display this is for.
- **Do not work around the maker's protection.** The interface has a scrambled part; leave it alone, nothing here needs it.
- **Never commit** serial numbers, addresses, network names, real mileage or recordings. `captures/` and `local/` stay out of git.
- **Bugs:** write a failing test first, fix it to green, then put the bug back on purpose to prove the test catches it.
- **Commits:** with the repository's own git identity. Push only when the owner asks.

## Repository map

| Path | What it is |
|---|---|
| `helper/relay.c` | Sits on the serial line between controller and interface, passes everything on, stores mileage and tires |
| `helper/correct.c` | Changes the messages: battery, power, speed, mileage, tires. No input or output, so the tests load it on the PC |
| `helper/starter.c` | The library the interface loads: starts the relay, loads the font, stands in front of some interface functions |
| `helper/extras.c` | Fills the parts a look adds: needles, counters, fades. Calls the maker only through `struct maker` |
| `helper/trial.c` | Restarts the interface, and the whole display after 10 minutes unless told to keep it |
| `helper/relay_test.c` | Checks the relay on the display itself without the screen noticing |
| `tools/build_helper.py` | Builds the helper with Zig and writes the settings for memory, stick and each built look |
| `tools/trial.py` | Copies and starts a trial over ADB; steps `check`, `start`, `look`, `keep`, `stay`, `undo` |
| `tools/layout.py` | Reads and writes the maker's screen files (`.ftu`) |
| `tools/looks.py` | What every look needs: drawing with Chrome, placing, adding, hiding and silencing parts |
| `tools/plain.py` | The plain example look, a pattern for new ones |
| `tools/preview.py` | Draws a screen on the PC from its real files with example values |
| `tools/read_values.py` | Shows the values the controller sends, live or from a recording |
| `tools/find_display.py` | Waits for the display on the network and shows which ways in are open |

Not in git: `build/` (everything built), `captures/` (copies and recordings of the display), `firmware/`, `local/` (private
work, such as looks that are not meant to be shared).

## How the display works

| Part | What it does | Version here |
|---|---|---|
| Controller chip | Reads the car's CAN lines and sends finished values | 0.3.25 |
| Interface (FlyThings Linux, `/bin/zkgui`, started as service `zkswe`) | Draws the screen, Wi-Fi, updates | 1.0.7 UI02 |
| Phone link | CarPlay and Android Auto | 1.47.05 |

- **Way in:** ADB over Wi-Fi, port 5555, full rights. The connection drops often; disconnect, connect and try again. After a
  restart the display's Wi-Fi may stay unconnected until it is switched off and on in its settings.
- **Its shell is small:** no `grep`, `sleep`, `wc`, `md5sum` or `which`.
- **A picture of the real screen:** `adb pull /dev/fb0`, 600 x 1600 points with 4 bytes each (blue, green, red, unused); turn it
  by 90 degrees. It takes about 30 seconds.
- **Settings:** the interface looks for `EasyUI.cfg` in `/tmp`, `/mnt/usb1` (the stick), `/mnt/extsd` and then `/res/etc`.
  `startupLibPath` names the library to load, `resPath` the folder with the screens. That is the whole way in: our library loads
  the maker's `libzkgui.so` as a dependency, and nothing of the maker is changed on the display.

### The serial line

`/dev/ttyS1`, 460800 baud. A message is `55 AA`, a key byte, the command, two bytes of length, the payload and a checksum. From
the command on, every byte is shifted by the inverted key byte. `messages()` in `tools/read_values.py` is the reference.

| Command | Payload |
|---|---|
| 0x11 | Mileage in metres (bytes 0 to 3), range in miles (bytes 8 and 9) |
| 0x12 | Battery in percent (byte 3) |
| 0x15 | Four tire pressures in kilopascals, 2 bytes each, 0 until the car has driven |
| 0x18 | Power in hundredths of a dial step, -84 to 84 steps (bytes 0 to 3); speed in hundredths of km/h (bytes 4 to 7) and as digits (byte 8) |

### Why the values are wrong

Car software 2026.38.6.1 moved values inside the CAN messages the controller reads. The battery (message 0x33A) now sits at bit
20, 7 bits long. The rear power (0x266) sits at bits 41 to 51, signed, half a kilowatt per step. The controller still reads the old
places. Sources: the projects hypery11/flipper-tesla-fsd, ehoeve786/dashpilot, ehoeve786/canlens and lotech/binnacle. Not
confirmed with a recording from this car.

## The correction

- **Battery:** range in miles / `FULL_RANGE_MILES`. Over 117 readings of one car (39 to 80 %) it was never more than 1 point
  off. The number differs from car to car and falls as the battery ages.
- **Power:** from mass, rolling, air and the change of speed. The constants fit one car. The dial's numbers are the controller's
  steps, not kilowatts.
- **Speed:** with the drive system off, the controller sends 237 km/h and 0xFF as digits, which means "no value". Only when both
  disagree like this does the relay write 0. A real speed passes unchanged.
- **Mileage:** parked, the controller falls back to an old value. The relay shows the highest value the car sent, and believes
  a new one only after 3 steady messages. Stored in `/data/odometer` every kilometre.
- **Tires:** the last known value fills in for 0; stored when one differs by 5 kilopascals or more.
- **Phone address:** the maker's `/data/udhcpd.conf` sets the lease twice and the first, 30 seconds, wins. The starter
  comments out the short one.

If the relay cannot start, the starter leaves the line alone, and the display shows the maker's values.

## Starting from the stick

The stick needs `relay`, `starter.so`, `EasyUI.cfg` and, for a look, `<look>/ui/`. FAT32 with MBR; GPT was not tried. On a restart by
command the stick was ready after 2.24 s and the settings were read at 3.09 s, so there is about 0.8 s to spare. If the stick is
late, the display starts the maker's way. A start after the car has cut the power is not proven.

## Trials

`check` tests the relay in memory. `start` runs the correction from memory, `look` also copies a look to the stick. Both restart the
display after 10 minutes unless `keep` is given. `stay` changes the stick for good and keeps its old files in `before`; it needs a
stick that already holds the three files.

## Looks

A screen file is a short header and packed JSON. `Look.build` copies the maker's screens, draws our pictures, changes the parts
and packs the screens again, always from the owner's own copy of the maker's files.

**What must hold** (checked by `tests/test_look.py`):

- Every part of the maker keeps its id. The interface finds parts by id, and a missing one can crash it. A part that is not
  wanted gets hidden, or silenced (`silence`) if the interface shows it again and again.
- Our own parts use the ids in `FILLED_BY_THE_HELPER` and `NEEDLES` in `tools/looks.py`; the same numbers stand in
  `helper/extras.c`.
- The interface swipes whole pages and places the brake sign itself at (125, 167). What must not move goes on the fixed layer
  (`keep_in_place`).
- The interface turns only its own speed needle, and only on the full-width screens. The helper turns the others.
- The function that writes the tire pressure has to answer whether a tire has a warning. Without the answer, the empty tire
  page covers the open doors.

**The three screens:** `daymode` and `nightmode` (1600 x 600), and `phonelink`, the 576 points wide panel beside Android Auto or CarPlay.

**The sidebar** that is swiped in from the right is `navibar` (140 points wide): four buttons for dials, phone, camera (hidden) and
settings. It can be redrawn like any screen, but no look here does it yet. Its `navibar::onClick` is bound by name, as the
`onCreate` functions the starter already stands in front of are, so a button of our own is possible. Not built or tried.

**The car's values** as the interface keeps them: the offsets in the `CAR_` list at the top of `helper/extras.c`. The range is in
miles and the trip in metres, whatever unit is shown.

**The example, `tools/plain.py`:** redraws the two full-width screens and leaves the panel as the maker built it. It shows each step
once: a background, values written with pictures (`signs`), values written with the font (`text`), hidden parts, and two parts of
our own that the helper fills (`add` with `Power` and `Charging`).

**Making a new look:**

1. Copy `tools/plain.py` to `tools/<name>.py` and use `Look("<name>")` and a folder `<name>/` for its pictures.
2. Draw every picture as a piece of web page in `drawings()`; Chrome turns them into files.
3. Place the parts in `build()`. `parts(screen)` gives every part of the maker by name.
4. Copy the class `Plain` in `tests/test_look.py` for it; `added` names the parts of our own on each screen.
5. Check it with `tools/preview.py`: it needs a file with example values, as `{"TextViewSpeed2": {"visible": true, "text": "48"}}`.
6. Run `tools/build_helper.py`, which writes the settings for every built look, then
   `python tools/trial.py <adb program> <display address> look <name>`.

**Needles:** a part with `pointerPic`, `pointerSize`, `fixedPoint` (the hub in the picture), `rotationPoint` (the hub in the part) and
`startAngle` (where it rests). Copy the maker's `Pointer_Speed` and use an id from `NEEDLES`. Parts are drawn in the order of the number
at the end of their key, so needles need the highest ones. `show_needles` in `helper/extras.c` sets how far each one turns.

**On the real panel:** this display shows green about 1.5 times and blue about 2.4 times too strong compared with red, measured on
photos. Mix pictures warmer to make up for it. The steering wheel can hide the lower edge.

## Tests

    .venv\Scripts\python -m unittest discover -s tests

They compile `correct.c` and `extras.c` for the PC. Tests that need the maker's files look for them in
`captures/2026-12-26_first/` and skip without them: the screens in `res/ui`, the interface library in `res/lib`, `libeasyui.so` in
`rootfs`. A green run without these files says nothing about the looks.

## Not known

- Whether another display or car variant works.
- Whether Android Auto restarts less often over a long drive.
- The other versions of the controller, and whether it would accept a changed program.
