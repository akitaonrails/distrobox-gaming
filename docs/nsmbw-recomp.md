# New Super Mario Bros. Wii — NSMBWiicompiled

The `install_nsmbw_recomp` role installs [ral1009/NSMBWiicompiled](https://github.com/ral1009/NSMBWiicompiled),
a static PowerPC-to-C++ recompilation of *New Super Mario Bros. Wii* (Aurora /
Vulkan + SDL3). Upstream ships the official Windows x64 AVX2 release
(`NSMBWCompiled-v0.4.0-ca7d037.zip`, **`v0.4.0`**) and recommends running it on
Linux through Proton/Wine with its Vulkan backend.

The release ZIP is SHA-256 pinned in `ansible/group_vars/all/nsmbw_recomp.yml`
and staged in `ROMS_FINAL/PC/releases/`. Update `dg_nsmbw_version`,
`dg_nsmbw_build_hash`, and `dg_nsmbw_asset_sha256` together when upgrading;
superseded `releases/<tag>` directories and old staged archives are pruned
automatically.

## Requirements

- `dg_nsmbw_disc` — owned **USA (`SMNE01`) or PAL (`SMNP01`), revision 1** disc
  image (`.rvz`, `.iso`, or `.wbfs`). Defaults to
  `{{ dg_rom_heavy_root }}/wii/New Super Mario Bros Wii [SMNE01]/New Super Mario Bros Wii [SMNE01].wbfs`.
- `dg_nsmbw_proton` — host GE-Proton (`GE-Proton11-1` by default).

## Install

From `ansible/`:

```sh
ansible-playbook install-nsmbw-recomp.yml             # install / update
ansible-playbook site.yml --tags nsmbw_recomp         # same via site.yml
ansible-playbook install-nsmbw-recomp.yml -e dg_nsmbw_revert=true   # retire (keeps saves)
```

Because the upstream ZIP stores Windows backslash paths, the role extracts it
via `scripts/zip-extract-posix.py`, symlinks persistent `disc/` and `nsmbw_data/`
folders into the versioned release directory, runs
`NSMBWCompiled.exe --prepare --game=Z:\...` headlessly once via GE-Proton to
extract the disc into `tools/nsmbw-recomp/disc/`, imports any existing Dolphin
`SMNE01` save (`wiimj2d.sav`) once, and isolates all player settings and saves
under `tools/nsmbw-recomp/user/` via `RECOMPLAUNCHER_DATA`.

## Launcher & Hotkeys

- Host desktop entry: `gaming-nsmbw-recomp.desktop` (`New Super Mario Bros. Wii · Recompiled`)
- Host wrapper: `{{ dg_box_home }}/bin/nsmbw-recomp` (runs on the **host**
  through GE-Proton — never boxed inside `gaming`)
  - Default (`nsmbw-recomp`): focuses `dg_nsmbw_main_output` (`DP-1`), sets
    `RECOMPLAUNCHER_DATA`, `NSMBW_NO_UPDATE_CHECK=1`, `WINEDLLOVERRIDES=windows.gaming.input=d`,
    unsets `SDL_JOYSTICK_ALLOW_BACKGROUND_EVENTS` (required by Aurora), and
    launches `NSMBWCompiled.exe`.
  - Setup window (`nsmbw-recomp --setup`): reopens the setup GUI to switch disc,
    install Dolphin HD texture packs (`SMN`), or add Riivolution mods.
  - Health probe (`nsmbw-recomp status`): verifies binary, `disc/sys/boot.bin`,
    and `user/Config.toml`.
- In-game hotkeys:
  - **`Back + Start`** (or **`F10`**): Native in-game Options menu (Graphics,
    Audio, Gameplay assists, Input, System); **`LB` / `RB`** switch tabs
  - **`F9`**: Riivolution mod manager
  - **`Back (-)`** twice: Skip opening cutscene / hint movie
  - **`Start (+)`** twice on title screen (or **Options → System → Quit game**):
    Quit cleanly

## Graphics Ceiling (RTX 5090 / 4K 240 Hz `DP-1`)

A maxed baseline is seeded **once** into `tools/nsmbw-recomp/user/Config.toml`
(guarded by `tools/nsmbw-recomp/.dg-nsmbw-settings-v1`, while `[paths] dvd_root`
stays synced across upgrades) so later tweaks in **`F10` / `Back + Start` →
Options** survive playbook reruns (`changed=0`):

- **Display & Aspect**: `display_mode = "borderless"`, `aspect_ratio = "16:9"`
  (experimental `21:9` also selectable in Options).
- **Internal Render Resolution**: `resolution_multiplier = 4.09091` (`528 × 4.09091 = 2160p`
  native 4K; `5K` and `6K` presets are also selectable in **Options → Graphics**).
- **Frame Rate Cap & Pacing**: `frame_interpolation_fps = 1` (**Match display**:
  240 FPS interpolated on 240 Hz `DP-1` while game logic stays at the Wii's
  60 FPS; fixed 60/120/180/240 are also selectable in Options).
- **Filters & Backend**: `disable_copy_filter = true` (removes Wii CRT flicker
  blur), `graphics_api = "vulkan"` (upstream-recommended backend under Proton).
- **HD Texture Packs**: Dolphin `SMN` texture packs (such as *NSMBW HD v2.81*
  or *HD HUD Tweaks*) can be dropped into
  `tools/nsmbw-recomp/nsmbw_data/texture_replacements/SMN/` and toggled live in
  **Options → Graphics → HD Textures**.
- **Verification note**: headless `xvfb-run` testing confirmed `NSMBWCompiled-E1.dll`
  (USA rev 1 AVX2), all 1,189 disc files + 10 title biomes + 1,298 FST entries,
  imported save backup (`SaveBackups/wiimj2d_*.sav`), Vulkan backend selection,
  and `NVIDIA GeForce RTX 5090` detection; Xvfb does not expose RandR displays
  to Proton's SDL3 Win32 enumerator, so live 4K swapchain creation was not
  exercised in the headless check.

## Controller Policy

Native **SDL3** gamepad support up to 4 players with automatic button prompt
icons (`button_icons = "auto"`), per-context bindings (courses, world map,
menus), and right-stick platform tilting (`A` jump/confirm, `X`/`B` run &
fireball/back, shoulders spin jump, right stick left/right tilt platforms,
`Back + Start` Options menu).

- **8BitDo Ultimate 2 (`2dc8:310b`)**: launcher sets `SDL_JOYSTICK_WGI=0` and
  `WINEDLLOVERRIDES="windows.gaming.input=d"` so Wine's broken
  `Windows.Gaming.Input` never hides the pad from SDL3 under GE-Proton.
- Note: no physical controller was awake during headless verification, so live
  button traversal was not exercised.

## Saves & Backups

On first install, if an existing Dolphin *New Super Mario Bros. Wii* save is
present at `.local/share/dolphin-emu/Wii/title/00010000/534d4e45/data/wiimj2d.sav`,
the role copies it once to `tools/nsmbw-recomp/user/NAND/title/00010004/534d4e45/wiimj2d.sav`.
NSMBWiicompiled also rotates automatic backups into `user/SaveBackups/` on every
launch (keeping the last 10).

Registered in `ansible/group_vars/all/backups.yml` under `dg_save_sets` as
`nsmbw-recomp`:

- `tools/nsmbw-recomp/user/NAND/title/00010004` — Wii NAND saves (`wiimj2d.sav`)
- `tools/nsmbw-recomp/user/SaveBackups` — automatic rolling save backups
- `file:tools/nsmbw-recomp/user/Config.toml` — video/audio/gameplay settings
- `file:tools/nsmbw-recomp/user/nsmbw_controls.ini` — custom controller bindings
