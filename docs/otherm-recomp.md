# Metroid: Other M — Other M Recompiled

The `install_otherm_recomp` role installs [gminustwo/otherm-recomp](https://github.com/gminustwo/otherm-recomp),
a native Linux x86_64 static PowerPC-to-C++ recompilation of *Metroid: Other M*
(Wii, 2010) built on Aurora/Vulkan and SDL3.

The Linux x86_64 AppImage (`OtherMRecompiled-v1.0.7-x86_64.AppImage`, release
**`v1.0.7`**) is SHA-256 pinned in `ansible/group_vars/all/otherm_recomp.yml`
and staged in `ROMS_FINAL/PC/releases/`. Update `dg_otherm_version` and
`dg_otherm_asset_sha256` together when upgrading; superseded `releases/<tag>`
folders and old staged AppImages are pruned automatically.

## Requirements

- `dg_otherm_disc` — owned USA release disc image (`R3OE01`, revision 0 or 1).
  Defaults to `{{ dg_rom_heavy_root }}/wii/Metroid - Other M (USA) (EnFrEs) (Rev 1)/Metroid - Other M (USA) (En,Fr,Es) (Rev 1).rvz`.
  An `.rvz` dump is extracted directly by `AppRun --prepare` without needing
  DolphinTool; `.iso`/`.wbfs`/`.wia`/`.gcz`/`.ciso` require `DolphinTool`.

## Install

From `ansible/`:

```sh
ansible-playbook install-otherm-recomp.yml             # install / update
ansible-playbook site.yml --tags otherm_recomp         # same via site.yml
ansible-playbook install-otherm-recomp.yml -e dg_otherm_revert=true   # retire (keeps saves)
```

Because the hardened `gaming` container omits `CAP_SYS_ADMIN` (no FUSE mount),
the role extracts the AppImage once via `--appimage-extract` into
`tools/otherm-recomp/releases/<version>/appdir/`, runs
`RECOMPLAUNCHER_DATA=<data_dir> appdir/AppRun --prepare --game=<disc>` once to
unpack `Disc/DATA` (~7.5 GB) headlessly, and keeps all player state (`Disc/DATA`,
`UserData/`, `Metroid.ini`) under persistent `tools/otherm-recomp/data/` across
version upgrades.

## Launcher & Hotkeys

- Host desktop entry: `gaming-otherm-recomp.desktop` (`Metroid: Other M · Recompiled`)
- Box wrapper: `{{ dg_box_home }}/bin/otherm-recomp`
  - Default (`otherm-recomp`): focuses `dg_otherm_main_output` (`DP-1`),
    re-enters `gaming`, pins NVIDIA Vulkan + X11, unsets
    `SDL_JOYSTICK_ALLOW_BACKGROUND_EVENTS` (required by Aurora), exports
    `RECOMPLAUNCHER_DATA`, and runs `AppRun --play` straight into the game.
  - Pre-game screen (`otherm-recomp launcher`): opens the start screen instead
    of jumping straight to the title.
  - Health probe (`otherm-recomp status`): verifies `AppRun`, `game-files-ready.txt`,
    `Disc/DATA`, and `UserData/Config.toml`.
- In-game hotkeys:
  - **`Back + Start`** (or **`F1`**, Guide button, or DualSense touchpad):
    Options overlay (Game, Display, Sound, Controls, Textures, Saves, Cheats,
    Mods, Achievements)
  - **`F5` / `F9`**: Save state / load state
  - **`F11`**: Toggle fullscreen
  - **`R3`** (or hold **`F`**): Fast-forward
  - **`Start` / `A` / `LB`** (or **`Backspace`**): Skip cutscenes

## Graphics Ceiling (RTX 5090 / 4K 240 Hz `DP-1`)

A maxed baseline is seeded **once** into
`tools/otherm-recomp/data/UserData/Config.toml` (guarded by
`tools/otherm-recomp/.dg-otherm-settings-v1`) so later tweaks in the in-game
**Options → Display** menu survive playbook reruns (`changed=0`):

- **Output & Aspect**: `display_mode = "borderless"`, `aspect_mode = 2` (Fill
  screen — Hor+ 16:9 on 3840×2160). Verified in `console.log` as
  `Render target 3840x2160 for a 3840x2160 surface`.
- **Internal Render Resolution**: `resolution_multiplier = 4.5` (`480 × 4.5 = 2160p`
  native 4K), `dynamic_resolution = false`, `upscaler = "off"`.
- **Anti-Aliasing & Filters**: `anti_aliasing = "smaa"`, `disable_copy_filter = true`.
- **Frame Rate Cap & Pacing**: `frame_interpolation_fps = 120` (configured cap;
  60 FPS Wii logic interpolated to 120 FPS phase-locked to 240 Hz; 144 / 180 /
  240 FPS are also selectable live in **Options → Display**), `vsync = true`.
- **Shader Cache & Memory**: `shader_memory = "all"` (full pipeline residency in
  92 GB RAM / 32 GB VRAM) with Dawn SQLite cache at `UserData/Cache/dawn_cache.db`
  and hybrid ubershaders (verified: 712 guest frames presented cleanly with
  `VI black=0` and pipeline cache saved after 15.1 s).
- **Quality of Life**: `skip_startup_screens = true`, `skip_cutscenes = "any"`,
  `show_launcher = false`, `check_updates = false`.

## Controller Policy

Native **SDL3** gamepad input with automatic controller prompt detection
(Xbox / PlayStation / Nintendo / keyboard), rumble (`rumble_enabled = true`),
optional first-person gyro aiming (**Options → Controls**, off by default),
optional third-person Missile hotkey (**Options → Controls → Missile**), and
Bluetooth Wii Remote support.

- **8BitDo Ultimate 2 (`2dc8:310b`)**: detected automatically via SDL3 udev
  HIDAPI (`player 1: keyboard and every connected gamepad as a sideways Wii
  Remote` verified in `console.log`). Custom bindings save to
  `tools/otherm-recomp/data/Metroid.ini`.
- Note: no physical controller was awake during the headless verification boot,
  so live button traversal was not exercised.

## Optional Mods & HD Cutscenes

- Drop Riivolution mods or *Other M Redux* (`Other.M.Redux.zip`) into
  `tools/otherm-recomp/data/UserData/mods/` and toggle them in **Options → Mods**.
- Drop Dolphin texture packs into `UserData/texture_replacements/` and upscaled
  AV1 `.ivf` cutscenes into `UserData/movies/`.

## Saves & Backups

Registered in `ansible/group_vars/all/backups.yml` under `dg_save_sets` as
`otherm-recomp`:

- `tools/otherm-recomp/data/UserData/NAND` — Wii NAND saves
- `tools/otherm-recomp/data/UserData/Saves` — save states
- `file:tools/otherm-recomp/data/UserData/Config.toml` — display & gameplay settings
- `file:tools/otherm-recomp/data/Metroid.ini` — custom controller profile
- `file:tools/otherm-recomp/data/UserData/RetroAchievements.ini` — optional login token
