# Gran Turismo 2 — Native Linux PC Port (`UGT2R`)

[CurtisSlone/GT2-PC-Port-Mod-Kit](https://github.com/CurtisSlone/GT2-PC-Port-Mod-Kit)
(`0.5.1`; upstream repository removed/404 as of 2026-12-21, with the SHA256-verified
`GT2-PC-Port-Mod-Kit-0.5.1.zip` release bundle preserved in `ROMS_FINAL/PC/releases/`)
runs **Gran Turismo 2 natively on Linux** via `UGT2R-x86_64.AppImage`
and `gt2-tools` — a byte-matched decompilation on the PSX Runtime (not an
emulator) using Vulkan (`wgpu`). No Wine, GE-Proton, or AntiMicroX bridge is
used. Managed by `install_gt2_pc` / `install-gt2-pc-port.yml`.

```sh
cd ansible
ansible-playbook install-gt2-pc-port.yml
"$DG_BOX_HOME/bin/gt2-pc-port" status
```

## Game Data (Exact v1.0 Disc Required)

The installer fingerprints the disc and accepts **only** *Gran Turismo 2 (USA),
Simulation Mode, v1.0* (`SCUS-94488`, Redump `disc/85`, `680,497,104` bytes, MD5
`7f3e9b9555556da8638d475fd6e46e01`) either as the library CHD at `dg_gt2_chd`
(`ROMS_FINAL/psx/Gran Turismo 2 (Simulation Mode) (v1.0).chd`, unpacked
transiently via `chdman extractcd` during first install) or as `.cue` + `.bin`
at `dg_gt2_cue`. Rev 1 (`disc/2643`), Rev 2 / Greatest Hits (`disc/2818`), and
patched v1.2 dumps are refused by design.

During `install-gt2-pc-port.yml`:

1. `UGT2R-x86_64.AppImage <cue> --install-only` extracts the disc into `data/`
   (~2 GB); the `.cue`/`.bin` is only re-read for `--verify-data`.
2. `gt2-tools builtin build --data data` builds the **Grand Tour 99** city-map
   menus into `data/builtin`.
3. `UGT2R-x86_64.AppImage --warmup-all --warmup-set main` pre-warms all 30 main
   courses and every car in every light set (`3,360` items) with **4×/8× HD
   upscaled textures** and **dense** geometry into `data/scene-cache/` across 24
   threads so races start without background upscaling stutter (reverse, 2P,
   license, and test variants warm automatically on first use).

## Graphics, HD Textures & Frame-Pacing Baseline

`bin/gt2-pc-port` focuses `dg_gt2_main_output` (`DP-1`) via Hyprland and passes
the maxed-out RTX 5090 + 4K 240 Hz flags at `UGT2R`'s Layer 2 (so any later
adjustment you make in-game at **Title Screen → Options → Port Options** saves
to `saves/options.txt` and overrides the launcher cleanly across reruns):

- **Display & Aspect:** `--fullscreen borderless`, `--gpu-scale 8` (highest
  `1..8` internal GPU scale), `--widescreen 16:9` (wide race/license/replay
  frustum culling with pillarboxed 2D menus).
- **Built-in 4×/8× HD Upscaled Textures (`--scene-textures upscaled`):** No
  external texture pack download exists or is needed — `UGT2R` redraws every
  course/world texture at **4×** resolution and car paint at **8×** resolution
  locally from your disc, and enables procedural grass/rock/road detail plus
  volumetric 3D trees and bushes (`trees3d`). Toggle live in a session with
  `Left Alt + F1`.
- **Geometry, LOD & Draw Distance:** `--scene-detail dense` (densified track
  bends, trackside objects, and cars), `--scene-lod upscaled` (rounded LOD-0 car
  bodies at every distance), `--draw-distance 2.5` (built-in 8 MB RAM ceiling),
  and `--scene-reach 8` (8× detailed trackside object reach, eliminating pop-in).
- **Anti-Aliasing, Effects & Reflections:** `--scene-aa msaa4+smaa` (4× MSAA +
  SMAA), `--scene-fx all,dust,headlights` (adds night headlights and off-road
  rally dust on top of `all`), and `PSX_SCENE_COAT=coat` (`Gloss` Fresnel
  clear-coat live cube-map reflections).
- **High-Refresh Pacing & Interpolation:** Adaptive FIFO V-Sync (`4` refreshes
  per field on 240 Hz `DP-1`) paired with `--scene-interp on` (smooth camera and
  world motion interpolated between GT2's game ticks at display refresh rate).
- **Clean Telemetry Defaults:** `--fps-counter off --record off --debug-log off
  --watch off --debug-panel off` so beta input/debug logs do not accumulate in
  `shots/` on every session (`F10` still toggles the debug panel, `F12` saves
  PNG screenshots to `shots/`).

### In-Game Gameplay Option Left at Authentic Default

- **Physics (`Title Screen → Options → Port Options → Game → Physics`):** Left
  at **`Classic`** (GT2's authentic byte-matched physics) so career and license
  behavior match the original game. You can switch to **`Modern`** (`120 Hz`
  rigid-body physics, optionally paired with **`120 Hz camera: On`** and
  **`Ghosts: Smooth`**) anytime on the Port Options page.

## Gamepad Support

`UGT2R-x86_64.AppImage` reads Linux controllers natively via `evdev` as a
**DualShock (`SCPH-1200`) with Analog Mode and Rumble enabled** at power-on (no
wrapper needed). Verified on this box:

```text
UGT2R: players: P1 8BitDo Ultimate 2 Wireless Controller (#1) [port 1, + keyboard]
UGT2R: rumble on 8BitDo Ultimate 2 Wireless Controller (player 1; PSX_RUMBLE=off: none)
UGT2R: pads: DualShock (SCPH-1200) on both ports, analog mode on at power-on
```

Hotkeys while playing: `Select + R3` (or `M`) toggles DualShock analog mode,
`Select + L1 + R1` (or `T`) opens Track Select Test Run, `F12` takes a
screenshot, `P` pauses, `Tab` holds fast-forward.

## Money & Economy Boost (`dg_gt2_money_cheat`)

Enabled by default in `ansible/group_vars/all/gt2_pc.yml`:

- Passes `--save-edit 'credits=99999999'` to `UGT2R-x86_64.AppImage` (press
  **`Insert`** in-game at any time to refill credits to `99,999,999 Cr`) and
  tops up existing `.local/share/gt2-pc/saves/slot*.gt2s` saves to `99,999,999 Cr`.
- Builds and activates `mods/economy-boost` in `mods/load-order.txt`: **10×**
  event prize money (`usa_gtmode_race.dat`) and **90% cheaper** dealer cars and
  tuning parts (`usa_gtmode_data.dat`). Set `dg_gt2_money_cheat: false` and
  re-run `install-gt2-pc-port.yml` to revert.

## Save Data

Symlinked from `{{ dg_box_home }}/.local/share/gt2-pc/` into the versioned
release directory so career progress and Port Options survive `UGT2R` upgrades,
and registered in `dg_save_sets` (`ansible/group_vars/all/backups.yml`) under
`gt2-pc-port`:

- `.local/share/gt2-pc/saves` (`slot1.gt2s`, `slotN.gt2s.prev` automatic
  backups, and `options.txt` Port Options choices)
- `.local/share/gt2-pc/cards` (`card1.mcr`, automatically imported once into a
  save slot on first v0.5.1 boot)

Excluded from backups: `tools/gt2-pc/releases/*/data/` (~2 GB disc extract +
multi-GB `scene-cache/` upscaled textures and dense meshes) and
`.local/share/gt2-pc/shots/` (screenshots).
