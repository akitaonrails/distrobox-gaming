# xbased — Original Xbox Emulator

`xbased` ([crazyriddler/xbased](https://github.com/crazyriddler/xbased)) is our
standalone original Xbox emulator, replacing `xemu` across both the desktop
application menu / `omarchy-games-menu` (`gaming-xbased.desktop`) and **ES-DE**
(`xbox` system).

Unlike `xemu`, `xbased` uses high-level kernel emulation (HLE), a native Vulkan
NV2A renderer with hybrid shader compilation, retail-measured MCPX DSP audio,
and a plain directory hard disk (`~/.local/share/xbased/hdd/Partition1`) — **no
Xbox BIOS (`Complex_4627.bin`), MCPX boot ROM (`mcpx_1.0.bin`), or 8 GB
`xbox_hdd.qcow2` image is required**.

## Installation & Updates

`xbased` runs on the default `site.yml` path (`--tags xbased`) and has a
focused playbook:

```sh
cd ansible
ansible-playbook install-xbased.yml
```

Version, URL, SHA-256, and defaults live in
`ansible/group_vars/all/xbased.yml` (`dg_xbased_*`). Routine update sweeps check
for newer upstream AppImages via:

```sh
./scripts/check-emulator-updates.sh
```

Because the restricted `gaming` container omits `CAP_SYS_ADMIN` / FUSE and
`xbased` respawns its own executable on every dashboard-to-game transition,
savestate load, and `XLaunchNewImage` title reboot, `install_xbased` unpacks the
verified AppImage once (`--appimage-extract`) into
`{{ dg_box_home }}/tools/xbased/releases/<version>/appdir` (`current` symlink)
and `{{ dg_box_home }}/bin/xbased` execs the unpacked binary directly with
`APPIMAGE`/`APPDIR` unset and the discrete NVIDIA Vulkan ICD pinned.

## Graphics & Audio Baseline (RTX 5090 / 4K 240 Hz `DP-1`)

`seed_configs` (`ansible/roles/seed_configs/tasks/xbased.yml`) seeds
`~/.local/share/xbased/xbased.ini` once on first install (`force: false`, so any
later global or per-game tweaks inside `xbased` survive playbook reruns; only
`update.check=0` is re-asserted so Ansible owns upgrades):

| Setting | Key | Value | Why |
|---|---|---|---|
| Fullscreen | `fullscreen` | `1` | Starts fullscreen; Hyprland routes `xbased` to `DP-1` (`3840×2160@240`). Both SDL3 dashboard and Vulkan windows set `SDL_WINDOW_HIGH_PIXEL_DENSITY` for 1:1 physical 4K pixels. |
| Internal render scale | `scale` | `6` | `6×` (`3840×2880` from `640×480`), matching 4K panel width without shimmer. Range is `1..8`. |
| Aspect ratio | `aspect` | `auto` | Follows each title's native 16:9 EEPROM mode or built-in widescreen patch while keeping unpatched 4:3 games pillarboxed. |
| Anisotropic filtering | `aniso` | `16` | Maximum `16×` texture filtering. |
| Anti-aliasing | `fxaa` | `1` | Post-process FXAA on top of `6×` supersampling. |
| Presentation upscaler | `upscale` | `fsr` | AMD FidelityFX Super Resolution 1.0 (EASU + RCAS) sharpens presentation downscale/upscale. |
| 2D HUD filtering | `smooth2d` | `1` | Keeps 2D HUD/bitmap layers clean at high internal scale. |
| Frame pacing / VSync | `vsync` | `1` | VSync On (`1`); respects each Xbox game's native 30/60 Hz cadence without speeding up physics. Built-in 60 FPS patches can be toggled per game in the pause overlay. |
| AV cable & EEPROM modes | `avpack` / `video` | `hdtv` / `0xb0000` | Component HDTV pack with **Widescreen (`0x10000`) + 480p (`0x80000`) + 720p (`0x20000`)** enabled in `<hdd>/eeprom.bin`. `1080i` (`0x40000`) is intentionally left off globally so games do not pick interlaced modes that starve 64 MiB texture RAM. |
| Shader compilation | `shaders` / `prebuild` | `hybrid` / `1` | Interpreter draws uncached shaders immediately while the exact Vulkan pipeline compiles in the background, plus startup prebuild from cache. |
| Spatial audio | `hrtf` | `1` | Built-in HRTF binaural processing on MCPX 3D voices. |
| Library folders | `gamedir` | `roms_heavy/xbox` + `ROMS_FINAL/xbox` | Both Xbox ROM folders are pre-registered so `xbased`'s console dashboard lists the full library immediately. |

### Built-in Widescreen, 60 FPS Patches & Trainers

`xbased` bundles **160+ widescreen & 60 FPS patches** and **500+ trainers** with
no external download needed. Press **Guide** (or **Back + Start**) in-game (or
press **X** on a title in the `xbased` dashboard) to open per-game settings,
patches, and cheats; choices save under `~/.local/share/xbased/settings/`.

## ES-DE Integration

`ansible/group_vars/all/esde.yml` wires the `xbox` system directly to
`xbased (Standalone)`:

- **Command**: `{{ dg_box_home }}/bin/xbased %ROM%`
- **Extensions**: `.iso .ISO .xiso .XISO .chd .CHD .cci .CCI` (`xbased` reads
  Redump/XISO `.iso`/`.xiso`, `.chd`, `.cci`, and extracted folders directly — no
  `-dvd_path` flag needed).

## Controller Support (8BitDo Ultimate 2)

`xbased` uses **SDL3 Gamepad** (`SDL_INIT_GAMEPAD`) with background events
enabled and Xbox face-button glyphs (`pad.face=xbox`):

- ** Couch hotkeys (built in)**: **Guide** button — or **Back + Start** held
  together — opens the in-game `xbased` overlay (Resume, Save/Load State across
  10 slots, Per-Game Settings, Patches/Trainers, Quit to Dashboard / Quit).
- Analog sticks, analog triggers, bumpers, face buttons, D-pad, and dual-motor
  rumble map 1:1 to an Xbox Controller S out of the box.

## Importing Existing `xemu` Saves & Save Backups

Retiring `xemu` deliberately preserves `~/.local/share/xemu` (`xemu.toml`,
`eeprom.bin`, and the `xbox_hdd.qcow2` symlink) and `~/.config/xemu`:

1. Open **xbased (on gaming)** from the launcher menu (without a disc argument)
   to enter the `xbased` console dashboard.
2. Open **Memory** and press **Y** (*"Bring in saves from xemu"*).
3. `xbased` automatically locates `~/.local/share/xemu/xemu/xemu.toml`, reads
   `E:\UDATA` and `E:\TDATA` out of `xbox_hdd.qcow2`, and **cryptographically
   re-signs** console-locked saves using your `xemu` `eeprom.bin` HD key into
   `~/.local/share/xbased/hdd/Partition1/`.

### Backed-up Save Paths (`dg_save_sets`)

`ansible/group_vars/all/backups.yml` backs up the `xbased` save set (leaving out
rebuildable `shader_cache/`, downloaded `covers/`, and scratch `Partition3..5`
cache folders):

- `.local/share/xbased/hdd/Partition1` (`E:\UDATA` saves + `E:\TDATA` title updates/DLC)
- `.local/share/xbased/hdd/Partition2` (optional Xbox dashboard `C:` partition, if installed)
- `file:.local/share/xbased/hdd/eeprom.bin` & `file:.local/share/xbased/hdd/eeprom.sync` (console EEPROM & HD signing key)
- `.local/share/xbased/mu` (Memory Unit saves)
- `.local/share/xbased/states` (save states)
- `.local/share/xbased/settings` (per-game overrides, enabled patches/cheats)
- `file:.local/share/xbased/xbased.ini` & `file:.local/share/xbased/playtime.txt`

The legacy `xemu` save set (`.local/share/xemu`) remains registered in
`backups.yml` so historical `xemu` saves stay protected on the NAS as well.
