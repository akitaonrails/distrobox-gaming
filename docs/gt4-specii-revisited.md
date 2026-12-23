# Gran Turismo 4 · Spec II Revisited (`sxdot/GT4-SpecII-Revisited`)

Native Linux `x86_64` SDL3 + Vulkan (`SDL_GPU`) clean-room engine for **Gran
Turismo 4 Spec II** (`SCUS-97436`), built on Matthew Pulsipher's *GT4 Revisited*
(`GT3R` engine `0.9.7`) and adapted for TheAdmiester's Spec II overhaul.
Installed by `ansible-playbook install-gt4-specii.yml` (or `--tags gt4_specii`
/ `gt4_recomp` on `site.yml`).

This role cleanly replaces the retired Wine-based `moesuito/gt4-staticrecomp`
(`install_gt4_recomp`) setup: no Wine prefix, no external PCSX2 `gt4-gs.exe`
bridge, and no manual ELF reconstruction step. Before removing any legacy
`Games/gt4recomp` tree, the role archives any `.ps2` memory cards it finds there
into `{{ dg_backup_root }}/gt4-recomp-retired/`.

## Install & Paths

- **Upstream release:** [`sxdot/GT4-SpecII-Revisited` `v1.1.0`](https://github.com/sxdot/GT4-SpecII-Revisited/releases/tag/v1.1.0)
  (`gt4r-specii-linux-x86_64.tar.gz`, SHA256-pinned in
  `ansible/group_vars/all/gt4_specii.yml` and staged as
  `{{ dg_roms_final_root }}/PC/releases/gt4r-specii-v1.1.0-linux-x86_64.tar.gz`).
- **Disc image (`dg_gt4_specii_iso`):**
  `{{ dg_rom_heavy_root }}/ps2/Gran Turismo 4/Gran Turismo 4 (USA).iso`
  (`.iso` or `.chd`, verified for `SCUS_974.36` in `SYSTEM.CNF`). Passed directly
  on the command line so `gt4r` skips the first-run disc-picker dialog.
- **Runtime tree (`dg_gt4_specii_root`):**
  `{{ dg_box_home }}/tools/gt4-specii-revisited/` (`releases/<ver>/`, `current`
  symlink, and portable `data/` via `GT4R_DATA_DIR`).
- **Host launcher:** `{{ dg_box_home }}/bin/gt4-specii` (desktop entry
  `gaming-gt4-specii.desktop`, **Gran Turismo 4 · Spec II Revisited**; exports
  `RECOMPLAUNCHER=1` so background update checks never pop self-updater prompts).

### Spec II disc revision notes (`v1.04` vs `v1.10`)

`gt4r` boots any valid Spec II (`SCUS_974.36`) disc image offline, including our
existing Spec II `v1.04` Full image (`files 0a65dabad6cfba2a`, shared with
PCSX2's `4CE521F2` pnach setup in [gt4-spec-ii.md](gt4-spec-ii.md)). Upstream's
online lobbies verify the newer Spec II **v1.10** digest (`20cef37740c50897`, or
`e50371cad6aaaf4e` with the PSP Car Pack add-on). If you want public online
lobbies later without disturbing PCSX2's `v1.04` CRC, patch a separate `v1.10`
ISO from the USA Online Public Beta base disc
(`{{ dg_pcsx2_ps2_root }}/Gran Turismo 4 (USA) (Beta)/Gran Turismo 4 (USA) (Beta).iso`)
with TheAdmiester's `v1.10` `.xdelta` and point `dg_gt4_specii_iso` at it in
`ansible/host_vars/localhost.yml`.

## Graphics Baseline (4K + Hardware Ray Tracing + High Refresh Rate)

Seeded once into `{{ dg_gt4_specii_data_dir }}/config.ini` (`force: false`, so
any later tweaks made in `gt4r`'s built-in **Settings** screen persist across
playbook reruns):

| Key (`[video]` / `[audio]`) | Configured value | Effect |
|---|---|---|
| `fullscreen` / `aspect` | `on` / `fill` | Fullscreen 3840×2160 on `DP-1` (`dg_gt4_specii_main_output`), true 16:9 widescreen (`stretch_images_to_16_9 = auto`) |
| `vsync` / `limit_60fps` | `on` / `off` | Unlocks rendering up to the display's 240 Hz VSync ceiling while keeping GT4's simulation and menu timing at 60 Hz |
| `render_scale` / `dynamic_resolution` | `1.00` / `off` | Native 100% 4K internal render resolution with dynamic downscaling disabled |
| `msaa` / `anisotropy` | `8` / `16` | 8× MSAA + 16× anisotropic texture filtering |
| `lighting_shading` / `ray_tracing` | `full` / `full` | Full modern HDR lighting/bloom + full hardware Vulkan ray tracing on the RTX 5090 |
| `car_detail` / `draw_distance` / `showroom_wheels` | `full` / `unlimited` / `on` | Highest car LOD at all distances, unlimited course draw distance (distant proxies filtered), and 3D showroom rims in races |
| `car_reflection_method` / `menu_models` / `menu_car_stage` | `pixel` / `screen` / `full` | Per-pixel car reflections, native-4K 3D menu cars/trophies, and full-res anti-aliased showroom floor reflections |
| `tire_spray` / `smoke_picture` / `weather_effects` / `heat_haze` | `volumetric` / `full` / `full` / `on` | Volumetric tire spray, full-res smoke, full weather effects, and replay heat haze |
| `replay_vignette` / `replay_trail` / `depth_of_field` | `on` / `on` / `high` | Replay vignette, shutter motion blur, and high-quality optical bokeh under Full lighting |
| `texture_packs` / `texture_compression` | `on` / `off` | Loads PCSX2 HD texture packs uncompressed in VRAM for zero BC7 recompression loss |
| `[audio] interpolation` / `voices` / `rear_cue` | `sinc` / `256` / `on` | Sinc sample interpolation, 256 hardware voices, and rear positional audio cue |

### PCSX2 HD HUD & UI Texture Packs

When present under `{{ dg_pcsx2_ps2_root }}/Gran Turismo 4 Remaster/`, the role
automatically symlinks all three Spec II-compatible PCSX2 texture replacement
layers (`7,141` textures total) into `{{ dg_gt4_specii_data_dir }}/mods/` with
deterministic `mod.ini` priority ordering:

1. `01-gt4-hd-hud-ui` (`priority = 10`) — Silentwarior112's base HD HUD & UI pack
2. `02-gt4-hd-hud-ui-update-2.1` (`priority = 20`) — incremental v2.1 update
3. `03-gt4-blocky-haze-fix` (`priority = 30`) — blocky haze text/UI fix v2

`gt4r` automatically detects that the HUD replacements were authored for 16:9
(`Stretch images to 16:9, automatic: on`).

## Gamepad Baseline (8BitDo Ultimate 2)

`gt4r` uses native **SDL3 Gamepad** input on the host (including rumble and
background-focus events via `SDL_JOYSTICK_ALLOW_BACKGROUND_EVENTS=1`), with
`[controls] button_icons = xbox`, `[player1] race = modern`, and
`[player1] rumble = modern` preseeded in `config.ini`:

- **RT / LT:** analog throttle / analog brake
- **Left stick / D-pad:** steering & menu navigation
- **A / X:** shift up / shift down (menu confirm / options)
- **B:** handbrake (menu back)
- **LB / RB:** reverse / nitrous (or menu shoulder tabs)
- **Y / View (Select):** change camera / rear view
- **Menu (Start):** pause / home overlay

Bindings, wheel FFB, deadzones, and button prompts can also be customized live
in **Settings → Controls** (persisted in `config.ini`).

## Money Cheat (`99,999,999 Cr` Locked by Default)

Enabled by default (`dg_gt4_specii_money_cheat: true`,
`dg_gt4_specii_target_credits: 99999999` in
`ansible/group_vars/all/gt4_specii.yml`):

- Reversibly patches the 5 `GameNatives::make_game()` credit handlers in
  `bin/gt4r` (`money` getter, `money` setter, `incMoney`, `setMoneyZero`, and
  `isEnoughMoney`), keeping `bin/gt4r.orig.bak` beside the binary.
- Displayed credits immediately read **`99,999,999`** on every screen, every
  affordability check succeeds, and any purchase or race prize locks
  `GameState::money` at `99,999,999 Cr`.
- Set `dg_gt4_specii_money_cheat: false` and re-run
  `ansible-playbook install-gt4-specii.yml` to restore the unpatched binary.

## Save Data & PCSX2 Migration

- On first install, if `{{ dg_gt4_specii_data_dir }}/memorycard/BASCUS-97436GAMEDATA`
  does not exist yet and `{{ dg_gt4_specii_pcsx2_memcard_seed }}` (`Mcd001.ps2`)
  contains a Spec II save, the role imports it automatically via
  `gt4tool save <iso> import` (leaving the PCSX2 memory card untouched).
- Registered under `dg_save_sets` (`gt4-specii-revisited` in
  `ansible/group_vars/all/backups.yml`):
  - `tools/gt4-specii-revisited/data/memorycard` (active PS2 memory card folder + timestamped `backups/`)
  - `tools/gt4-specii-revisited/data/games` (multi-career save library slots)
  - `tools/gt4-specii-revisited/data/replays`
  - `tools/gt4-specii-revisited/data/photos`
  - `tools/gt4-specii-revisited/data/suspended` (in-race suspend states)
  - `file:tools/gt4-specii-revisited/data/config.ini`
  (excludes `mods/` NAS symlinks, `gt4r.log`, and debug dumps).
- Inspect status or run `gt4tool` at any time via:
  ```sh
  gt4-specii status
  gt4-specii tool save show "{{ dg_gt4_specii_data_dir }}/memorycard"
  ```
