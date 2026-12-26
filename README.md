# SOS-TOT-Recomp

**English** · [简体中文](README.zh-CN.md)

A Windows and Linux port of *Story of Seasons: Trio of Towns* for Nintendo 3DS, built using static recompilation. The build tools translate the ARM and Thumb code from your cartridge dump into a native game module. Both regions share a C++ runtime for dual-screen rendering, input, audio, and saves.

**Current status** — On Windows x64 with Vulkan, both tested versions played the opening movie through to the title screen and reached difficulty selection. The Chinese-language BB3J build also loaded an existing Citra save in Westown. On WSL2 Debian 13 x86_64, both versions played the full opening movie and reached the title screen using software Vulkan. A full playthrough and reloading a save created by this port after restarting remain unverified.

## Screenshots

| Title screen · USA | Difficulty selection · USA | Westown · BB3J |
| :---: | :---: | :---: |
| [![Game logo above the Tap Here prompt](assets/screenshots/title.png)](assets/screenshots/title.png) | [![Seedling and Veteran mode options](assets/screenshots/difficulty.png)](assets/screenshots/difficulty.png) | [![Westown market and the town map after loading a save](assets/screenshots/westown.png)](assets/screenshots/westown.png) |

## Quick start

Use Windows x64 or Linux x86_64 with a Vulkan-capable graphics driver and your own decrypted base cartridge dump (`.cci` or `.3ds`) without updates. The runtime checks the Title ID and the decompressed program hash. Follow the links below for the tested fingerprints.

| Cartridge | Tested game language | Native module | Save folder ID |
| --- | --- | --- | --- |
| [USA · CTR-P-BB3E](docs/architecture/bb3e.md) | English | `sos_tot_usa.dll` | `000400000019f500` |
| [Japan · CTR-P-BB3J](docs/architecture/bb3j.md) | Simplified Chinese translation | `sos_tot_jpn.dll` | `0004000000185300` |

The original Japanese-language release has not been tested. The installer and in-game settings menu default to English and can switch to Simplified Chinese. Game text comes from your cartridge.

### Linux x86_64

Extract `SOS-TOT-Setup-xxxxx-linux-x86_64.tar.gz` and run `./SOS-TOT-Setup` in a graphical session. Setup uses system Clang, CMake 3.24+ and Ninja to compile your module. The default folders are `~/Games/SOS-TOT-USA` and `~/Games/SOS-TOT-JPN`. Run `./SOS-TOT` from the installed folder.

For a source build, install Python 3.12+, Rust 1.88+, Cargo and the [Linux development packages](docs/build/README.md#linux-x86_64). From the project root, replace the example path with your dump.

~~~sh
python3 scripts/build.py --rom "$HOME/Games/Trio of Towns.3ds"
./build/linux/bin/SOS-TOT
~~~

Linux builds use `build/linux/bin/modules/sos_tot_usa.so` or `sos_tot_jpn.so`. Keep the cartridge in place. With both modules built and both dumps in `rom/`, use `python3 Play.py usa` or `python3 Play.py jpn`.

### Install with Windows Setup

Extract `SOS-TOT-Setup-xxxxx-win64.zip` from a GitHub Release or the [Launcher workflow](.github/workflows/launcher.yml). The five characters identify the source commit. The public ZIP contains only the installer.

Open `SOS-TOT-Setup.exe`, select your dump and an installation folder, then click **Install game**. The first install downloads the compiler and build tools. Setup copies the cartridge and builds only the matching module. It requires no separate Python or Rust installation.

The default folders are `%USERPROFILE%\Games\SOS-TOT-USA` and `%USERPROFILE%\Games\SOS-TOT-JPN`. Install each region separately. To update, select the same region and folder. Setup preserves `data/`.

To build the installer from source without a cartridge, run `python scripts/build.py installer` from the project root with Python 3.12 or newer. The result is `build/package/SOS-TOT-Setup.exe`.

### Build and play from source on Windows

Install Python 3.12 or newer. Run these commands in PowerShell from the project root, replacing the example path with your dump. A single cartridge is enough.

~~~powershell
python scripts/build.py --rom "D:/Games/Trio of Towns.3ds"
.\build\bin\SOS-TOT.exe
~~~

The first build downloads dependencies into `build/tools/`. Keep the dump in place. The runtime reads its assets during play. To select another dump explicitly, run `python Play.py --rom "D:/Games/Trio of Towns.3ds"` after building its module.

If you keep both dumps in `rom/`, run `python scripts/build.py` to build both modules. Launch with [Play-usa.cmd](Play-usa.cmd) or [Play-jpn.cmd](Play-jpn.cmd).

### Build a public installer archive

Run `python scripts/build.py release` without a cartridge. The build verifies the installer and writes `build/package/SOS-TOT-Setup-win64.zip`. On Linux, `python3 scripts/build.py release` produces `build/package/SOS-TOT-Setup-linux-x86_64.tar.gz`. The [release guide](docs/build/README.md#github-actions-与-release) explains automatic builds and attaching an installer to an existing release.

### Build a private portable archive

~~~powershell
python scripts/build.py package --rom "D:/Games/Trio of Towns.3ds"
~~~

Extract the entire region-specific ZIP from `build/package/` and run `SOS-TOT.exe`. On Linux, use `python3 scripts/build.py package --region jpn` or replace `jpn` with `usa`. Extract the archive under `build/linux/package/`. **Keep portable archives private.** Each includes your dump and game module. Saves and settings stay on the build machine.

## Default controls

| 3DS control or action | Keyboard / mouse |
| --- | --- |
| D-pad / Circle Pad | Arrow keys / WASD |
| A / B / X / Y | K / J / I / U |
| L / R · ZL / ZR | Q / E · 1 / 3 |
| Start / Select | Enter / Backspace |
| Touch screen | Left-click the bottom screen |
| Toggle fullscreen | F11 |
| In-game settings | Esc |
| Screenshot and diagnostics | F12 |

Click the bottom screen or press K to skip the opening movie. In the Esc menu, use Q / E to switch tabs, the arrow keys to navigate and adjust values, and Enter to confirm. S saves changes, D discards pending changes, and Esc saves and closes the menu.

## Settings and saves

Paths are relative to the executable, in `build/bin/` on Windows or `build/linux/bin/` on Linux for source builds.

- `data/settings.json` stores display and input settings. Internal resolution defaults to 2×. When launching the executable directly, `game.rom` takes priority over the build-time path in `rom.path`.
- `data/state/games/<Title ID>/save/` holds the region's save files. Use the folder ID from the table above. Back up the entire `data/` directory before moving saves.
- `captures/` holds F12 screenshots and diagnostic logs.

## Testing and development

Run `python scripts/build.py verify --region usa` to regenerate the US code and compare it with the existing build. Run `python scripts/check_video.py jpn` for a muted opening movie replay with separate test data under `build/run/video/`. Linux uses `python3` and stores replay output under `build/linux/run/video/`. Both commands look for dumps in `rom/` and accept `usa` or `jpn`.

When a native function is missing, the runtime falls back to the ARM11 interpreter and records the address in `data/arm-misses.tsv`.

Further documentation is in Simplified Chinese.

[Build guide](docs/build/README.md) · [Runtime architecture](docs/architecture/README.md) · [Development](docs/development/README.md) · [Testing](docs/testing/README.md) · [Documentation index](docs/README.md)

## License and credits

This project adapts [KEY-3DS-Recomp](https://github.com/celeron633/KEY-3DS-Recomp), which derives from [Clockwork](https://github.com/watchmakerers/clockwork/tree/118cdcaee63d2f79b1ee36e2908eb8911e776f04). The project code is licensed under [GPL-3.0-only](LICENSE). See the [third-party notices](licenses/third-party.txt) for upstream credits and terms. Game artwork and screenshots belong to their respective rights holders.
