# Kid Icarus: Uprising Recompiled

[Angle-Brackets/UprisingRecompiled](https://github.com/Angle-Brackets/UprisingRecompiled)
(`v0.4.2`) is a native `x86_64` static/AOT recompilation and Vulkan 1.3 port of
the Nintendo 3DS game *Kid Icarus: Uprising* (USA 1.0, Title ID
`0004000000030100`). It runs natively on the host with `--data` pointed at
`tools/uprising-recomp/data` so saves, settings, mods, and caches stay inside
`dg_box_home` across upgrades. Launch from the menu's **Kid Icarus: Uprising
Recompiled** entry or run `uprising-recomp` from the host.

## Required 3DS dump

The port requires a legally dumped, **decrypted USA 1.0** copy of *Kid Icarus:
Uprising* (`.cci`, `.3ds`, or `.cia`, Title ID `0004000000030100`, product code
`CTR-P-AKDE`). Encrypted dumps and EUR/JPN releases are rejected.

- Default variable (`dg_uprising_rom`):
  `{{ dg_rom_heavy_root }}/n3ds/Kid Icarus - Uprising (USA) (EnFrEs)/Kid Icarus - Uprising (USA) (En,Fr,Es).cci`
- The role verifies the NCSD/NCCH Title ID and `NoCrypto` flag (`0x04`), links
  the `.cci` into `data/game/kid_icarus_uprising.cci` (no 2 GiB copy onto the
  SSD), and runs a one-frame `--headless 1` pass during installation so the
  Cranelift `x86_64` AOT image (`data/cache/aot_*.aot`) is pre-built before
  first launch.

## Rebuild / Revert

```sh
cd ansible
ansible-playbook install-uprising-recomp.yml
# Revert (preserves registered saves via revert_guard):
ansible-playbook install-uprising-recomp.yml -e dg_uprising_revert=true
```

## Graphics & Frame-Rate Baseline (RTX 5090 + 4K 240 Hz)

The first install seeds `data/settings.toml` (`force: false` so in-game changes
survive reruns) with `kiu_defaults_applied = true` so the port's first-run
auto-tier probe does not overwrite our preset:

- **Backend & Resolution:** `renderer = "vulkan"`, `hardware_rasterizer = true`,
  `resolution = 16` (**16× = 6400×3840** supersampled down to 3840×2160),
  `anisotropy = 16` (16× AF), `filter = "smooth"`, `texture_packs = true`.
- **Aspect & Presentation:** `layout = "auto"` (unified 16:9 single-screen in
  gameplay, automatic menu overlay), `top_shape = "wide16x9"` (native 16:9 3D
  projection with unstretched HUD and 4× vector HD fonts),
  `window_mode = "borderless"`, `fullscreen = true`, `pause_unfocused = false`
  (avoids accidental pause on dual-monitor Hyprland).
- **Frame Rate & Interpolation:** `fps_limit = "fps240"`,
  `native_60fps = true`, `frame_interpolation = true`, `vsync = true`. `v0.4.2`
  adds native 60 FPS simulation support while keeping authentic 1× console speed
  and audio, with `TwinTape` interpolating 3D motion up to the 240 Hz display cap
  (`fps240` is the configured cap; actual sustained gameplay FPS has not yet
  been measured in live combat).
- **In-game settings / Mods:** Press `Esc` (or `Select`/`Back`/`Minus` on pad)
  to open the overlay menu (`Settings → Mods` imports Citra/Azahar HD texture
  packs or GameBanana mods with live Vulkan hot-reload). Built-in startup update
  checks are disabled (`check_updates_on_startup = false`) so versions stay
  Ansible-pinned.

## Gamepad & Aiming Policy

The port uses native Linux `gilrs` (`evdev`) + `hidapi` (`libudev`) with full
overlay menu navigation:

- **Controller:** Twin-stick + Z-targeting out of the box (Left Stick move/flick
  dash, Right Stick aim, `LB`/`LT`/`RT` fire/melee, `RB` Z-target lock-on, `Y`
  center reticle, `L3` level camera behind Pit, `R3` toggle bottom screen,
  D-Pad Left/Right cycle powers, D-Pad Down activate power, D-Pad Up camera
  view, `Start` skip/3DS Start, `Back`/`Select` app settings overlay).
- **Glyphs & Gyro:** `pad_labels = "xbox"` is preselected so the ZSA Moonlander
  keyboard's auxiliary joystick interface cannot flip prompts to generic names
  ahead of the **8BitDo Ultimate 2** (`2dc8:310b`). `pad_gyro = true` enables
  hardware HID gyro when a supported Switch/DualSense/Wiimote IMU is active.
  Live in-chapter twin-stick aiming and Z-targeting still need a hands-on check.

## Save Data

Registered in `dg_save_sets` (`backups.yml`) under `uprising-recomp`:

- `tools/uprising-recomp/data/user` — 3DS `savedata/0004000000030100/` (`00.SAV`
  et al., Checkpoint/Citra/Azahar compatible) and automatic import backups
- `tools/uprising-recomp/data/states` — save states
- `file:tools/uprising-recomp/data/settings.toml` — player settings & bindings

Excluded from backups: `data/cache/` (re-derived `aot_*.aot` + Vulkan pipelines),
`data/game/` (ROM symlink), `data/mods/`, and `zakuro.log`. To import an
existing Azahar/Citra/3DS save, open `Settings → System → Save Data`.
