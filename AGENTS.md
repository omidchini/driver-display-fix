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
  looks in `build/`, because they contain the maker's pictures; what `tools/package.py` packs holds none. Of the maker's program, write down only what our own program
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
| `helper/power.h` | How many kilowatts one step of the controller's dial stands for |
| `helper/message.c` | Reads and writes the controller's messages |
| `helper/demo.c` | Moves needles and numbers while the car is parked, for a trial |
| `helper/starter.c` | The library the interface loads: starts the relay, loads the font, stands in front of some interface functions |
| `helper/themes.c` | Finds the looks on the stick and shows a tile for each in the sidebar, page by page. The switch itself is in the starter |
| `helper/screens.c` | Puts a look together on the display, from the maker's files there and our own part on the stick |
| `helper/interface.c`, `restart.c` | Restarts the display's interface; the trial uses it too |
| `helper/extras.c`, `wheels.c` | Fill the parts a look adds: gliding needles, clock hands, sliding strips, open doors, the following distance, bars, and counters whose numbers roll or fade. They call the maker only through `struct maker` in `maker.h` |
| `helper/night.c` | Gives our parts beside the phone their pictures for the night, and back |
| `helper/phone_window.c` | Reads where a look wants the phone's picture, and gives the phone link that place and size |
| `helper/trial.c` | Restarts the interface, and the whole display after 10 minutes unless told to keep it |
| `helper/colours.c`, `colour_numbers.c` | Shows and sets the panel's brightness, contrast, hue, saturation and colour table, by hand or while the interface starts |
| `helper/relay_test.c` | Checks the relay on the display itself without the screen noticing |
| `tools/build_helper.py` | Builds the helper with Zig, and fills `build/stick/`: settings, programs, and our own part of each built look |
| `tools/changes.py` | Takes out of a built look what is ours: pictures, and what differs in each screen |
| `tools/package.py` | Packs the zip for a release, with the steps for people and the licences |
| `tools/trial.py` | Copies and starts a trial over ADB; steps `check`, `start`, `look`, `demo`, `keep`, `stay`, `undo` |
| `tools/layout.py` | Reads and writes the maker's screen files (`.ftu`) |
| `tools/looks.py` | What every look needs: drawing with Chrome, placing, adding, hiding and silencing parts |
| `tools/plain.py` | The plain example look, a pattern for new ones |
| `tools/sidebar.py` | The sidebar for every look; on its own it builds `original`, the maker's look with that sidebar, and the entry `random` |
| `tools/preview.py` | Draws a screen on the PC from its real files with example values |
| `tools/fill.py` | The same, but lets the real helper fill the screen from the car's values given, such as `speed=87 doors=128`, or `light=night` for the screen beside the phone. `distance_set_to=5` shows what comes when the distance is changed, `tires=230,290,290,290` a flat tire, `tires=270,290,290,290` a soft one, and `driven=125` the sign for a break after that many minutes |
| `tools/film.py` | Films a look during a made-up trip: doors, distances, driving, braking, day and night. Such a film shows pictures of the maker wherever the look keeps them |
| `designs/vintage.py`, `vintage_pictures.py`, `vintage_lettering.py`, `walnut.jpg` | The look with wood and round dials, after American cars of the late 1960s. Its gears, lamps and colours serve the others too |
| `designs/deco.py` | The look after Art Deco halls and radios of the 1930s, with the font Saira |
| `designs/cockpit.py` | The look after aircraft instruments of the 1950s, with the font Saira |
| `designs/tubes.py` | The look with glowing number tubes, after laboratory instruments of the 1970s, with the font Saira |
| `designs/bulb.py` | Its glass bulbs, followed ray by ray through the glass: a grid in front, ten wires, a metal shell behind |
| `designs/atlas.py` | The look with brass instruments on an old star chart, with the font EB Garamond |
| `designs/moon.py`, `moon_colour.jpg`, `moon_heights.png` | The real moon in every phase. Colour and heights come from the CGI Moon Kit of NASA's Scientific Visualization Studio, which has to be named as the source |
| `designs/jukebox.py` | The look after jukeboxes of the 1950s, with the fonts Rokkitt and Josefin Sans |
| `designs/chronograph.py` | The look with three steel watches on leather, with the fonts Josefin Sans and Saira |
| `designs/bridge.py` | The look after the wheelhouse of an old ship, with the fonts EB Garamond and Josefin Sans |
| `designs/steam.py` | The look after the footplate of a steam engine, with the fonts Rokkitt and Saira |
| `designs/station.py` | The look after an old railway station with flipping cards, with the font Saira |
| `designs/bullet.py` | The look after the driver's desk of an early bullet train, with the font Saira |
| `designs/submarine.py` | The look after the control room of a submarine, with the font Saira |
| `designs/stealth.py` | The look after the panel of a stealth jet: two towers for speed and power, whose numbers run behind a ring, with the font Saira |
| `designs/wire_car.py` | A car of no make in thin lines, seen from behind and above, whose doors and lids open. `stealth` shows it in place of the speed |
| `designs/carbon.py` | The look after sports cars of the 1990s, with carbon, silver dials that are lit green from behind at night, and liquid crystal displays, with the font Saira |
| `designs/skeleton.py` | The look after a watch without a back, whose wheels turn, with the font Saira |
| `designs/digital.py` | The look after the green fluorescent dashboards of the 1980s, whose hill of bars shows the power, with the font Saira |
| `designs/amber.py` | The look after amber digital dashboards of the 1980s, with the font Saira |
| `designs/tourer.py` | The look after a large British saloon: light dials in bronze rings, lit from behind at night, with the font Saira |
| `designs/bronze.py` | The look after sports cars that show their mechanics, with light dials, with the fonts Saira and EB Garamond |
| `designs/turbine.py` | The look after a show car with three deep tubes, with the font Saira |
| `designs/boulevard.py` | The look after an American front-wheel-drive car of 1937, with turned metal and cream fields, with the fonts Josefin Sans and Rokkitt |
| `designs/dome.py` | The look after an American luxury car of 1960, whose dials all stand under one dome of glass, with the font Saira |
| `designs/drum.py` | The look after European cars of the 1970s, whose numbers turn past a pointer on drums, with the font Saira |
| `designs/hifi.py` | The look after hi-fi amplifiers of the 1970s, with lit meters, piano keys and walnut, with the font Josefin Sans. The kilometres turn on drums, as on tape decks, and the other numbers glow in tubes, as on tuners |
| `designs/control.py` | The look after the control rooms of power stations of the 1960s: dark green enamel with a lit diagram from the battery to the wheels, with the font Saira |
| `designs/airship.py` | The look after the control car of an airship of the 1930s, with the font Josefin Sans |
| `designs/tram.py` | The look after the driver's place of an old tram, whose brass crank shows the power, with the font Rokkitt |
| `designs/speedboat.py` | The look after wooden speedboats of the 1960s, with the font Josefin Sans |
| `designs/rally.py` | The look after rally cars of the 1970s, with the font Saira. Its background is calculated a second time with every switch up, and the pictures of an open door and of a light that is on are cut from it |
| `designs/bead.py` | The look after an American car of 1939, whose glass bead circles the dial and takes the colour of the band below it, with the font Josefin Sans |
| `designs/column.py` | The look after German saloons of 1959, whose speed climbs a column, with the font Josefin Sans |
| `designs/rosegold.py` | The look with knurled tubes of rose gold on quilted leather, with the font Josefin Sans |
| `designs/redline.py` | The look after a sports car of 2004: five dials in silver rims pushed behind each other, on carbon, with green hands and digits, with the font Saira |
| `designs/glass.py` | The look after Swedish hyper cars: a dome of glass lit from inside between two wings, whose fans fill with light, with the font Saira |
| `designs/lights.py` | The look with a wall of dots of light, whose scales are engraved into the metal around it, with the font Saira |
| `designs/road.py` | The look after the liquid crystal dashboards of 1985, whose scales lie beside a road with a flat car on it, between two blocks filled with liquid for outside temperature and tires, with the font Saira |
| `designs/lacquer.py` | The look after gold on black lacquer: a brush stroke grows with the speed, a fan opens with the power, with the font EB Garamond |
| `designs/cupola.py` | The look after an American car of 1949, whose numbers stand in half a ring around a polished dome, with the font Josefin Sans |
| `designs/jet.py` | The look after a sports car of 1990 whose dashboard came from a fighter jet: one amber screen among rows of square keys, with the font Saira |
| `designs/jet_car.py` | The car of `wire_car` seen from behind and from one side, with shaded panes and wheels. `jet`, `grid` and `tourer` show their open doors on it |
| `designs/crt.py` | The look after a British luxury car of 1986, with three green picture tubes in walnut, with the font Saira and the letters of `scanned.py` |
| `designs/scanned.py` | Letters as an early picture tube writes them, five dots wide and seven high, for `crt` |
| `designs/diodes.py` | The look after a British luxury car of 1976, with red diodes behind smoked glass on cream leather, with the font Saira |
| `designs/grid.py` | The look after the first digital dashboards, with speed bars that grow to the right above a floor of fine lines, with the font Saira |
| `designs/capsule.py` | The look after the first manned spacecraft of 1961, with a globe and lit windows, with the font Saira |
| `designs/earth.py`, `earth_day.jpg`, `earth_night.jpg` | The real Earth as a ball, by day and with the lights of its cities. Both maps come from NASA's Scientific Visualization Studio, which has to be named as the source |
| `designs/buggy.py` | The look after the electric car on the moon of 1971: panels in golden foil, meters in pairs, and lever switches that flip with the doors and the lights, with the font Saira |
| `designs/wave.py` | The look after the liquid crystal dashboard of a sports car of 1984: a green band climbs with the speed, and a hill of light shows the power, with the font Saira |
| `designs/yellow.py` | The look after an Italian sports car with its engine in front: one yellow dial deep in a black tube, between two dark screens with yellow tags, with the font Saira |
| `designs/arc.py` | The look after the digital dashboard of a roadster of 1999, whose speed grows along a wide orange arc from the lower left, with the font Saira |
| `designs/pearl.py` | The look after German open cars of the 1930s: mother-of-pearl in the shape of a bow, set into walnut, with tan dials and knobs of ivory, with the font Saira |
| `designs/plotted.py` | Letters as a pen plotter draws them, for the screen of `jet` |
| `designs/bench.py` | What `control`, `airship`, `tram`, `speedboat`, `rally` and the looks from `bead` to `buggy` share: dials given as a list of marks, sunk into a board, with drums, lamps, gears, edgewise meters, lever switches and the limit. On a `LitBench` the numbers shine, and at most the kilometres turn on drums. A `SwitchedBench` calculates its board a second time with everything lit, and cuts what is lit out of it |
| `designs/floating.py` | The look after a Swedish sports car: a ring of lights for the power around two scales with open hands, with the font Saira |
| `designs/steel.py` | The look with dark faces of turned steel, whose speed hand turns to the left, with the fonts Saira and EB Garamond |
| `designs/lit_screen.py`, `segments.py` | What the looks after sports cars share, and numbers of seven bars with the block of six panes for the doors |
| `designs/assembly.py`, `drawing.py` | What all of them share: putting the screens together, and drawing |
| `designs/too_fast.py` | What shows in every look that the car is too fast: red numbers, and the stop for the needle |
| `designs/number_drums.py` | Mechanical counters: a drum for every digit, shaded so that it looks round. `boulevard`, `dome`, `drum` and most looks on `bench.py` have them, and `hifi` for its kilometres |
| `designs/drawn_look.py` | What most of them share besides: places as a table, lamps, doors, the stop |
| `designs/rays.py`, `forge.py` | Real light: follows rays through a scene of shapes on the PC's graphics card, and the parts such scenes are built of |
| `designs/lit_lens.py` | Small lamps that shine, with real light: the lens glows and lights its ring and the panel around it |
| `designs/liquid.py`, `scope.py`, `door_windows.py` | Glowing oil in glass tubes, round screens with a turning beam, and door signs, all with real light |
| `designs/round_window.py`, `scenes.py` | The two round windows, for the following distance and for the doors, and what some of the looks show in them |
| `docs/` | Pictures and films for the README, with nothing of the maker in them |
| `tools/read_values.py` | Shows the values the controller sends, live or from a recording |
| `tools/find_display.py` | Waits for the display on the network and shows which ways in are open |
| `tools/compare_display.py` | Says how a copy of another display differs from the one here |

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
| 0x14 | Gear (byte 0), open doors (byte 1), speed limit (byte 4), following distance 1 to 7 (byte 5) |
| 0x15 | Four tire pressures in kilopascals, 2 bytes each, 0 until the car has driven. The interface keeps them as four numbers of 4 bytes, from `CAR_TIRES` on. They have not been compared with the car's own screen |
| 0x17 | Brightness around the car (byte 1), in steps from 11 to 200. Seen at night only: 33 to 55 |
| 0x18 | Power in hundredths of a dial step, -84 to 84 steps (bytes 0 to 3); the angle of the maker's speed needle in hundredths of a degree, 1.2 degrees for each km/h (bytes 4 to 7); speed in km/h as digits (byte 8) |

### Why the values are wrong

Other add-ons lost the power with car software 2026.38.6.1 too (lotech/binnacle). The controller most likely still reads old places inside the CAN messages. Today the rear power (0x266) sits at bits 41 to 51,
signed, half a kilowatt per step (ehoeve786/canlens), and the battery (0x33A) at bit 20, 7 bits long (hypery11/flipper-tesla-fsd). That the battery moved with the same update is a guess. None of it is confirmed with a
recording from this car.

**The battery can be put right without this project:** hold the right scroll wheel of the steering wheel for about 10 seconds while the car is parked. Controller 0.3.25 then takes the battery from the new place. Tried on this display on
2026-12-30: with the maker's screens and without the relay, 100 % became 56 %, where the range gave 55 %. The program of the 9-inch controller 0.3.25 stores this setting, and the same again changes it back. The power stays wrong with either setting.

## The correction

- **Battery:** a straight line through the range, from 1.7 % at 0 miles to 100 % at the full range. The owner writes one reading of the car into `battery.txt` beside the starter library, such as
  `72 % 388 km`, and `full_range_from` works out the full range from it. Without the file, or if it cannot be right (below 20 %, or a full range outside 100 to 600 miles), `FULL_RANGE_MILES` holds. Fitted to 145 readings of one
  car (110 to 269 miles, 33 to 80 %): right for 100 of them, never more than 1 point off for the others. The full range differs from
  car to car, drifts by about 1 % within days, and falls as the battery ages. It does not depend on how the car is driven: the car sends its rated range, which assumes a fixed consumption.
- **Power:** from mass, rolling, air and the change of speed. The speed comes in whole km/h, so both the speed and its change are
  smoothed; otherwise the needle jumps at every step. The constants fit one car. One step of the controller's dial is 1.7 kW, or 0.7 kW while charging
  (`helper/power.h`).
- **Speed:** with the drive system off, the controller sends 237 km/h and 0xFF as digits, which means "no value". Only when both
  disagree like this does the relay write 0. Otherwise it writes the speed in hundredths of km/h in place of the needle's angle, so that
  every needle turns 1 degree for each km/h. Measured on a drive up to 60 km/h: the angle was always 1.2 times the digits, and the digits
  matched the distance driven within 1 %.
- **Mileage:** parked, the controller falls back to an old value. The relay shows the highest value the car sent, and believes
  a new one only after 3 steady messages. Stored in `/data/odometer` every kilometre.
- **Tires:** the last known value fills in for 0; stored when one differs by 5 kilopascals or more.
- **Phone address:** the maker's `/data/udhcpd.conf` sets the lease twice and the first, 30 seconds, wins. The starter
  comments out the short one.

If the relay cannot start, the starter leaves the line alone, and the display shows the maker's values.

**Other versions:** the starter compares the size and checksum of `/res/lib/libzkgui.so` with the one all this was made for, because the car's values lie elsewhere in another one. If they differ, it changes nothing,
shows the maker's screens and writes `not_changed.txt` beside itself, once, with that size and checksum.

## Smooth movement

The panel refreshes 60 times a second (`m_DsiFps` in the display's `/misc/config.ini`). The interface's timers count in steps of 10 ms.
The controller sends the speed about 10 times a second and the rest about once.

- **Threads:** the values arrive on a thread of their own. The starter only copies them there (`keep_newest`), and moves everything from a timer
  of the open screen, every 20 ms (`TICK_MILLISECONDS`). That timer runs on the thread that draws. Never call the maker while holding our lock.
- **Movement follows the clock, not the ticks**, so a late tick costs smoothness and never a wrong value.
- **Rolling wheels:** the interface cuts a part off at the edge of the window it sits in. A wheel is a strip of numbers in a window as high as one
  number, and the helper slides the strip. The last wheel turns all the time, and a full wheel takes the next one along. The odometer's shows 100 metres.
- **Numbers that fade:** if every strip of a counter has a second one in the same place (its id plus 100), the old number fades out while the new one lights up. The helper
  sets their strength (`set_alpha`).
- **Cards that flip:** each number of a strip is followed by seven pictures of its card as it falls (`FLAPS` in `designs/assembly.py`). The helper shows them one after another and never one between two.
  A second strip shows each number falling to the one below, so a card always falls downwards, as in reality.
- **The clock** has no value of its own: on every screen, the helper lets the maker's program write the time into our part `Time`, and wheels and hands follow that text.
- **A new limit** makes the red line glide there where the speed is a line too (`SpeedLine1`). On a scale of bars the red one runs from bar to bar.
- **The speed limit** has two parts: the maker's program shows and hides its own sign, and the helper shows the wheels inside it while the sign is visible.
- **Too fast:** from 5 km/h over the limit, every look in `designs/` warns (`TOO_FAST_FROM` in `helper/extras.c`), and it stops at 3 km/h over, so that it does not flicker. The display shows about 1 km/h more than
  the car. Only a limit that is on the screen counts. How reliable the limit is that the car sends has not been checked.
  A limit above 150 (`HIGHEST_LIMIT`) means a road without one: Tesla's data is said to hold 155 there. No recording of it yet.
- **Warnings:** the helper lights `BatteryLow` from 15 % down, `Frost` from 3 degrees down, `LowTire` (amber) when a tire falls below 2.9 bar until it is back at 2.95, or rises above 3.7, `FlatTire` (red) in its place from 2.3 down, and `TakeABreak` after 2 hours in a gear. Only 15 minutes of rest start that time
  anew. The display knows nothing of the driver, only the time. Every look shows all four, on both screens, drawn in one style and placed evenly to both sides.
- **An open door while driving** matters more than the speed. In a place of its own it blinks once a second. Where it lies over the speed (`DoorsOverTheSpeed`), both take turns, a second each, beginning with the door.
- **Numbers fill their window:** battery and speed limit show a leading 0, power and outside temperature a plus or a minus.
- **The power** in digits is in kilowatts, at most 99. On a scale from 0 to 80, small powers get most of the room: 10 kW stand at 20, 20 at 40, 40 at 60 (`on_power_scale` in `helper/extras.c`), and a look
  writes these numbers beside its lines (`kilowatts_at` in `designs/drawing.py`). On a recorded drive the car needed less than 9 kW half of the time, and never more than 60.
- **Measured in the demo**, with everything moving at once: 20 to 24 pictures a second on the wide screen.

## Limits: memory and drawing

The display is a small machine. A look that ignores this stutters, first beside the phone, and in the end the display hangs until its power is cut. **Before adding anything that moves, read this.**

| What | How much there is | What uses it |
|---|---|---|
| Linux's memory | 52 MB. With `deco` on both screens, 12 MB stay available | Programs, needles, links, and everything our helper keeps |
| Memory for pictures | 45 MB of its own | Every picture of an open screen, unpacked, 4 bytes for each point: 10 to 17 MB for a wide screen, 2.5 to 5 MB for the narrow one |
| The thread that draws | One core | All movement. In the demo, `deco` takes about half of it on the narrow screen |

- **How full the memory for pictures is** stands in `/proc/mi_modules/mi_sys_mma/mma_heap_name0`. `jukebox` is the fullest, with about 10 MB free.
- **The wide screen stays in memory behind the narrow one**, so beside the phone both count.
- **When Linux's memory runs out**, the display reads its programs from its storage again and again. Below about 8 MB available it gets tight.
- **A needle costs its whole area**, 4 bytes for each point of the part, however thin it is, and all of it is drawn anew whenever the needle is turned, even to where it stands. A round area with a radius of 400 points takes 2.5 MB.
  So a part is only as large as the needle's way (`way_of` in `designs/round_window.py`; the stop needs the dial only up to the highest limit), and the helper turns a needle only if its angle changes, and only on the screen that shows (`is_open`).
- **Strips and bars are cheaper:** they are pictures that move, and nothing is turned. The looks without needles need the least memory.
- **Links take memory too**, so the starter makes one for a whole folder where it can, about 120 for a look, and clears those of the look before.
- **Starting programs:** a copy of the interface needs memory that may be missing. `start_program` lends the interface's memory to the new program instead.

**For a new look, this means:**

1. Few parts that move, and small ones. One large needle for the speed, small dials for the rest. No second large needle for show.
2. Give every needle its dial in `Dials`, so that its area can be cut to its way.
3. Nothing that moves all the time, or only something small: it is drawn even while the car stands.
4. Large pictures over the background, like the neon of `jukebox`, change only in a few steps.
5. A test keeps the needles of a screen below 4 MB, and below 2 MB beside the phone.
6. Try it with `demo` on the display, on the wide screen and beside the phone, and read `MemAvailable` in `/proc/meminfo` after a few changes of the look.

## Starting from the stick

| On the stick | What it is |
|---|---|
| `EasyUI.cfg` | The settings the interface reads. They name the starter and the look to start with |
| `starter.so`, `relay`, `colours` | The programs |
| `looks/<look>.cfg` | The same settings for each look; THEME copies one over `EasyUI.cfg` |
| `screens/<look>/` | Our own part of each look |
| `battery.txt` | One reading of the car, see The correction |
| `colours.txt` | Optional, see On the real panel |

FAT32 with MBR; GPT was not tried. On a restart by command the stick was ready after 2.24 s and the settings were read at 3.09 s, so there is about 0.8 s to spare. If the stick is
late, the display starts the maker's way.

**Nothing of the maker is on the stick.** Every display holds the maker's screens in `/res/ui`. The settings of a look name two folders: `resPath`, in memory, where the interface looks for its screens,
and `ownScreens`, on the stick, which only our program reads. Before any screen opens, the starter fills the first:

1. A link for each of the maker's files. A folder that only one side has becomes a single link, and whatever an earlier look left in memory goes first: every link takes memory, and the display has little.
2. The changed screens. `<screen>.changes` holds size and checksum of the maker's unpacked text and of ours, and then pieces: copy so many bytes from here in the maker's text, then add these of ours. The starter
   unpacks and packs with the display's own zlib.
3. A link for each of our files, over the maker's of the same name, folders as in step 1.

If one screen of the maker is not the expected one, none is changed, and the folder shows the maker's look. `tests/test_changes.py` puts every built look together this way on the PC and compares it with the original.
The interface accepts a folder that is empty until our library has started, because it asks for each file only when it needs it. Tried on the display.

## Another display

As it is, this works on one interface only. On any other, the starter corrects nothing and leaves a note. No other display has been tried, the 9-inch ones included.

**What is known about the 9-inch displays with Linux (Hansshow and others, about 2021 to 2024):**

- The same system: `zkgui`, settings and updates from a stick, an N32G455 as controller. An owner's display shows controller 0.3.25 and phone link 1.47.05, as here.
- The size in points is unclear. Product pages say 1920 x 720, but the maker's update guide of 2024 shows a controller file with `1600_600` in its name. There seem to be several boards.
- An owner names interface UI03. A copy of it was never seen here, so whether the screens and the places of the car's values are the same is not known.
- The newer F9 and T9, and all displays with Android, are something else.

**What carries over, and what does not:**

| Part | Depends on | On another display |
|---|---|---|
| Correction (`relay`) | The controller's messages, and the name of the serial line | Likely the same with controller 0.3.x. Compare the messages first |
| Start from the stick | `EasyUI.cfg` and `startupLibPath` | The same system reads the same file. **Start from that display's own `/res/etc/EasyUI.cfg`**: with ours, picture and touch may be turned, or the serial line may be wrong |
| Needles, counters, doors (`extras.c`, `wheels.c`) | The offsets in the `CAR_` list, and the names of the interface's functions | The offsets must be found again for each interface |
| Looks | The maker's screens, 1600 x 600 points | If the screens differ, each look must be built from that display's screens. If the size differs, it must be placed anew |

**The steps, for somebody who has the display:**

1. Read only. Connect with ADB (`tools/find_display.py` shows whether it lets you in), and copy: `adb pull /res captures/other/res` and `adb pull /lib/libeasyui.so captures/other/libeasyui.so`. Keep this copy: it is the
   only one. Never load a controller file of another display.
2. `python tools/compare_display.py captures/other/res captures/other/libeasyui.so` says what differs: interface, size of the screens, settings, missing functions. Put that text into an issue, never the files.
3. `python tools/read_values.py <adb program> <display address> 60` shows the controller's messages. Compare each value with the car's own screen: speed, range, mileage, battery, power. If they arrive as in the table under The serial line,
   the correction fits.
4. Values first. Add size and checksum of the interface to those `starter.c` knows, with that display's own settings, and leave everything else out for it: no `extras`, no looks. Try it with `tools/trial.py ... check` and then
   `start`, from memory, while parked. A restart undoes it.
5. Then the looks: find the offsets, extend `KNOWN_SCREENS`, build `original` first, and only then the others.
6. Keep the display here working: every number that depends on the display goes into one table with a row for each interface, not into copies of the code.

### Sending in a look or another display

A pull request is ready when:

- it does one thing: one look, or one display;
- all tests pass, with the maker's files in `captures/`, because without them most tests of the looks are skipped. Say how many ran;
- it was tried on a real display, or says plainly that it was not. For a look: on the wide screen and beside the phone, by day and by night, with the memory left (see Limits);
- it shows pictures by day and by night, made with `tools/fill.py`;
- it holds nothing of a maker, no brands, nothing private, and only fonts and pictures whose licence allows it. The licence of each font lies beside it;
- everything in it may be passed on under the MIT licence;
- README and AGENTS.md are true again: the look in both tables, or the display under Does it fit your display.

## The package for a release

    .venv\Scripts\python tools\package.py

writes `build/driver-display-fix.zip`, about 200 MB: the stick as above, `READ ME FIRST.txt`, and the licences of the fonts and of musl, which is built into the programs. `INCLUDED` lists the looks, so a private one never slips in.
`tests/test_package.py` checks that no file of the maker, nothing private and no folder of this PC is inside. Attach the zip to a release on GitHub; never commit it.

## Building everything

Needs Windows, Python 3.12, Google Chrome, and ADB (`winget install --id Google.PlatformTools -e`) for the copy of the display and for trials.

    py -3.12 -m venv .venv
    .venv\Scripts\python -m pip install -r requirements.txt
    adb connect <display address>:5555
    adb pull /res/ui captures/display/ui
    .venv\Scripts\python designs\vintage.py captures\display\ui "C:\Program Files\Google\Chrome\Application\chrome.exe"
    .venv\Scripts\python tools\build_helper.py captures\display\ui

The line with `vintage` once for each look, and the same with `tools\sidebar.py` for `original` and `random`, and `tools\plain.py` for the example. `build_helper.py` comes last, because it takes our own part out of every built look.
`tools/find_display.py <address>` shows whether the display lets ADB in. It lets everyone in the same network in without a password. With Bluetooth on, the phone may take the display's Wi-Fi away.

## Trials

`check` tests the relay in memory. `start` runs the correction from memory, `look` also copies our own part of a look to `trial/screens` on the stick. The screens
and the starter library belong together, so a trial never touches the screens the stick starts from. Both restart the
display after 10 minutes unless `keep` is given. `stay` changes the stick for good and keeps its old files in `before`; it needs a
stick that already holds `relay`, `starter.so` and `EasyUI.cfg`. Every copy goes in under another name first and the last one stays beside
it as `.old`, because the connection drops often. In a trial, **THEME** changes only the settings in memory, so a restart undoes it too.

`demo` is `look` with `build/demo` in place of the relay. It waits until the controller reports P, which a sleeping car does not until someone presses the brake, then moves speed, power, battery, range and trip, and changes the speed limit every 20 seconds. It ends for
good once the car leaves P or moves. The odometer stays what the car sent, and must. The demo never goes on the stick.

## Looks

A screen file is a short header and packed JSON. `Look.build` copies the maker's screens, draws our pictures, changes the parts
and packs the screens again, always from the owner's own copy of the maker's files.

**What must hold** (checked by `tests/test_look.py`):

- Every part of the maker keeps its id. The interface finds parts by id, and a missing one can crash it. A part that is not
  wanted gets hidden, or silenced (`silence`) if the interface shows it again and again.
- Our own parts use the ids in `FILLED_BY_THE_HELPER`, `SLIDERS`, `COUNTERS` and `NEEDLES` in `tools/looks.py`. A slider's `front` takes the number 50 above it (`FRONTS`), so those must stay free. The same numbers stand in
  `helper/extras.c` and `helper/wheels.c`.
- The interface swipes whole pages and places the brake sign itself at (125, 167). What must not move goes on the fixed layer
  (`keep_in_place`).
- The interface turns only its own speed needle, in whole steps, and only on the full-width screens. The helper turns ours, which glide. For a gliding speed
  needle, hide the maker's and add `SpeedNeedle`.
- The function that writes the tire pressure has to answer whether a tire has a warning. Without the answer, the empty tire
  page covers the open doors.

**The three screens:** `daymode` and `nightmode` (1600 x 600), and `phonelink`, the 576 points wide panel beside Android Auto or CarPlay.

**The phone's picture** is drawn by a program of its own below the interface, and shows where the interface is transparent (`VideoViewCarplayAUTO`, id 95001). By itself it takes 1024 x 600 points at the left. The line `phoneWindow` in the
settings of a look, as `440 84 720 432` (left, top, width, height), gives it another place and size: the starter changes them when the phone link asks for them, and moves the video part along. Touch is meant to follow. `tools/build_helper.py` takes the line from
`phone_window.txt` in the folder of the built look. From 1000 x 600 points on, the phone sends 1280 x 720 points, below that 800 x 480. No look uses it yet, and it has not been tried on a display.

- **Only wide pictures:** the program for Android Auto offers the phone 800 x 480, 1280 x 720 or 1920 x 1080 points, and refuses the upright formats of the newer protocol (720 x 1280 and up, in opencardev/aasdk).
- **Upright windows:** it always asks for margins of 0, but tells the phone the shape of a point (`pixel_aspect_ratio_e4`), worked out from the millimetres `place_phone_link` gives it. Tried with the same numbers in Google's Desktop Head Unit and Android Auto 18.2: circles stay round in windows of 450, 400 and 340 x 600 and of 600 x 600 points. Not tried on the display itself.
- **A narrow layout:** below 730 of the phone's units in width, Google Maps takes no touch in an upright window (open-headunit). Every window here up to 600 points wide is below that, as large as the writing is.
- **Writing:** the density it asks for is 15 times the diagonal in points, divided by the diagonal in millimetres.
- **Margins** are Google's own way to other shapes (Desktop Head Unit guide, `marginwidth`), and insets (`ui_config`) tell the phone what is covered, as in a round window. This program knows no insets, and both would need a change to the maker's program in memory.
- **Round windows:** Android Auto 18.2 draws a rectangle. In Waze the arrow for the next turn stands at the upper left, and a full circle of 600 points cuts it off together with the distance. Insets move everything inwards and make it small. Since 17.1 a car can send the radius of its corners (`BlendedUIConfig`, mrmees/open-android-auto), which this program does not. The layout redrawn for odd shapes comes with 18.3, a beta at the start of 2027; it has not been tried.

**Night beside the phone:** `phonelink` serves day and night. The maker's program calls `SetCarplayDayNightMode` (1 for night) and swaps three pictures (`P3.png`, the road and the range icon) and the
writing (`..._Day` and `..._Night`, `TextView_gearDay` and `TextView_gear`). It knows nothing of our parts, so the starter stands in front of that function and the helper does the rest. The hidden part
`NightPictures` names each picture in a folder `Day`, followed by the ids of its parts; its twin has the same name in the folder `Night`, and the same size. The interface cannot change the picture of a needle, so a needle that looks
different at night has a hidden twin, `<name>Night`, with its id plus 20. The wide screens need none of this, because they are two files.

**The sidebar** that is swiped in from the right is `navibar` (140 points wide): four buttons for dials, phone, camera (hidden) and
settings. `tools/sidebar.py` redraws it, turns the camera button into **THEME** and keeps **SETTINGS** the lowest, where the maker has it and the hand expects it. One sidebar serves day and night. Six more buttons lie hidden behind
them, the tiles. The maker's program ignores their ids and reports a press all the same, so the starter sees it.

**Choosing the look:** THEME hides the buttons and shows a tile for each group (OLD-SCHOOL for cars up to the 1980s, MODERN for later ones, DIGITAL for digital dashboards, where ORIGINAL stands too, VEHICLES, FANTASY), then RANDOM, which is a page of its own: ALL first, then one tile for each group. Looks without a group would follow. The six tiles fill the first page, so one more would bring MORE. The line `group` in the settings of a look says where it belongs; `GROUPS` in
`tools/sidebar.py` holds the list, and `GROUP_NAMES` in `helper/themes.c` the same names. Each group holds ten looks, so it fills two pages. `RESTING` beside it names looks that are built but not put on the stick, such as `turbine`. A group without looks is not shown. If the tiles do not fit, the last one is **MORE** (`more.png`), which turns the page. In a group the last tile of the last page is
**BACK** (`back.png`), so five entries fit on each page. There is room for 64 entries (`MOST_THEMES`), RANDOM included. A look brings its tile itself, `theme.png` and `theme_in_use.png`
(`sidebar_drawings(..., tile=(picture, name))`); without one, or without its screens, it is not offered. The settings of every look lie in `looks/` beside the starter
library, on the stick or in memory, and the tiles in the folder `ownScreens` names. A press on a tile copies the settings of that look over `EasyUI.cfg` and restarts the whole display, because the interface reads
the folder of its screens only when it starts, and Android Auto did not connect again after a restart of the interface alone. In a trial from memory
only the interface restarts, because memory would not survive more. THEME stays hidden when there is nothing to choose. In R, N and D it is grey and does nothing, because the
screen goes dark for some seconds; the maker's program must not hear of that press, since it takes the button for the camera. The new settings are written beside the old ones first, so losing power should leave the old ones.

**RANDOM** is an entry like a look: a tile, settings, and a folder `random` with nothing but the sidebar. When `EasyUI.cfg` names that folder, the starter picks another one before it puts the screens together, so no second
restart is needed. Every look takes part that brings dials of its own (`daymode.changes`); `original` and `random` do not. Each group has one of its own on the page of RANDOM: settings such as `random_modern.cfg`, which name the same folder and a `group`, and the starter picks only from that group. It shows every look once before any comes back, and never the same twice in a row. The display has no clock right after a start, so the
seed and the looks shown are kept in `/data/last_look`. THEME marks RANDOM as in use, not the look that shows. A look chosen with THEME turns it off.

**The car's values** as the interface keeps them: the offsets in the `CAR_` list at the top of `helper/extras.c`. The range is in
miles and the trip in metres, whatever unit is shown.

**The example, `tools/plain.py`:** redraws the two full-width screens and leaves the panel as the maker built it. It shows each step
once: a background, values written with pictures (`signs`), values written with the font (`text`), hidden parts, and two parts of
our own that the helper fills (`add` with `Power` and `Charging`).

**The looks in `designs/`:**

- Every screen has a sign for the following distance and one for the open doors, both always shown. Only in `stealth`, `bronze`, `glass`, `steel` and `tourer` the doors show just while something is open, in place of the speed, and in `stealth` and `tourer` the distance too shows only for a moment after it was changed. In many looks these are two round windows of the same size. In `station`
  both share one long window (`area` and `doors_area` in `Scene`). The distance is set once and then forgotten, so it gets little room. An open door is a clear red field.
- Both signs are made the way their time would have made them.
- Both screens of a look show the same instruments, and both are as symmetric as their contents allow.
- Lines on a speed dial stand every 5 km/h, longer at 10 and longest at 20. Only `carbon` has them every 10, with narrow cells at both ends. Dials are even up to 240.
- A speed scale of bars (`digital`, `amber`, `bullet`, `grid`) has 38 equally wide columns: up to 140 km/h each stands for 5 km/h, above that for 10, so that the scale is seldom empty (`column_at` in `designs/drawing.py`).
  Two of the helper's bars share a column there, and only the second of them exists.
- The speed limit stands right beside the speed (`tests/test_instruments.py` measures it). Its number is at least 23 points high, which is about 3.5 mm.
- No drawn car stands for one that was built, and that must stay so.

| Look | Following distance | Doors | Speed limit | What waits a little above the limit |
|---|---|---|---|---|
| `vintage` | Drum of a dashboard compass | Chrome plate with six lamps, made like the brake light below it | Small dial with a red ring | Chrome clamp with an orange arm |
| `deco` | Road that shines from the sun towards the driver | Winged badge whose feathers turn red | Stepped brass plaque | The scale is red from there to its end (`LimitToTheEnd`) |
| `cockpit` | Radar | Six flag windows | Small number window | Needle with red and white stripes, as airliners have it for the highest speed allowed |
| `tubes` | Oscilloscope in amber: the gap between two pulses | Car of thin lines on such a screen | Three small tubes | Nothing, there is no scale; only the tubes turn red |
| `atlas` | Tail of a comet in enamel between gold wires | Car as a constellation | Golden crescent | A dark moon on the ring. Once the sun has passed it, it shines red like an eclipse |
| `jukebox` | Grooves of a record, lit from the label outwards | Selection keys | Title strip | The scale is red from there to its end (`LimitToTheEnd`), and the arch turns red (`TooFastSign1`) |
| `chronograph` | Small dial with a hand (`DistanceNeedle`) | Silver car with six round windows that turn red, as on watches for sailing races | Steel plate with a window | The scale is red from there to its end (`LimitToTheEnd`) |
| `bridge` | Radar | Six brass portholes | Engraved brass plate | The scale is red from there to its end (`LimitToTheEnd`) |
| `steam` | Lower half of a gauge with two hands | Six brass taps | Enamel sign | The scale is red from there to its end (`LimitToTheEnd`) |
| `station` | Lamps between the rails up to the next train | Coach with six cards that flip | Red frame on the dial | The scale is red from there to its end (`LimitToTheEnd`) |
| `bullet` | Plastic turning switch from 1 to 7: seven pictures, one for each step (`DistanceMark1` to `DistanceMark7`) | Six push buttons | Red box | The dashed line over the bars is red from there on (`LimitToTheEnd`) |
| `submarine` | Sonar | Six hatch lamps, as submarines have them for diving | Enamel sign | The scale is red from there to its end (`LimitToTheEnd`) |
| `stealth` | Road with one green bar for each step, and the number, in place of the speed for 4 seconds after a change | Car of thin lines that takes turns with the speed while something is open | Red box with cut corners | A red line across the tower of the speed (`LimitLine`), and the sights beside the speed light up (`TooFastSign1`) |
| `carbon` | Seven lamps that shine only while the distance changes (`DistanceOnlyWhileSet`) | Panel with six lamps | Second line of the display, after the word MAX | Nothing: a lamp at the end of the arch shines while the car is too fast (`TooFastSign1`) |
| `skeleton` | Lower half of a dial with two hands | Dial with six hands that rest below on top of each other. Each turns to the letters of its door, which get a red field | Red ring around the number | The scale is red from there to its end (`LimitToTheEnd`) |
| `digital` | Row of seven small lamps below the speed | Six letters | Red ring | Nothing, the speed has no scale; only its digits turn red |
| `amber` | Row of seven bars | Six panes | Red frame in the display | The edge of the arc is red from there on (`LimitToTheEnd`) |
| `boulevard` | Fan-shaped dial with a hand | Fan with six letters | Red lacquered plate at the foot of the dial | Chrome clamp with a red arm |
| `dome` | Row of seven chrome paddles | Row of six chrome paddles | Plate above the hub | The scale is red from there to its end (`LimitToTheEnd`), and the hub gets a red rim (`TooFastSign1`) |
| `drum` | Seven bars that get shorter | Six panes | Red ring beside the speed | Nothing, the scale itself moves: the frame around the speed turns red (`TooFastSign1`) |
| `hifi` | Level meter with seven bars | Six square keys | Red frame | The scale is red from there to its end (`LimitToTheEnd`), and the frame of the meter turns red (`TooFastSign1`) |
| `control` | Edgewise meter like those for battery and range | Six lit panes | Round sign at the end of the lit diagram | One line on the scale shines red (`LimitLine`), the switch before the sign opens, and the sign gets a red rim (`TooFastSign1`) |
| `airship` | Seven lit bars | Six panes | Red ring on the rim of the dial | The scale is red from there to its end (`LimitToTheEnd`) |
| `tram` | Seven bars in a brass frame | Six lit letters in a brass frame | Enamel sign | The scale is red from there to its end (`LimitToTheEnd`) |
| `speedboat` | Seven bars in a chrome frame | Six panes in a chrome frame | Sign inside the dial | The scale is red from there to its end (`LimitToTheEnd`) |
| `rally` | Seven rally lamps | Lamp and switch for each door | Sign beside the speed | The scale is red from there to its end (`LimitToTheEnd`), and the frame around the speed turns red (`TooFastSign1`) |
| `tourer` | Road with seven fields up to the car ahead, and the number, in place of the speed for 4 seconds after a change | The car of `jet`, which takes turns with the speed while something is open | Red ring | The scale is red from there to its end (`LimitToTheEnd`) |
| `turbine` | Seven bars | Six panes | Red ring | Steel clamp |
| `bronze` | Small dial with a hand | Polished car that takes turns with the speed while something is open | Round plate of its own below the screen | The scale is red from there to its end (`LimitToTheEnd`) |
| `floating` | Small dial with a hand | Small dial with six hands, as in `skeleton` | Red ring | The scale is red from there to its end (`LimitToTheEnd`) |
| `steel` | Hand in the small dial on the right, across from the one for the tires | Car from above in the screen, which takes turns with the speed while something is open | Red ring | The scale is red from there to its end (`LimitToTheEnd`) |
| `bead` | Seven glass beads | Six round buttons | Red ring in the middle of the dial | The scale is red from there to its end (`LimitToTheEnd`), and the bead turns red |
| `column` | Small dial with a hand | Six round buttons | Red ring beside the speed | One line beside the column shines red (`LimitLine`), and the frame turns red (`TooFastSign1`) |
| `rosegold` | Seven diamonds | Six lit letters | Red ring | The scale is red from there to its end (`LimitToTheEnd`) |
| `redline` | Row of seven bars in the display of the middle dial | Six lit letters | Red ring above the hub | The scale is red from there to its end (`LimitToTheEnd`) |
| `glass` | Seven fields in the foot of the left wing | Car of thin lines in the ring, which takes turns with the speed while something is open | Red ring | The scale is red from there to its end (`LimitToTheEnd`) |
| `lights` | Seven blocks of dots in a window of their own | Six lit letters in another one | Red ring beside the speed | One column of dots shines red (`LimitLine`) |
| `road` | Bars on the road ahead of a flat car | The same car, whose doors swing out of its sides and whose lids open, in red | Road sign on a post at the horizon | Nothing: the horizon shines red while the car is too fast (`TooFastSign1`) |
| `lacquer` | Seven golden geese | Blossom with six petals | Red seal | A red mark, and the brush stroke is red as far as the car is too fast (`LimitToTheSpeed`) |
| `cupola` | Seven glass lamps | Six lit letters | Sign on top of the dome | The blocks inside the scale are red from there on (`LimitToTheEnd`), and the speed gets a red rim (`TooFastSign1`) |
| `jet` | Narrow ladder at the right edge of the screen | Car of thin lines, seen from behind and from one side | Red box below the speed | Nothing, the speed has no scale; only its digits turn red |
| `crt` | Seven lines across a road that gets narrower | Six letters | Red ring beside the scale | A red mark, and the band is red as far as the car is too fast (`LimitToTheSpeed`), and the words TOO FAST light up (`TooFastSign1`) |
| `diodes` | Row of seven diodes | Six letters that shine white | Red ring below the speed | A white diode in the ring (`LimitLine`), and two rows of white ones (`TooFastSign1`) |
| `grid` | Bars on a road up to the car ahead | The same car as in `jet` | Red box with the word MAX | One bar of the scale shines red (`LimitLine`) |
| `capsule` | Seven lit windows | Six lit windows | Red ring | Steel clamp |
| `buggy` | One scale of a pair of edgewise meters | Six lever switches that flip up, each with its lamp | Red ring | The scale is red from there to its end (`LimitToTheEnd`) |
| `yellow` | Small car from above with seven arcs ahead of it | The same car, larger, whose doors open in red | Red ring beside the speed on the right screen | The scale is red from there to its end (`LimitToTheEnd`) |
| `arc` | Small ladder of seven bars beside the speed | Six round keys | Red ring beside the speed | A red mark, and the arc is red as far as the car is too fast (`LimitToTheSpeed`) |
| `wave` | Row of seven squares | Six letters | Red box below the speed | A red mark, and the band is red as far as the car is too fast (`LimitToTheSpeed`) |
| `pearl` | Number in a small round window | Six ivory knobs | Red ring between the dials | The scale is red from there to its end (`LimitToTheEnd`) |

- When the car is too fast, the numbers glow red. On the light cards of `jukebox` and the light display of `carbon` a glow would wash them out, so there they only change their colour (`speed_stands_on_light`). In `diodes` everything is red, so what warns there is white (`too_fast`).
- The brake light is a round lamp with a brake disc wherever it stands among round lamps, in the same colour as the symbol of the seat belt. The word BRAKE stands in `cockpit`, whose lamps are square, and on the
  wide screen of `vintage`, where it stands alone. `carbon` has two more, low on both sides of the speed (`MoreBrakeLight1`, `MoreBrakeLight2`).
- In `chronograph`, only a value with a hand has a dial. The others stand in windows like the date on a watch.
- In `skeleton`, two wheels turn with the hand of the power and two with that of the speed (`PowerWheel1`, `SpeedWheel1` and so on). They are needles, and move only while their hand moves. The three small ones between the small dials (`DistanceWheel1` to `DistanceWheel3`) turn only with the hand for the distance, and those behind the clock are drawn still: more moving wheels made it stutter. `WheelBridge1` and `WheelBridge2` are the frames over them.
- The block of six panes stands for the doors as they lie: left, front lid and right above, left, tailgate and right below, each with its letters.
- **READY** (`Ready`) shines in `stealth`, `amber`, `control`, `jet`, `turbine` and on the wide screens of `jukebox`, `column`, `diodes` and `grid`, only while the car stands in R or D. The interface's own sign shines during the whole drive. In the same place **NEUTRAL** (`Neutral`) shines
  as long as N is in, because the car may roll away. While it stands in N, an N takes the place of the speed (`StandingInNeutral`) in the looks with a digital display: `stealth`, `carbon`, `skeleton`, `digital`, `amber`, `turbine`, `tourer`,
  `bronze`, `floating`, `steel`, `redline`, `glass`, `lights`, `road`, `lacquer`, `jet`, `crt`, `diodes`, `grid`, `yellow`, `arc` and `wave`. The numbers of the others are cards, tubes, ink or drums. A look asks for the signs with `gear_sign` in its `Layout`, and for the N with `speed_ink`.
- **The gears** stand in a row, or in a column from below. In the `Layout`, `from_above` turns the column around, `gears_in_pairs` makes two rows, and with `one_gear` only the chosen one shows.
- **The brightness around the car** can have a hand (`LightNeedle`, `light` in `Dials`) and a number (`LightCounter`). No look uses them, because the value helps nobody. `brightness` in `helper/extras.c` makes 0 to 100 % of it.
- **Lamps in the arches of `carbon`:** each arch has a black cell with a lamp, near the end where it matters: below the lowest number of the small scales, and high up on those of speed and power. `BatteryLow` shines below 15 %, `Frost` from 3 degrees down, `LowTireLamp` and `FlatTireLamp` with the signs for the tires, `MuchPower` from 70 kW until it falls below 65, and `TooFastSign1` while the car is too fast.
  Its hands end at the inner line of the arch, so they never cover a lamp. On the wide screen, an open door is also written out in words over the speed. The shadows of the nails that stop its hands fall away from the shining plates at night (`away_from`).
- In `control`, the line from the battery to the wheels shines amber while the car takes power and green while it gives it back. Its arrows turn around with the power and get more with it. The switch in the line to the limit opens while the car is too fast (`TooFastSign1`).
  Four lit signs name the state: `Ready`, `Running` while the car rolls in D, `Neutral`, which also opens the line to the wheels, and `Reverse`. The spokes of the wheel are a needle, `RollingWheel`, which turns as fast as the car drives, backwards in R:
  once a second at 100 km/h, because the spokes of a real wheel would seem to stand still or go back. It is small, and while the car stands nothing is drawn.
- In `control` and `jet`, four signs name the state. In `digital`, `wave` and `jet`, the scale of the power shows charging below its zero and use above it.
- In `buggy`, a lever stands up while its door is open or its light is on, as in `rally`.
- In `road`, the same two faces of a block show a value twice, yellow and orange, as in the car it follows (`Block`). Both blocks lean with the road, so they fill in steps (`TemperatureBar`, `TireBar`): a sliding strip cannot have a leaning edge.
- In `glass`, one band of glass runs along the edge of each wing, and a line through its lower corner parts two scales: battery and distance on the left, temperature and tires on the right. Their fields fill up from the lowest value, and each number stands in the middle of the field its value belongs to. They are blue, and what is left of a low battery is red. All lamps and warnings stand inside the wings.
- In `steel`, two hands turn on the hub of each small dial: outside temperature and battery on the left, tires and distance on the right.
- In `crt`, everything stands in the three tubes: the lights in the left one, the driver aids in the right one, the warnings in the middle.
- In `rally`, a switch stands up while its door is open or its light is on.
- In `floating`, two hands turn on one hub, for speed and battery, and the power is a ring of lights around them (`PowerStep`). In `bronze`, one small wheel turns with each large hand (`PowerWheel1`, `SpeedWheel1`).
- The neon of `jukebox` changes its colour (`Neon1`, `Neon2`) and turns red while the car is too fast. These are large pictures. In the car it ran smoothly on both screens.
- Everything in a window is drawn around (0, 0) with a radius of 100, and scaled to the window of each screen.
- The narrow screen changes to the night with the car: `dress_for_the_night` in `assembly.py` lists every picture that differs. The tubes shine the same by day and by night (`any_light`).
- Radar and oscilloscope never stand still, so the display draws all the time. In the demo in the car they ran smoothly, as did the many small bars of `digital`.
- The fonts EB Garamond, Josefin Sans, Rokkitt and Saira come from Google Fonts under the SIL Open Font License 1.1; each licence lies beside its font and goes into the package.
- All are drawn in true colours and then fitted to the panel (`fit_to_the_panel` in `assembly.py`): a little warmer, and the darkest shades lighter. Both were read off the real one, see On the real panel.
- In `vintage`, the brake light fits only just below the cover of the swipe pages, with the same gap to the doors above as to the rim of the distance below. The maker's own speed limit shows nothing there, but the helper follows it: the limit stands on wheels in a small dial at the edge of the large one. No free font at hand has digits this tall and
  narrow, so `vintage_lettering.py` draws them line by line. The wood grain is a photo without its light and shadow. `bridge`, `station` and `tubes` use it too, each in its own shade (`walnut`).
- Only one of the four tires is shown, the lowest, or the fullest while that is the only one that warns, in bar, and only in the looks with a `TireCounter`, `TireNeedle`, `TireColumn` or `TireBar`. All others have just the warning.
- Chrome does not draw every picture exactly alike each time: two builds of the same source differ in about 49 pictures by a few shades.

**Real light:** every look has a background, hands and signs with calculated light. `designs/rays.py` describes a scene as shapes with a height, and follows rays through it on the graphics card, in Chrome.
`Forge` in `designs/forge.py` builds such scenes of parts: `board`, `disc`, `ring`, `box`, `plate`, `slot`, `pipe`, `rod`, `loop`, `frame`, `rivets`, and materials by name (`kind`). `Real` is what a look adds to `DrawnLook` for it.

- Every result is kept in `build/light` under a name made of its whole scene, so only what changed is calculated again. The first build of a look takes minutes, later ones seconds.
- `background` draws the scene and prints flat writing on top of it. What moves or lights up is still a picture of its own, cut to its part.
- Before drawing a material, look at photos of real ones: rust starts at rivets and dents and runs down, algae grow where water stays, wood turns grey in patches. Take nothing out of a photo.
- The shadow of a hand falls beside its picture, so `with_shadow` in `designs/forge.py` gives the hand more room than its picture has.
- One light for the whole look, the same for its hands (`light`). A second scene with another light looks stuck on.
- Every sidebar ends in an edge one can see: a seam on leather, metal elsewhere (`sidebar_trim`). `seam` sews around corners.
- A round frame is `turned_rim`: a dull cast flange, a groove with dirt, and a polished bead.
- Domed glass mirrors the lamps of the scene. Their hard edges show as bright squares there, so give such a scene `soft` lamps, which fade out (`lamp` in `rays.py`).
- A front of brushed metal shines unevenly if the lamp stands on one side. In `tubes` it stands in the middle (`FROM_THE_MIDDLE`).
- One calculation at a time: two large ones at once can stop Chrome.

**Making a new look:**

1. Copy `tools/plain.py` to `tools/<name>.py` and use `Look("<name>")` and a folder `<name>/` for its pictures.
2. Draw every picture as a piece of web page in `drawings()`; Chrome turns them into files.
3. Place the parts in `build()`. `parts(screen)` gives every part of the maker by name.
4. Copy the class `Plain` in `tests/test_look.py` for it; `added` names the parts of our own on each screen. Looks put together with `assembly.py` get their tests from `tests/test_instruments.py`.
5. Add the sidebar as `plain.py` does: `sidebar_drawings` with your own colours and a tile, so that THEME offers the look, and `build_sidebar`. Put its name into `GROUPS` in `tools/sidebar.py`; without that it stands on the first page.
6. Check it with `tools/preview.py`: it needs a file with example values, as `{"TextViewSpeed2": {"visible": true, "text": "48"}}`. With parts the helper fills, `tools/fill.py` is easier.
7. Run `tools/build_helper.py`, which takes our own part out of every built look and writes its settings, then
   `python tools/trial.py <adb program> <display address> look <name> original`.
8. For a look that others should get: add it to `INCLUDED` in `tools/package.py`, and see Sending in a look or another display.

**Counters:** `add_counter` in `tools/looks.py` makes the window with its strips. `COUNTERS` says which numbers each strip holds, and `numbers_on` in
`helper/wheels.c` how many. Where the numbers of a look fade, `turning` in `Wheels` names the counters that turn nevertheless. The clock also needs a hidden part `Time`.

**Doors and following distance:** on the full-width screens the maker's program shows both, with pictures of the same names from our look. The panel has neither, so a look can add
`DoorCar` with `DoorLeftFront` to `DoorHood`; the helper fills them. The maker shows the distance only while it is being set, but the controller sends it all the time, also parked (command 0x14, byte 5; 3 and 4 were seen
on one car). Any screen can show it for good, with any of these parts:

- `DistanceMark1` to `DistanceMark7`: the helper lights as many as the distance has steps, one after another.
- `DistanceTape` slides on with the distance, `DistancePulse` slides back with it (strips, see below). `DistanceNumber` is a counter with one wheel.
- `RadarBeam`, a needle, turns once in 3 seconds. `DistanceTape` then shines like an echo whenever the beam passes the top.
- `Phosphor`, a strip twice as wide as its window, slides over the drawn trace of an oscilloscope and covers what has faded. It repeats itself every 1.8 seconds, so its two halves must be alike.
- `DistanceEcho1` to `DistanceEcho7`: only the one at the distance shows, and it shines whenever the beam passes it.
- `DistanceNeedle`, a needle, points to the distance on a dial from 1 to 7.
- `DistanceOnlyWhileSet`, a hidden part, lets the marks shine only for a moment after the distance has changed.
- `Distance` is the still picture behind them.

All of them share the place of the open doors: they vanish as soon as one opens, and return when the car has faded out. If a look gives the doors a place of their own, as every look in `designs/` but `stealth`, `bronze`, `glass`, `steel` and `tourer` does (`doors` in `Face`),
the hidden part `DoorsStay` says so: the car always shows, only the open doors come and go, and the distance stays. On the full-width screens the doors are then our own parts too, because the fixed layer ends below the cover. What stands for a value stays hidden until the car has sent one.
With the hidden part `DoorsOverTheSpeed` instead (`doors_over_the_speed` in `Scene`), the car lies over the numbers of the speed, comes and goes with the open doors, also while driving, and the distance stays. Its picture brings its own piece of the background, so that it covers the numbers.

**Strips that slide:** `add_slider` puts a strip behind a window, and the helper slides it: `HorizonBall` with the power, `UsingColumn`, `ChargingColumn`, `BatteryColumn`, `TemperatureColumn`, `RangeColumn` and `SpeedColumn` (0 to 240) like the liquid in a
thermometer (a strip half dark, half lit), or like the mark of an edgewise meter. `Dials` says what the last two reach from and to. `RisingCharge` rises from the bottom in the same tube as `UsingColumn` and covers it only while the car charges. `PowerBall` goes up with the power and down with the charge. `PowerTape` holds the numbers of the power on its uneven scale, the highest at the top, and is taller
than its window by the whole scale from -80 to 80, so that the current power always stands in the middle. `SpeedTape` (0 to 240) and `BatteryTape` (0 to 100) do the same for speed and battery, as on the drums of `drum`. A strip wider than its window slides sideways. `front` lies over it, for example with a round hole, or with a ring and two ends where the numbers fade into the background.

**Bars:** `SpeedBar1` to `SpeedBar48`, `PowerBar1` to `PowerBar16`, `BatteryBar1` to `BatteryBar15` and `TemperatureBar1` to `TemperatureBar16` light one after another with the value, and any of them may be missing. Those of power and temperature grow from
their zero to both sides: eight bars below it, eight above, 5 degrees each for the temperature. Beside a `TemperatureNeedle`, those of the temperature fill up from the coldest one instead. `BatteryPictures` is a strip of pictures of which one shows at a time, such as the
phases of the moon in `atlas` and the circle on the globe of `capsule`. `SpeedLine1` to `SpeedLine49` are a line that climbs a scale which is not straight: only the nearest one shows, and the helper moves it the rest of the way. `LimitLine1` to `LimitLine31` stand on
such a scale every 5 km/h, and the one 5 km/h above the limit shows. `PowerLine1` to `PowerLine33` climb the same way on the scale of the power, from 80 kW of charging to 80 kW of use, with zero in the middle.

**The distance in place of the speed:** with the hidden part `DistanceOverTheSpeed` (`distance_over_the_speed` in `Scene`), the distance covers the numbers of the speed, for 4 seconds after it was changed. An open door goes before it.

**What a warning colours:** `LowBatteryBar1` to `LowBatteryBar3` are the lowest bars of `BatteryBar` in red, and lie over them while the battery is low. `FrostBar1` to `FrostBar16` do the same for `TemperatureBar` in ice blue, never in red. `LowBatteryColumn` and `FrostColumn` are such twins of a sliding column.
`LitBattery` and `LitOutside` lie over the numbers as `LitSpeed` does (`LIT_NUMBERS` in `designs/assembly.py`). `LitPower` shows the power in green while the car charges, in looks whose `Wheels` have `charging_glows`.
Where red numbers would be hard to read, `warned` in the look draws them otherwise: dark in a lit window in `cockpit` and `submarine` (`in_a_bright_window`), and white in `diodes` (`inked`).

**The tires:** `TireCounter`, `TireNeedle` (`tire` in `Dials`, 2 to 4 bar, red up to 2.3, a fifth below the 2.9 from which `LowTire` warns), `TireColumn` and `TireBar1` to `TireBar10`, which fill the same scale, show the lowest of the four. `LowTireLamp` and `FlatTireLamp` light up with the signs in another place. In a `Layout` only `tire` has a place, and `flat` shares it (`with_flat_tire` in `designs/drawn_look.py`). Limits: the maker's own screens warn from 2.3 bar down and above 4.0. Tesla's manual for the Model 3 has an amber sign for too little air and a red one for far too little, without numbers; a guide (sentrypro.app) says the first comes at 20 % below the recommended pressure. The manual also says that a tire loses 0.07 bar for every 6 degrees less.

**The power in fine steps:** `PowerStep1` to `PowerStep48` fill a band: 16 for charging, green, and 32 for use, orange, always from zero on. Only a scale that is light itself has them, never a dial with a hand or a mark: no real one lights up behind its hand. Step 16 alone serves as a sign that the car charges. `PowerFlag` is a small flag that moves along the scale with its number, on the hidden part `PowerRail`.

**The scale from the limit on:** with the hidden part `LimitToTheEnd` (`limit_to_the_end` in the look), not one of the `LimitLine` parts shows but all from 5 km/h above the limit to the end of the scale. So the scale itself turns red there, with its numbers (`RedScale` in `designs/bench.py`), which stay dark in `tourer` and `rosegold`, where red ones would shout. That suits a printed scale with a hand. On a scale that is light itself it looks as if the warning were always on, so there
`LimitToTheSpeed` (`limit_to_the_speed`) takes its place: only the mark at the limit shows, and the red grows from it as far as the car is too fast.
Such a look needs no `LimitStop`. With `limit_lies_low` the red lies below the lit bars of the speed.

**What shines with the red numbers:** `TooFastSign1` lies over a sign of the background and lights up while the car is too fast, such as the sights beside the speed in `stealth` and the lamp in the arch of `carbon`, or a red rim around the speed in `dome`, `drum` and `hifi`. A look with this sign needs no `LimitStop`.

**Gears on a road:** where a line climbs behind the gears, `put_in_front` in `tools/looks.py` gives the maker's gears a place above the lines and below every needle.

**Colours that change:** `Neon1` and `Neon2` lie over the background and fade in and out, so that the light goes from the colour of the background to theirs and back in 24 seconds (`SECONDS_FOR_ALL_COLOURS`).

**Brake light beside the phone:** the maker shows none there. `BrakeLight` is our own part, and the helper lights it from the car's values. Seen working in the car.

**Needles:** a part with `pointerPic`, `pointerSize`, `fixedPoint` (the hub in the picture), `rotationPoint` (the hub in the part) and
`startAngle` (where it rests). Copy the maker's `Pointer_Speed` and use an id from `NEEDLES`. The display draws parts
as they come in the file, and `Look.build` writes them there by the number at the end of their key. So needles need the highest ones: first those of small dials, then the hands of the clock, then the needle of the speed with its stop (`NEEDLES_IN_ORDER`). A hidden part `Dials` says how far they turn, as
`speed 0 240 264 battery 0 100 260`: name, lowest value, highest value, degrees between. With a negative number of degrees a hand turns to the left. Without the part the numbers at the top of `helper/extras.c` hold. `RangeNeedle` points to the range in kilometres and needs the word `range` there. `HourHand` and `MinuteHand` follow the clock and need the hidden part `Time`.

**The stop for the needle:** `LimitStop` is a needle that waits 5 km/h above the speed limit, on the dial of the speed. `LitStop` lies over it and shines while the car is too fast. The speed needle slips under both, because it always
shows the true speed. The counter `LitSpeed` lies exactly over `Speed`, with numbers that look lit from inside, and fades in at the same moment. Numbers that fade cannot lie over each other, so there the usual ones go out while the red ones light up. `stop` in `designs/too_fast.py` draws the arm, and every look gives its own clamp;
the needle must reach at least 6 points over the arm's tip. Only `boulevard`, `vintage`, `capsule`, `cockpit`, `atlas` and `turbine` have such a stop. In all others the scale itself turns red, or one line of it (`LimitLine1` to `LimitLine31`), and `carbon` has a lamp.

**Covers:** two parts of the maker, `TextView1` and `TextView3`, hide the pages while they are not swiped in. They lie above the fixed layer and cannot move, so nothing on that layer may reach under
them, neither the brake light nor the doors.

**On the real panel:** the chip changes the whole panel with `MI_DISP_SetLcdParam`: brightness (the maker starts it at 45), contrast, hue, saturation, sharpness, and the table it turns its inner colours into red, green and blue with.
The functions of that name in the maker's `BrightnessHelper` are empty. The maker's interface sets the brightness once while it starts. If `colours.txt` lies beside the starter library, `colours` sets its numbers during the first
15 seconds: brightness, contrast, hue and saturation from 0 to 100, and, if wanted, the table. `tools/build_helper.py` takes the owner's own from `local/colours.txt`. The steering wheel can hide the lower edge.

Read by eye in the car at night, on one display:

| Number | Value | How it was read |
|---|---|---|
| Brightness | 47 | The highest at which black does not turn grey. With 42, shades below 15 of 255 could not be told from black, with 47 those below about 8 |
| Contrast | 35 | The highest at which boxes slightly darker than white can be seen. With 50, all shades above about 230 looked the same |
| Saturation | 50 | Fine stripes of two pure colours look like an even field of their mixture. With 100, strong colours come out too bright |
| Hue | 50 | The same picture |
| Table | 4 | The same picture: with 3, which the maker sets, cyan does not fit. That 3 and 4 stand for the older and the newer standard of television is a guess |
| Sharpness | 0 | No seams around lines |

- **Curve:** with these numbers, a field that melts into stripes of full colour gives a gamma of 1.9 for white and for dark grey, and 2.0 for red, green and blue.
- **White:** pure white looks bluer than the white of a phone. (255, 241, 224) came closest, so all pictures are mixed that much warmer (`WARMER`).
- **Dark shades:** what the panel swallows is drawn up to twice as light (`shade_on_the_panel` in `assembly.py`), black stays black. A background that lives from shades below 15 needs more light in its scene, as `carbon` did.
- By day, the numbers have not been checked.

## Tests

    .venv\Scripts\python -m unittest discover -s tests

They compile the correction, the demo, the needles and wheels, and the themes for the PC. Tests that need the maker's files look for them in
`captures/2026-12-26_first/` and skip without them: the screens in `res/ui`, the interface library in `res/lib`, `libeasyui.so` in
`rootfs`. A green run without these files says nothing about the looks. The tests of a look also need it built, and those of the package need `tools/build_helper.py`. `starter.c` itself runs only on the display.

## Not known

- Whether another display or car variant works. What would be needed stands under Another display.
- Whether the tire pressures agree with the car's own screen, and whether 2.9 bar is the right limit: a tire filled to 2.9 at 20 degrees has about 2.7 at 0, so the amber sign may come on cold mornings.
- Whether the car's heading or the angle of its steering wheel could be shown. Neither is among the values the controller sends.
- Whether Android Auto stays connected on every long drive; on the first one it did.
- The other versions of the controller, and whether it would accept a changed program.
- Whether any seller of related displays has an update for the car software of late 2026. None was found by 2026-12-29. The highest controller version found anywhere is 0.3.25 from August 2024, for a
  9-inch display; the one here calls itself `V0.3.25_1600_600`.
