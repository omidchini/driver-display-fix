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

**Choose a look:** swipe the sidebar in from the right, press **THEME**, then the picture of the look you want. **MORE** turns the page. This works only in P. The display restarts, and the phone connects again.

**Undo everything:** pull out the stick and restart the display.

### If something goes wrong

| What you see | What to do |
|---|---|
| Everything looks as before | Look for `not_changed.txt` on the stick: it says why. If there is none, the stick was not read. Restart once more, then check that the files are at the top of the stick and not in a folder |
| Still nothing | The stick may be laid out as GPT instead of MBR. Try another stick |
| A dark or stuck screen | Pull out the stick and restart the display |
| The battery is always too high or too low | Write a new reading into `battery.txt` (step 4) and restart the display |
| No **THEME** button | The car is not in P |

## The looks

Nine looks, each inspired by the style of a time and drawn from scratch, with no name, logo or picture of a car maker. A tenth, **ORIGINAL**, keeps the maker's look and only corrects the values.

**Wood and round dials, late 1960s**

![Round dials in wood, by day and glowing green by night](docs/wood_1960s.webp)

In every look, the speed limit stands right beside the speed. From 4 km/h over the limit, the speed glows red, and a small mark on the dial shows where that is.

**Art Deco, 1930s**

![Fan-shaped dials in green and brass, by day and by night](docs/art_deco.webp)

**Number tubes, 1970s laboratory**

![Glowing number tubes in brushed metal, by day and by night](docs/number_tubes.webp)

**Star atlas, jukebox, chronograph, ship's bridge and 1980s digital**

![Five more looks, by day on the left and by night on the right](docs/more_looks.webp)

## What it corrects

| Value | What the display showed | With this project |
|---|---|---|
| Battery | Always 100 % | Worked out from the range, which is still right |
| Power | Jumps between both ends of the scale | Estimated from the speed |
| Mileage | An old value whenever the car is parked | The last right value the car sent; it never goes back |
| Speed | 237 km/h while the car is switched off | 0 |
| Tires | 0 until the car has driven | The last known pressure until a new one arrives |
| Phone link | The display takes the phone's address back after 30 seconds | The phone keeps it for 10 days |

It only changes what this add-on display draws. It sends nothing to the car, and the car's own mileage is never touched.

## Does it fit your display?

It was made on one display: interface 1.0.7 UI02, controller 0.3.25, 1600 x 600 points. The program checks the interface itself. If yours is another one, it changes nothing and leaves the
file `not_changed.txt` on the stick.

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

Did you try another one? Please [open an issue](https://github.com/omidchini/driver-display-fix/issues) with the versions from its settings and the text of `not_changed.txt`.

**Never load another controller version onto the display.** This project does not need it, and no way back is known. Owners who loaded a file for a slightly different display were
left with a [dead screen](https://teslamotorsclub.com/tmc/threads/hansshow-displays-model-y-all-types-sizes.317377/page-50). As of 29 December 2026, we found no update by any seller that corrects the
values since the car updates of late 2026.

## What is not proven yet

- **This way of installing it.** It passes its tests on the PC. An earlier version, installed by hand, runs in one car.
- Every look on a real display, except an earlier version of the one with the wood: how smoothly they move, and whether their colours are right.
- The power value. It moves with the car, but nobody has compared it with the real one.
- The battery value below 33 % and above 80 %. Between them, on one car, it was never more than 1 point off.
- Any display or car other than the one this was made for.

## Your own look, and all the details

[AGENTS.md](AGENTS.md) explains how everything works, how to build it yourself and how to draw your own look, for AI agents and for anyone who wants to know. Please publish only looks you drew
yourself, without logos or screens of a car maker.

## Licence

The code, the looks, the films and the texts are under the [MIT licence](LICENSE). The fonts in `fonts` are under the SIL Open Font License 1.1: [Inter](fonts/OFL.txt), [Saira](fonts/saira-OFL.txt),
[EB Garamond](fonts/garamond-OFL.txt), [Josefin Sans](fonts/josefin-OFL.txt) and [Rokkitt](fonts/rokkitt-OFL.txt). The maker's programs, screens and pictures are not included and not covered.

If something here should not be public, please open an issue.
