Atari800Win PLus 4.2 with the TjLaZer 2026 changes, built from source.

**To use:** download the zip, unzip it into a new folder, run `Atari800Win.exe`. Keep `SDL.dll` next to the exe.

**Upgrading an old install:** unzip everything over the old folder. If you copy by hand, take `Atari800Win.exe`, `SDL.dll` and the `Help` folder, and make sure `SDL.dll` is the one from this zip: an older one already in the folder causes clicking sound.

**What is new compared with 4.1**
- Window sizes 1008x720 and 1344x960, and a full screen that works on Windows 10 and 11
- Stretch modes at every size, plus a fuzzy "80's TV" mode
- 23 more cartridge (.car) types, including Street Fighter II and DCart (Winter Games)
- The maximize button changes the window size on every click
- Help works again: it is now an HTML page that opens in the web browser
- Speaker icon on the status bar: click to mute or unmute
- A USB joystick can be unplugged and plugged back in while the emulator runs
- "When Atari crashes" no longer locks the program up
- From Jaskier's unreleased 4.2 work: SDL sound output and the Olivier palettes

Details are in `CHANGELOG_TjLaZer.txt` and `BUILDING_4.2_TjLaZer.txt` inside the zip. Source: branch `4.2-tjlazer`. Licence: GNU GPL.

Based on Atari800Win PLus by Tomasz Szymankowski, Marcin Lewandowski (Jaskier) and the Atari800 team.
