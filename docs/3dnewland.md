# Super Mario 3D Land — 3DNewLand Static Recompilation

[gminustwo/3DNewLand](https://github.com/gminustwo/3DNewLand) (`v0.2.1`) is a
native Linux `x86_64` static recompilation of **Super Mario 3D Land** (Nintendo
3DS). It translates the game's ARM11 `code.bin` ahead of time into C++
(`user/nl/recomp/libnl_aot.so`) and runs it on a native Vulkan 1.3 PICA200
renderer and 3DS OS/DSP runtime with single-screen 16:9/ultrawide presentation,
frame interpolation up to 144 FPS, Azahar-format 4K texture packs, controller
rumble, and 2-player local/online Mario & Luigi co-op.

## Install, Run, and Revert

```sh
cd ansible
ansible-playbook install-3dnewland.yml
# Revert (preserves saves, save states & settings via revert_guard):
ansible-playbook install-3dnewland.yml -e dg_3dnewland_revert=true
```

| Item | Path / Value |
|---|---|
| Release | `v0.2.1` (`3dnewland-0.2.1-x86_64.AppImage`, SHA256-pinned in `ansible/group_vars/all/3dnewland.yml`, staged in `ROMS_FINAL/PC/releases/`) |
| Owned 3DS dump | `EmuDeck/roms_heavy/n3ds/Super Mario 3D Land (Japan) (Rev 2)/Super Mario 3D Land (Japan) (Rev 2).cci` (`0004000000054100`, `CTR-P-AREJ` Rev 2, decrypted; USA Rev 1 `0004000000054000`, Europe Rev 2 `0004000000053F00`, Korea `0004000000089D00`, and Taiwan `0004000000089E00` are also accepted via `dg_3dnewland_rom`, and saves are cross-region compatible) |
| Install layout | `{{ dg_box_home }}/tools/3dnewland/` — `3dnewland.AppImage`, `user/nl/recomp/libnl_aot.so` (built headlessly at install time via `--prepare`), `user/nl/settings.ini`, `user/mods/textures/SM3DL-4K-1.2.0b/` |
| 4K Texture Pack | Henriko Magnifico `SM3DL 4K 1.2.0b (4K).zip` (`"use_new_hash": true`, extracted automatically from `ROMS_FINAL/PC/mods/Henrico Magnifico/` when present; toggle live in-game with **L3** or **T**) |
| Launcher & menu | `{{ dg_box_home }}/bin/3dnewland` → **Super Mario 3D Land · 3DNewLand** (`gaming-3dnewland.desktop`) |

### Launcher Subcommands

- `3dnewland` *(default / desktop entry)*: Focuses `DP-1`, pins the NVIDIA
  Vulkan ICD, and boots directly into *Super Mario 3D Land* (`--direct --game=...`).
- `3dnewland launcher`: Opens the graphical 3DNewLand launcher (`--launcher`)
  for language selection, Citra/Azahar/Checkpoint save import, or manual AOT
  rebuilds.

## Graphics & Frame-Rate Baseline (RTX 5090 / 4K 240 Hz `DP-1`)

`user/nl/settings.ini` is seeded once (`force: false`, so in-game **F1** /
**Back + Start** edits survive reruns):

- **Display & Aspect**: `[native] fullscreen=true` (borderless fullscreen),
  `renderer=vulkan`, `[General] widescreen=true`, `ultrawide=true`,
  `fill_16_10=true`, `wide_culling=true` (widens the 3D camera frustum so
  objects outside the original 3DS 5:3 view do not pop in), single-screen layout
  with touch-screen overlays drawn only when active.
- **Resolution, AA, Upscaling & 4K Textures**: `[native] resolution=9`
  (**9× = 2160p native 4K** internal render), `aniso=16` (**16× AF**),
  `filter=fsr` (AMD FidelityFX FSR 1 EASU + RCAS), `texture_detail=1`
  (full-resolution custom textures), `[General] fxaa=true`, `smooth_packs=true`,
  plus Henriko Magnifico's **SM3DL 4K `1.2.0b`** pack pre-installed in
  `user/mods/textures/SM3DL-4K-1.2.0b/`. HDR (`hdr=true`) can be toggled in
  **F1 → DISPLAY** when the monitor is in HDR mode.
- **Frame Rate & Pacing**: `[General] frame_rate=144` (the engine's highest
  frame-interpolated cap; game logic ticks at authentic 30 Hz with `v0.2.1`'s
  shadow, water-beam, ring-glow, and HUD interpolation fixes), `[native]
  vsync=true`, `power_saving=false`. *(Note: AlonBorodAHub's optional 60 FPS
  code mod in the MODS tab targets the USA release only and has map-selection
  caveats documented upstream, so interpolation at 144 FPS is used here.)*

## Gamepad Policy (8BitDo Ultimate 2)

Native SDL2 controller support (`rumble=true`, `rumble_strength=1` — adds camera
shake & hit vibration that the 3DS hardware lacked):

- **Left Stick / D-Pad**: Move Mario
- **A or B**: Jump *(menus use bottom button **A** to confirm, **B** to back out)*
- **X or Y (hold)**: Run / Throw fireball or boomerang
- **LB / RB / LT / RT**: Crouch / Ground Pound in mid-air
- **Right Stick Left / Right**: Turn camera · **Right Stick Up / Down**: 3DS camera presets
- **Select (`Back`)**: Use stocked item in courses; toggle World Map course-select overlay on world maps (**LB / RB** switches worlds)
- **Start**: Pause *(note: on the title screen, "Press A to Start!" was on the 3DS lower screen and is hidden in single-screen mode — press **A** or **Start**)*
- **Select + Start** *(or **F1**)*: Open/close the in-game 3DNewLand Settings & Co-op menu (fully controller-navigable)
- **Select + RB / Select + LB** *(or **F5 / F8**)*: Save state / Load state
- **R3 (held)** *(or **G**)*: Fast-forward (up to 3×) · **L3** *(or **T**)*: Toggle 4K texture pack on/off live

## Save Data (`dg_save_sets`)

Registered in `ansible/group_vars/all/backups.yml` under `3dnewland`:

- `tools/3dnewland/user/native-save` — `savedata/GameData.bin` (cross-region compatible across USA/EUR/JPN/KOR/TWN)
- `tools/3dnewland/user/nl/save-backups` — automatic pre-import save backups
- `tools/3dnewland/user/states` — quick-save states
- `file:tools/3dnewland/user/nl/settings.ini` — display, graphics, HUD, and controller bindings

Excluded from backups: `user/nl/recomp` (rebuilt AOT library), `user/nl/kit`
(Zig + capstone build tools), `user/mods/textures` (176 MB Henriko 4K textures),
and `user/logs`.
