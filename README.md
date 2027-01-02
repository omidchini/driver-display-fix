# Driver display fix

Corrects the wrong values an Onlysay 10-inch add-on driver display shows in a Tesla Model 3 or Y since the car updates of late 2026, and gives it new looks to choose from.
Everything runs from a USB stick. Pull the stick out, restart the display, and it starts the way its maker built it.

![Dials like in a cockpit of the 1950s: doors, distances, driving, braking, and nightfall](docs/cockpit.webp)

This is a film from the PC with made-up values, not from the car. On the left is the wide screen, on the right the narrow one beside Android Auto or CarPlay.

> **Read this first**
>
> - This is a hobby project, made for one display in one car. It comes without any warranty, and you use it at your own risk.
> - **The car's own screen is what counts**, above all for speed, warnings and mileage. Never rely on this display.
> - Set it up while parked. Whether you may use an extra display on the road depends on your country; that is yours to check.
> - Not connected with, approved by or paid for by Tesla, Onlysay or any other company named here. Their names only say which car and which displays this is about.

## Set it up

You need a Windows PC, an empty USB stick of up to 32 GB, and about 10 minutes.

1. **Check your display.** Open its settings and look at the versions. The interface has to be **1.0.7 UI02**. [Other versions?](#does-it-fit-your-display)
2. **Prepare the stick.** Plug it into the PC, right-click it in Explorer, choose **Format** and pick **FAT32**. This erases the stick, so make sure it is the right one.
3. **Copy the files.** Download `driver-display-fix.zip` from the [latest release](https://github.com/omidchini/driver-display-fix/releases/latest), unpack it, and copy everything inside to the stick.
4. **Tell it your battery.** Open `battery.txt` on the stick and write down what your car shows right now, percent and range together, such as `72 % 388 km` or `72 % 241 miles`. Do this with more than half a charge.
5. **Start it.** Eject the stick, plug it into the parked display and restart the display. Leave the stick in.
6. **Compare.** Battery, range, speed and mileage should match the car's own screen.

**Choose a look:** swipe the sidebar in from the right, press **THEME**, then a group and the picture of the look you want. **MORE** turns the page, and **BACK** leads out of the group. This works only in P. The display restarts, and the phone connects again.

**Undo everything:** pull out the stick and restart the display.

**You have version 1.0?** Delete everything on the stick except `battery.txt`, then copy everything from the new download except its `battery.txt`.

### If something goes wrong

| What you see | What to do |
|---|---|
| Everything looks as before | Look for `not_changed.txt` on the stick: it says why. If there is none, the stick was not read. Restart once more, then check that the files are at the top of the stick and not in a folder |
| Still nothing | The stick may be laid out as GPT instead of MBR. Try another stick |
| A dark or stuck screen | Pull out the stick and restart the display |
| The battery is always too high or too low | Write a new reading into `battery.txt` (step 4) and restart the display |
| The **THEME** button is grey | The car is not in P |

## The looks

Forty-nine looks, each inspired by the style of a time or a place and made from scratch, with no name, logo or picture of a car maker. **ORIGINAL** keeps the maker's look and only corrects the values. With **RANDOM**, the
display shows another look at every start: of all looks, or only of one group. The groups are old-school, modern, digital, vehicles and fantasy, with ten looks each. The brass, leather, glass, wood and rust in most of them are calculated, with light that is followed ray by ray, and not photographed.

**A watch without a back**

![A watch whose wheels turn along with the hands, by day and by night](docs/skeleton.webp)

In the middle, the steel wheels turn with the speed and the brass ones with the power. The small ones between the dials turn with the following distance.

**Of their time**

![Wood and round dials, Art Deco, jukebox, chronograph, ship's bridge, steam engine and railway station, by day on the left and by night on the right](docs/looks_of_their_time.webp)

In every look, the speed limit stands close to the speed. From 5 km/h over the limit, the speed turns red, and in most looks the scale is red from there on.

Four lamps light up only when needed: a battery at 15 % or less, 3 °C or colder, a tire below 2.9 or above 3.7 bar, and a cup of coffee after two hours of driving. The sign for the tires turns from orange to red at 2.3 bar or less. A door that opens while you drive blinks.

**After sports cars and dashboards**

![Stealth, carbon, bronze, turbine, floating dial, turned steel, grand tourer, digital and amber, by day on the left and by night on the right](docs/cars.webp)

In stealth and bronze, a small car takes the place of the speed while a door is open. While driving, the two take turns. Turbine is part of the source here, but not of the download.

**Not in the pictures yet**

The pictures on this page show version 1.1. Most of these looks have been redrawn since then, closer to what inspired them. And there are twenty-eight more: a car of 1937 with turned metal and red lacquer, a dashboard of 1960 under one glass dome, numbers on turning drums from the 1970s, a rally car, a hi-fi amplifier with lit meters, a control room of green enamel with a lit diagram of the energy and a wheel that turns with the car, an airship, an old tram, a speedboat, a dial of 1939 with a glowing glass bead in place of the needle, a speed that climbs a column as in cars of 1959, tubes of rose gold on quilted leather, five dials in silver rims on carbon, a dome of glass lit from inside between two wings, a wall of dots of light, a screen of 1985 with a road in it, gold on black lacquer, a moon buggy in golden foil, whose switches flip with the doors and the lights, half a ring of numbers around a polished dome as in a car of 1949, three picture tubes in walnut, red diodes behind smoked glass, the amber screen of a jet, the glowing bars of the first digital dashboards above a floor of fine lines, a green band that climbs beside a hill of light as in a sports car of 1984, an orange arc as in a roadster of 1999, one yellow dial between two dark screens, mother-of-pearl in walnut as in open cars of the 1930s, and a space capsule with a globe.

**Stars and machines**

![Star atlas, submarine and bullet train, by day on the left and by night on the right](docs/more_looks.webp)

**Number tubes, 1970s laboratory**

![Glowing number tubes of glass in brushed metal, by day and by night](docs/number_tubes.webp)

## What it corrects

| Value | What the display showed | With this project |
|---|---|---|
| Battery | Always 100 % | Worked out from the range, which is still right |
| Power | Jumps between both ends of the scale | Kilowatts, estimated from the speed. The scale gives small powers more room, because normal driving needs less than 20 most of the time |
| Mileage | An old value whenever the car is parked | The last right value the car sent; it never goes back |
| Speed | 237 km/h while the car is switched off | 0 |
| Tires | 0 until the car has driven | The last known pressure until a new one arrives. Some looks show the lowest of the four, or the fullest if it has too much air |
| Phone link | The display takes the phone's address back after 30 seconds | The phone keeps it for 10 days |

It only changes what this add-on display draws. It sends nothing to the car, and the car's own mileage is never touched.

## Does it fit your display?

It was made on one display, 10 inches wide: interface **1.0.7 UI02**, controller 0.3.25, 1600 x 600 points.

> **You have a 9-inch display? Don't expect it to work there yet.** Nobody has tried it. The program checks the interface, and on any other one it corrects nothing and leaves the file `not_changed.txt` on the
> stick. The picture may be turned or stay black meanwhile, because the stick also brings the settings of the 10-inch display. Nothing on the display itself is changed: pull out the stick and restart it.
> We would like to make it work, and need somebody with such a display for that: [here is how](#help-with-another-display).

Such displays are sold under many names. The ones below look related, but **none of them has been tried**.

| Sold as | Why it may be related |
|---|---|
| Onlysay, 10 inch | The display this was made on |
| Displays without a brand name, 10 inch, Linux, 1600 x 600 | Same size, system and number of points, according to [one listing](https://www.amazon.com/2019-2024-2017-2023-Wireless-Bluetooth-Synchronous/dp/B0DGT52DDG) |
| VERKOKAPPA T3, 9 inch | Its [update guide](https://manuals.plus/m/3c92dc4fba0326f5a1e8342054738d7160c64b9aa44c38ae16622118ade8c137) names the same parts of the system: zkgui, zkos and zkloader |
| Hansshow, 9 inch, with Linux, the version of about 2022 to 2024 | The closest one: an owner [shows](https://teslamotorsclub.com/tmc/threads/hansshow-9%E2%80%9D-screen-update-file.277166/page-5) the same controller version 0.3.25 and the same phone link 1.47.05 |
| TESERY, 9 inch | Its [update guide](https://www.tesery.com/blogs/tesla-accessories-information/aftermarket-instrument-panel-fix-tesla-model-3-model-y-missing-issue) uses the same system of version numbers |

Similar to look at, but with no sign yet that the inside is the same: [VJOYCAR Y3 Linux](https://www.vjoychina.com/product/y3-linux-smart-dashboard-for-tesla/), 8.8 inch, and TESPLUS, 10.25 inch.
Displays that run Android are something else, and nothing here works on them. The same goes for the newer Hansshow F9 and T9: their controller has another name (`HJ01` or `XHY02`).

### Help with another display

1. Look up the versions in its settings, and [send them in](https://github.com/omidchini/driver-display-fix/issues/new?template=other-display.yml). That takes 2 minutes and already helps.
2. If you know your way around a PC: copy the display's files to your PC and let our tool compare them. It prints a few lines you can add to your report. The files themselves stay with you.
3. If you write programs: make the values right first, then the looks, and send a pull request. [AGENTS.md](AGENTS.md#another-display) has each step.

**Never load another controller version onto the display.** This project does not need it, and no way back is known. Owners who loaded a file for a slightly different display were
left with a [dead screen](https://teslamotorsclub.com/tmc/threads/hansshow-displays-model-y-all-types-sizes.317377/page-50). As of 29 December 2026, we found no update by any seller that corrects the
values since the car updates of late 2026.

## What is not proven yet

- **Any display or car other than the one this was made for.** There it starts from the stick, and Android Auto works beside the looks of version 1.0.
- The looks with calculated light at night on the road. They have been on one short drive by day; otherwise they were seen with made-up values, while parked. Beside Android Auto, only `jukebox` and `skeleton` have been tried.
- The looks without a picture above, and the redrawn ones. They have not been on a display yet.
- The tire pressures and the warning for them. Nobody has compared them with the car's own screen.
- Apple CarPlay, and long drives with this version.
- The red warning and the speed limit on the road. So far they were seen with made-up values, while parked.
- The power value. It moves with the car, but nobody has compared it with the real one.
- The battery value below 33 % and above 80 %. Between them, on one car, it was never more than 1 point off.

## Your own look

New dials are welcome, and there is still room on the stick.

1. [Show your idea](https://github.com/omidchini/driver-display-fix/issues/new?template=new-look.yml), so that two people don't draw the same. A drawing on paper is enough.
2. Build it from the plain example. You need Python, Chrome and the display from above, because the look is built on top of the screens in your own display. You can also let an AI agent build it: give it
   [AGENTS.md](AGENTS.md#looks).
3. Draw everything yourself, with no names, logos or screens of a car maker.
4. Don't let too much move. The display has little memory: one large needle, small ones for the rest.
5. Send a pull request with pictures by day and by night. [What belongs in it](AGENTS.md#sending-in-a-look-or-another-display).

[AGENTS.md](AGENTS.md) also explains how everything works inside, for AI agents and for anyone who wants to know.

## Say thanks

This is free and stays free. If it helped you and you want to buy me a coffee: [ko-fi.com/omidchini](https://ko-fi.com/omidchini). It buys no support and no promises, and a report about your
display helps just as much.

## Licence

The code, the looks, the films and the texts are under the [MIT licence](LICENSE). The fonts in `fonts` are under the SIL Open Font License 1.1: [Inter](fonts/OFL.txt), [Saira](fonts/saira-OFL.txt),
[EB Garamond](fonts/garamond-OFL.txt), [Josefin Sans](fonts/josefin-OFL.txt) and [Rokkitt](fonts/rokkitt-OFL.txt). The maker's programs, screens and pictures are not included and not covered.

The moon in the star atlas and the Earth in the space capsule come from NASA's Scientific Visualization Studio: the [CGI Moon Kit](https://science.nasa.gov/svs/cgi-moon-kit), the [Earth by day](https://science.nasa.gov/svs/equirectangular-projected-earth-for-largest-3)
(visualization by Greg Shirah, Blue Marble data courtesy of Reto Stockli, NASA/GSFC) and the [Earth at night](https://science.nasa.gov/svs/earth-at-night-2012) (Robert Simmon, data of the satellite Suomi NPP). NASA does not endorse this project.

If something here should not be public, please open an issue.
