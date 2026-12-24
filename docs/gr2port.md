# Gravity Rush 2 — GR2port

The `install_gr2port` role installs [junminlee2004/GR2port](https://github.com/junminlee2004/GR2port),
a native Linux x86_64 PC port of *Gravity Rush 2* (PS4). On x86_64 it runs the
game's decrypted v1.11 PS4 binary natively alongside a completely rewritten
handwritten Vulkan GLSL renderer, native HLE Photo Mode, trophy system, and a
community online revival server (`45.76.253.42:8443`) for Treasure Hunts, Photo
Ghosts, Challenge Missions, and Dusty Tokens.

The Linux release archive (`GR2port.build.dee3d8ba.Linux.zip`, release **`v1.25`**)
is SHA-256 pinned in `ansible/group_vars/all/gr2port.yml` and staged in
`ROMS_FINAL/PC/releases/`. Update `dg_gr2_version`, `dg_gr2_build_hash`, and
`dg_gr2_asset_sha256` together when upgrading; superseded `releases/<tag>`
folders and old staged `GR2port.build.*.Linux.zip` archives are pruned
automatically.

## Requirements

GR2port strictly requires **Gravity Rush 2 updated to v1.11** (base + patch
`.psarc` table-of-contents hashes and 90+ `eboot.bin` segments/bytes are
verified at every launch). Supported title IDs are European `CUSA04943`
(default), American `CUSA03694`, Japanese `CUSA01114`, and Asian `CUSA04945`.

- `dg_gr2_game_dir` — owned decrypted v1.11 game folder (`{{ dg_ps4_rom_root }}/{{ dg_gr2_title_id }}`)
  holding `eboot.bin`, `Gravite2_Chunk0.psarc`, `Gravite2_Chunk1.psarc`,
  `Gravite2_Patch_Chunk0.psarc`, `Gravite2_Patch_Chunk1.psarc`,
  `sce_module/libc.prx`, and `sce_sys/param.sfo`. Read-only; never modified.
- `dg_gr2_addon_dir` — extracted PS4 DLC directory (`{{ dg_shadps4_addon_install_dir }}`).
  All 4 `CUSA04943` add-ons in the library (`EP9000-CUSA04943_00-ACEUCROWXXXXXXXX`
  *The Ark of Time - Raven's Choice*, `ACEUKIT17XXXXXXX` *Dark Angel Costume*,
  `ACEUPSO2XXXXXXXX` *Phantasy Star Online 2 Collaboration*, and
  `ACEUX1NIERXXXXXX` *NieR:Automata Collaboration*) are mounted directly, and
  `dlc_entitlements: true` + `halloween_items: true` are enabled in `config.json`.
- Read-only `sce_sys` patch overlay: merged backport folders often leave
  `APP_VER = 01.00` in `sce_sys/param.sfo` and omit `sce_sys/npbind.dat` and
  `sce_sys/trophy/trophy00.trp` (which triggers a modal trophy warning dialog at
  boot). Rather than touching the NAS dump or creating per-file symlinks that
  escape `/app0` under `std::filesystem::relative`, the role creates a single
  directory symlink `tools/gr2port/game/<TITLE_ID>` pointing at `dg_gr2_game_dir`
  plus a tiny `tools/gr2port/game/<TITLE_ID>-patch/sce_sys/` overlay holding the
  v01.11 `param.sfo`, `npbind.dat` (`NPWR09071_00`), `trophy/trophy00.trp`
  (68 trophies extracted on first boot), `pic1.png`, and `icon0.png` pulled from
  the optional owned base/update PKGs (`dg_gr2_base_pkg`, `dg_gr2_update_pkg`).

## Install

From `ansible/`:

```sh
ansible-playbook install-gr2port.yml               # install / update
ansible-playbook site.yml --tags gr2port           # same via site.yml
ansible-playbook install-gr2port.yml -e dg_gr2_revert=true   # retire (preserves saves)
```

Because the hardened `gaming` container omits `CAP_SYS_ADMIN` (no FUSE mount),
the role unpacks `Gravity Rush 2™.AppImage` once with `--appimage-extract` into
`tools/gr2port/releases/<version>/appdir/`, syncs the bundled Linux DLSS NGX
library (`libnvidia-ngx-dlss.so.310.9.16`) and `fsr4_lite` SPIR-V shaders into
persistent `tools/gr2port/userdata/`, and symlinks `appdir/userdata` to
`tools/gr2port/userdata/`.

## Launcher & Hotkeys

- Host desktop entry: `gaming-gr2port.desktop` (`Gravity Rush 2 · GR2port`)
- Box wrapper: `{{ dg_box_home }}/bin/gr2port`
  - Default (`gr2port`): focuses `dg_gr2_main_output` (`DP-1`) on Hyprland,
    re-enters `gaming`, pins NVIDIA Vulkan + X11 (`SDL_VIDEODRIVER=x11`,
    `QT_QPA_PLATFORM=xcb`) for 1:1 `3840x2160` XWayland `force_zero_scaling`, and
    runs `AppRun -nolauncher --game <dg_gr2_game_root>` directly into the game.
  - Setup GUI (`gr2port launcher`): opens GR2port's launcher window (Options,
    Controls, Trophy Viewer, Paths) before starting the game.
- Built-in hotkeys:
  - **`F1`** (or **`L3 + R3`** on controller during pause): Trophy Viewer overlay
  - **`F8`**: Reload controller/keyboard bindings live
  - **`F10`**: Toggle built-in FPS / frame-time counter
  - **`F11`** (or **`Alt + Enter`**): Toggle fullscreen

## Graphics Ceiling (RTX 5090 / 4K 240 Hz `DP-1`)

A maxed baseline is seeded **once** into `tools/gr2port/userdata/config.json`
(guarded by `tools/gr2port/.dg-gr2port-settings-v1`) so any later tweaks made in
**Pause → System Menu → Graphics Settings** survive playbook reruns (`changed=0`):

- **Output & Window**: `3840×2160` borderless fullscreen (`fullscreen: true`,
  `exclusive_fullscreen: false`, `automatic_size: false`, `monitor: [4080, 1080]`
  targeting `DP-1` at `3840x2160+2160+0`).
- **Internal Render Resolution**: `render_size: "4K"` (`3840×2160`, `16:9`),
  `render_internal: false`, `dynamic_resolution: "off"`.
- **Frame Rate Cap & Pacing**: `frame_rate: 120` (configured cap via GR2port's
  `120fps v6.0` timing patch + `vblank_frequency: 120`), `vsync: "off"`,
  `low_latency: "reflex"` (NVIDIA Reflex low-latency pacing). Frame generation
  (`frame_generation: false`) is deliberately left off so 120 FPS runs at native
  input latency without interpolated HUD/outline artifacts.
- **Anti-Aliasing / Upscaler**: `upscaler: "dlss"`, `upscale_quality: "native"`
  (**DLAA** at full 3840×2160 via bundled `userdata/dlss/libnvidia-ngx-dlss.so.310.9.16`;
  verified in `userdata/log/log.txt` as `GR2 DLSS: CUDA started` on
  `NVIDIA GeForce RTX 5090, Vulkan 1.4.357`).
- **`Max` Graphics Preset (`graphics_preset: "max"`)**:
  - `shadow_quality: "max"` (4096 / 4096 / 8192 shadow cascades) &
    `shadow_distance: 200` (200%)
  - `anisotropic_filtering: 16` (16× AF)
  - `far_environment_detail: 400`, `near_environment_detail: 400`,
    `character_detail: 400`, `object_distance: 400` (400% LOD & draw distance,
    4× PS4 ceiling)
  - `half_resolution_particles: false` (full-resolution particle shading)
  - `texture_streaming_mb: 0` (Auto / full 32 GB VRAM budget)
  - `ambient_occlusion: "original"`, `fog_quality: "original"`,
    `motion_blur: "original"`, `outlines: "original"`, `bloom: true`,
    `decals: true`, `glass_refraction: true`, `fog_shadows: true`,
    `smoke_and_dust: true`, `distortion: true`
- **In-game settings**: all of the above are also live-editable inside the
  game's native menu at **Options / Pause → System Menu → Graphics Settings**
  (GR2port injects a full PC graphics menu directly into *Gravity Rush 2*'s pause
  screen).

## Controller Policy

GR2port uses native **SDL3** gamepad input with automatic controller prompt
switching (`prompts: "auto"`, bundling PlayStation, Xbox, Switch, Steam Deck,
and keyboard icon packs), rumble (`vibration_enabled: true`), motion sensor
support (`motion_controls_enabled: true`), and background pad polling
(`background_controller_input: true`, `SDL_JOYSTICK_ALLOW_BACKGROUND_EVENTS=1`).

- **8BitDo Ultimate 2 (`2dc8:310b`)**: works out of the box via SDL3 (no Xidi,
  DLL override, or AntiMicroX bridge required). When gyro is unavailable or
  disabled in XInput mode, GR2port automatically maps the right stick to comic
  panel / menu tilt and camera aiming; control schemes Type A–E and motion
  sensitivity can be adjusted in-game under **Pause → System Menu → Controls**
  or via `gr2port launcher` (**Controls** tab).
- Note: during headless installation verification no physical controller was
  awake (`0 controllers are currently connected` in `log.txt`), so live button
  traversal was not exercised in the container test.

## Saves & Backups

On first install, if an existing shadPS4 *Gravity Rush 2* save exists at
`{{ dg_box_home }}/.local/share/shadPS4/home/1000/savedata/{{ dg_gr2_title_id }}`
and `tools/gr2port/userdata/savedata/{{ dg_gr2_title_id }}` does not yet exist,
the role imports it automatically (`system0020` + slot folders).

Persistent user state lives under `{{ dg_box_home }}/tools/gr2port/userdata/`
and is registered in `ansible/group_vars/all/backups.yml` under `dg_save_sets`
as `gr2port`:

- `tools/gr2port/userdata/savedata` — PS4 save slots (`CUSA04943/`)
- `tools/gr2port/userdata/Capture Gallery` — in-game Photo Mode & Treasure Hunt
  shots
- `tools/gr2port/userdata/data` — guest `/data` storage
- `tools/gr2port/userdata/input_config` — custom controller/keyboard bindings
- `file:tools/gr2port/userdata/trophy/NPWR09071_00.xml` — unlocked trophy state
  (excluding the 5.7 MB re-extracted `Icons/` and `Xml/` folder)
- `file:tools/gr2port/userdata/config.json` & `file:tools/gr2port/userdata/users.json`
