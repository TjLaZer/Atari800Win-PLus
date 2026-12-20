<!-- One section per release, newest first. The build puts the section for
     the release being published at the top of its notes on GitHub.
     Heading = "## " + the release tag, exactly. -->

## v4.2-tjlazer.7
**Changes since v4.2-tjlazer.6**
- Fixed: Misc -> When Atari crashes was ignored. A crash always opened the monitor, CONT reopened it over and over, and QUIT had to be typed twice and left the emulator stuck. Now "Ask what to do" shows the question box ("No", the default, stops emulation), "Stop emulation" stops without a box or the monitor, and "Open monitor" opens it straight away. In the monitor after a crash, CONT stops emulation unless you moved the program counter, and QUIT stops emulation and then asks whether to close the emulator.
- A program that runs off into the hardware registers at $D000 is handled as a crash in the same way, instead of opening the monitor without asking.

## v4.2-tjlazer.6
**Changes since v4.2-tjlazer.5**
- Mouse capture (F12): the Windows pointer is no longer shown over the Atari screen while the mouse is captured for an emulated device (trak-ball, paddles, ST mouse and so on). F12 again brings it back.
- F12 with no mouse device selected no longer traps the pointer inside the Atari screen. It opens Mouse Options instead, and captures the mouse as soon as a device is chosen there.
- Fixed: the window could end up off the screen after being minimized.

## v4.2-tjlazer.5
**Changes since v4.2-tjlazer.4**
- Status bar: all the icons now fit in the smallest (336x240) window. The speed text used to take a fixed width and pushed the last icons off the right edge.

## v4.2-tjlazer.4
**Changes since v4.2-tjlazer.3**
- New speaker icon on the status bar, third from the left. It shows whether sound is on or muted; click it to mute or unmute.
- Smaller program file: 1.44 MB instead of 2.97 MB. Nothing was removed from the emulator; the build now leaves out library parts it never used.

## v4.2-tjlazer.3
**Changes since v4.2-tjlazer.2**
- Fixed: the window jumped to the top-left corner of the screen every time the size was changed, because its position was never saved.
- Fixed: the picture area was a few pixels too small.
- When a bigger size does not fit where the window stands, the window shifts just enough to fit on the screen, not under the taskbar, and returns to its place at a smaller size.
- Help works again. *Help → Help Topics*, F1 and the "?" in dialogs open the help as a page in the web browser; Windows 10 and 11 cannot open the old help file format. A topic on what is new in 4.2 was added.

## v4.2-tjlazer.2
**Changes since v4.2-tjlazer.1**
- Fixed: the maximize button now changes the window size on every click. Many clicks used to be ignored on Windows 10 and 11.

## v4.2-tjlazer.1
**First release** of 4.2 built from source, on Jaskier's unreleased 4.2 branch.
