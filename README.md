# Driver display fix

Corrects the wrong values an Onlysay 10-inch add-on driver display shows in a Tesla Model 3 or Y since the car updates of
late 2026, and gives it dials of your own, which you can switch in the display's sidebar. Everything runs from a USB stick. Pull the stick out, restart the display, and it
starts the way its maker built it.

![The plain example look by day and by night, with example values](docs/plain_look.png)

> **Read this first**
>
> - This is a hobby project for one display in one car. It comes without any warranty, and you use it at your own risk.
> - **The car's own screen is what counts**, above all for speed, warnings and mileage. Never rely on this display.
> - The battery value is worked out from the range with a number measured on one car. **On another model it is wrong until
>   you change that number** (see below). The power value is an estimate, not a measurement.
> - Set it up while parked. Whether you may use an extra display on the road depends on your country; that is yours to check.
> - Not connected with, approved by or paid for by Tesla, Onlysay or any other company. Their names only say which car and
>   which display this is for.

## What it corrects

| Value | What the display showed | With this project |
|---|---|---|
| Battery | Always 100 % | Worked out from the range, which is still right |
| Power | Jumps between both ends of the scale | Estimated from the speed |
| Mileage | An old value whenever the car is parked | The last right value the car sent; it never goes back |
| Speed | 237 km/h while the car is switched off | 0 |
| Colours | Washed out | As strong as you like, if you set them |
| Tires | 0 until the car has driven | The last known pressure until a new one arrives |
| Phone link | The display takes the phone's address back after 30 seconds | The phone keeps it for 10 days |

It only changes what this add-on display draws. It sends nothing to the car, and the car's own mileage is never touched.

## Does it fit your display?

It was made on one display: interface version 1.0.7 UI02, controller version 0.3.25, 1600 x 600 points. Look these up in the
display's settings. With other versions, expect that it does not work.

**Never load another controller version onto the display.** This project does not need it, and no way back is known.

## What you need

- A Windows PC with Google Chrome (it draws the dials).
- A USB stick of up to 32 GB that you can erase, and an adapter if it does not fit the display's USB port.
- Your car, parked, and about an hour.
- The display and the PC in the same home Wi-Fi. The display lets everyone in that network in without a password, so do not
  do this in a network you share with strangers.

## Set it up

Type all commands into one PowerShell window. `192.0.2.10` stands for your display's address and `E:` for your USB stick; put in
your own.

### 1. Get the PC ready

1. Install Python and ADB, a small program that talks to the display. Then close PowerShell and open it again.

   ```powershell
   winget install --id Python.Python.3.12 -e
   winget install --id Google.PlatformTools -e
   ```

2. Download this project (**Code**, then **Download ZIP**), unpack it, and go into its folder:

   ```powershell
   cd $HOME\Downloads\driver-display-fix-main
   ```

3. Prepare it:

   ```powershell
   py -3.12 -m venv .venv
   .venv\Scripts\python -m pip install -r requirements.txt
   ```

### 2. Connect to the display

1. Look in the display's settings for its versions and compare them with [Does it fit your display?](#does-it-fit-your-display)
2. Switch Bluetooth off on your phone, so that the display does not connect to it instead. In the display's settings, connect it to your
   home Wi-Fi. Your router shows which address it got.
3. Check that the PC reaches it. `ADB over Wi-Fi (5555): open` is what you want to see:

   ```powershell
   .venv\Scripts\python tools\find_display.py 192.0.2.10
   adb connect 192.0.2.10:5555
   ```

   No answer? Switch the display's Wi-Fi off and on again.

### 3. Copy your display's own files

They belong to its maker, so they are not part of this project. This only reads:

```powershell
mkdir captures\display
adb pull /res/ui captures/display/ui
adb pull /res/etc/EasyUI.cfg captures/display/EasyUI.cfg
```

Keep this folder. The look is built from it.

### 4. Put in your car's range

The battery value is worked out from the range, so the program has to know the range at 100 %. Read the car's battery percentage
and the display's range at the same moment, best above 50 %, and calculate:

    range in miles / (battery percentage - 1.7) x 98.3          (kilometres / 1.609 = miles)

For example 241 miles at 72 % are 337. Open `helper\correct.c` in an editor and put your number in place of 336.2:

```c
static const double FULL_RANGE_MILES = 336.2, PERCENT_LEFT_AT_NO_RANGE = 1.7;
```

### 5. Build

```powershell
.venv\Scripts\python tools\plain.py captures\display\ui "C:\Program Files\Google\Chrome\Application\chrome.exe"
.venv\Scripts\python tools\sidebar.py captures\display\ui "C:\Program Files\Google\Chrome\Application\chrome.exe"
.venv\Scripts\python tools\build_helper.py captures\display\EasyUI.cfg
```

The first line draws the example look, the second the maker's look with a button for switching. Leave both out if you want to keep the
maker's look and only correct the values.

### 6. Try it without the stick

This runs from the display's memory. Whatever happens, the display restarts by itself after 10 minutes and is as before; only a
small file with mileage and tires stays, and the longer phone address time.

```powershell
.venv\Scripts\python tools\trial.py adb 192.0.2.10 check
.venv\Scripts\python tools\trial.py adb 192.0.2.10 start
```

`check` has to print `ok` on every line; stop here if it prints `FAILED`. After `start` the screen goes dark for a few seconds.
Compare battery, range and mileage with the car's own screen. If a value is wrong, wait for the restart and go no further.

### 7. Prepare the stick

1. Plug it into the PC and check how it is laid out. `PartitionStyle` has to say `MBR`:

   ```powershell
   Get-Disk | Where-Object BusType -eq USB | Format-Table Number, FriendlyName, PartitionStyle, Size
   ```

   If it says `GPT`, use another stick or convert it to MBR first. Converting erases it.
2. In Explorer, right-click the stick, choose **Format** and pick **FAT32**. This erases everything on it, so make sure it is the
   right one.
3. Copy the files, with your own drive letter in the first line. For the corrected values **and** both looks:

   ```powershell
   $stick = "E:"
   Copy-Item build\stick\* "$stick\" -Recurse
   Copy-Item build\stick\looks\plain.cfg "$stick\EasyUI.cfg"
   foreach ($look in "plain", "original") {
       mkdir "$stick\$look"
       Copy-Item "build\$look\ui" "$stick\$look\ui" -Recurse
   }
   ```

   For the corrected values with the maker's look, this is enough:

   ```powershell
   $stick = "E:"
   Copy-Item build\stick\relay, build\stick\starter.so, build\stick\EasyUI.cfg "$stick\"
   ```

4. If the colours look washed out, you can make them stronger. Try numbers while the display runs, in the order brightness, contrast,
   hue and saturation, each from 0 to 100. The maker's are `45 50 50 50`, and a restart brings them back:

   ```powershell
   .venv\Scripts\python tools\trial.py adb 192.0.2.10 colours 42 50 50 100
   ```

   To keep yours, put them on the stick:

   ```powershell
   Copy-Item build\stick\colours "$stick\"
   Set-Content "$stick\colours.txt" "42 50 50 100"
   ```

5. Eject the stick in Windows before you pull it out.

### 8. Start with the stick

1. While parked, plug the stick into the display and restart the display.
2. Compare battery, range and mileage with the car's screen again.
3. Leave the stick in. Everything runs from it.
4. To switch the look, swipe the sidebar in from the right and press **THEME**. The button is only there in P. The display restarts,
   and the phone connects again.

### If something goes wrong

| What you see | What to do |
|---|---|
| The maker's look and wrong values | The stick was not read in time or its files are not at the top. Restart the display once, then check step 7 |
| A dark or stuck screen | Pull out the stick and restart the display. It starts the maker's way |
| No **THEME** button | The car is not in P, or the stick holds only one look. Check step 7 |
| A battery value that is always too high or too low | Do step 4 again, build, and copy `relay` to the stick again |
| The PC does not reach the display | Switch the display's Wi-Fi off and on, with Bluetooth off on your phone, then `adb connect` again |

### Going back

Pull out the stick and restart the display. Two small things stay on it: the file with the last mileage and tire values, and the
longer phone address time.

## What is not proven yet

- The power value. It moves with the car, but nobody has compared it with the real one.
- The battery value to the point. On one car it was never more than 1 point off, between 33 and 80 %; below that
  nobody has checked it.
- The plain example look on a real display. It passes the tests on the PC, and the same building blocks run on the display in
  another look.
- Any display or car other than the one this was made for.

## Your own look, and all the details

`tools\plain.py` is a small, complete example to copy and change. [AGENTS.md](AGENTS.md) explains how to make your own look and
how everything works, for AI agents and for anyone who wants to know. Please publish only looks you drew yourself, without
logos or screens of a car maker.

## Licence

The code, the pictures and the texts are under the [MIT licence](LICENSE). The font Inter in `fonts` is under the
[SIL Open Font License 1.1](fonts/OFL.txt). The maker's programs, screens and pictures are not included and not covered.

If something here should not be public, please open an issue.
