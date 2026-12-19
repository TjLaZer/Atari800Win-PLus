# Atari800Win PLus 4.2 – TjLaZer edition

Atari800Win PLus is an Atari 8-bit computer emulator for Windows (400/800, XL/XE and the 5200 console). The last official release was 4.1 in January 2012. This fork picks up the author's unreleased 4.2 work and adds fixes so the emulator is comfortable to use on Windows 10 and 11, on large monitors, and with newer cartridge files.

**Download:** get the latest zip from the [Releases page](../../releases/latest), unzip it into a new folder and run `Atari800Win.exe`. Keep `SDL.dll` in the same folder as the exe.

## Upgrading an existing install

The simplest way is to unzip the whole release over your old folder and let it replace files. Your settings are kept in the Windows registry, not in the folder, so they are not touched.

If you copy files by hand, coming from 4.1 you need at least:

- `Atari800Win.exe`
- `SDL.dll` from this release, next to the exe. **If the folder already has an `SDL.dll`, replace it**: a different version causes clicking sound.
- the `Help` folder (without it the emulator runs, but help says the page was not found)

The old help files `ATARI800WIN.HLP`, `ATARI800WIN.GID` and `Atari800Win.cnt` are no longer used and can be deleted. If you added cnc-ddraw (`ddraw.dll`, `ddraw.ini`) to get full screen working on Windows 10 or 11, remove it; full screen now works without it.

Coming from 4.1, the first start may tell you that some settings were cleared, because 4.2 stores them in a newer layout.

## What is new compared with 4.1

### Display
- **Bigger windows:** 1008x720 (3x) and 1344x960 (4x), next to the original 336x240 and 672x480. Double-click the title bar or click the maximize button to step through the sizes, or pick one in *View → Graphics options*.
- **Full screen that works on Windows 10 and 11:** Alt+Enter now gives a borderless full-screen window. The old DirectDraw full-screen mode fails on current Windows.
- **Stretch modes at every size:** Normal, Smooth, Scan lines and HiEnd now work in the big windows and in full screen.
- **New "80's TV" stretch mode:** a soft, slightly blurred picture with scan lines, like an old TV set. Find it under *View → Stretching*.
- **Sharp picture with display scaling:** the program tells Windows not to blur it on high-DPI screens.
- **Maximize button fixed:** every click changes the window size. On Windows 10 and 11 many clicks used to be ignored.
- When a bigger size does not fit where the window stands, the window shifts just enough to fit on the screen without going under the taskbar, and goes back to its place when you return to a smaller size.

### Cartridges
23 more `.car` cartridge types can be loaded:

| .car type | Cartridge |
|---|---|
| 50, 51 | Turbosoft 64 KB / 128 KB |
| 52 | Ultracart 32 KB |
| 53 | Low bank 8 KB |
| 54, 55, 56 | SIC! 128 KB / 256 KB / 512 KB |
| 60 | Blizzard 32 KB |
| 61 | MegaMax 2 MB |
| 63 | MEGA 4 MB (Street Fighter II) |
| 64 | MegaCart 2 MB |
| 69, 70 | aDawliah 32 KB / 64 KB |
| 75 | Atarimax 1 MB (new layout) |
| 104–111 | J(atari)Cart 8 KB to 1 MB |
| 112 | DCart 512 KB (Winter Games) |

Cartridges that bring their own disk routine (disk-to-cartridge conversions, DCart) now work with the SIO patch switched on.

### Joystick
- Unplugging a USB joystick while the emulator is running no longer brings up an error box that could only be ended from the Task Manager.
- A joystick that is plugged back in is found again automatically within a few seconds. No restart needed.

### When the Atari crashes
- The *Misc → When Atari crashes* options no longer leave the program stuck. With "Ask what to do", "No" is the default answer.
- Typing CONT in the monitor without fixing anything stops the emulation instead of asking again and again.
- Any cold start, or attaching a cartridge, gets a crashed Atari running again.

### Sound
- New speaker icon on the status bar, third from the left. It shows whether sound is on or muted, and a click on it mutes or unmutes.

### Help
- *Help → Help Topics*, F1 and the "?" in dialogs work again. Windows 10 and 11 cannot open the old help file format, so the help is now an HTML page that opens in your web browser, with the original contents list, pictures and cross-links.

### From Jaskier's unreleased 4.2 branch
- Sound output through SDL, with a simpler Sound options dialog.
- "Adjust external palette" option, and two new palettes: `OlivierN.act` (NTSC) and `OlivierP.act` (PAL) in the `Palette` folder.

## What has been tested

Tested on Windows 11 in December 2026: start-up, games at full speed, sound, all four window sizes, the maximize button, full screen, all stretch modes, the Street Fighter II and Winter Games cartridges, and joystick unplug and re-detection.

Not individually tested: the other 21 cartridge types inside the emulator (they share one piece of code, which was tested on its own) and the crash-handling changes. If something does not work for you, please open an issue.

Settings are stored in a newer layout than 4.1 used, so the first start may tell you that some settings were cleared.

## Building from source

The work is on the [`4.2-tjlazer`](../../tree/4.2-tjlazer) branch. Every push to it is built automatically by GitHub Actions; see `.github/workflows/build.yml`.

To build on your own PC you need Visual Studio 2022 with the C++ desktop workload and the MFC component. Open `Build\Vs2010\Atari800WinPLus.sln`, accept the upgrade prompt and build *Release / Win32*. The exe is written to the `Distribution` folder. More detail is in `BUILDING_4.2_TjLaZer.txt`.

Every change in the source is marked with a `4.2 TjLaZer` comment, and `CHANGELOG_TjLaZer.txt` describes them in plain words. The untouched original code is on the `4.1` and `4.2` branches.

## Credits

- **Atari800** emulator core: David Firth and the Atari800 development team
- **Atari800Win:** Richard Lawrence
- **Atari800Win PLus:** Tomasz Szymankowski, Piotr Fusik, Marcin Lewandowski (Jaskier)
- **4.2 TjLaZer edition (2026):** TjLaZer, with the code changes written with the help of Claude (Anthropic)

This fork is based on [Jaskier/Atari800Win-PLus](https://github.com/Jaskier/Atari800Win-PLus).

## Licence

GNU General Public License; see `gpl.txt`. The program comes with no warranty.
