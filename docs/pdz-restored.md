# Perfect Dark Zero — PDZ Restored

**PDZ Restored** ([PDZRestored/PerfectDarkZeroRestored](https://github.com/PDZRestored/PerfectDarkZeroRestored))
is an MIT-licensed Xbox 360 Title Update 3 static recompilation of Rare's 2005
*Perfect Dark Zero* (Title ID `4D5307D3`), built on `ReXGlue` and `XenosRecomp`
with a native Direct3D 12 renderer (4K, up to 120 FPS in campaign and menus,
SMAA, 16× anisotropic filtering, extended far lighting, 80 m sun shadows, and
the **Restored** gameplay/AI/audio layer). Windows x64 AVX2 D3D12 build run
from the host through `GE-Proton11-1` (`VKD3D-Proton`) on the RTX 5090.
Managed by `install_pdz_restored` / `install-pdz-restored.yml`
(`site.yml --tags pdz_restored`).

_(Distinct from `install_perfect_dark` in [perfect-dark.md](perfect-dark.md),
which is the 2000 Nintendo 64 *Perfect Dark* decompilation PC port — both titles
are retained side by side.)_

## Game data (required, read-only on NAS)

1. **Xbox 360 retail disc image (`dg_pdzr_iso`)**:
   `<dg_rom_heavy_root>/xbox360/Perfect Dark Zero [NTSCU].iso` — Redump NTSC-U
   XGD2 pressing (`Media ID 41EEAFCB`, `7,834,892,288` bytes). Upstream also
   accepts the other four retail pressings paired with any Title Update 3
   package, or the US Platinum Hits pressing (`40C97944`) without a title update.
2. **Title Update 3 STFS `LIVE` package (`dg_pdzr_tu3_zip`)**:
   `<dg_rom_heavy_root>/xbox360-updates/Perfect Dark Zero/Perfect Dark Zero (USA) (v3).zip`
   (`SHA-256 79d6d3e8d067fb065c4cc3d18899514a03bb4656c0def7f19406d5a4e64c907b`),
   containing `41EEAFCB/TU_16L61UJ_0000004000000.00000000000O1` (`1,703,936` bytes).
3. **Optional multiplayer map packs (not required)**:
   If you own Map Pack One (`28A3533063A3643DD1AF810EE03BFEA893A7C9D74D`:
   Plaza, Rooftops, Trench, GasPlant) and/or Map Pack Two
   (`7841AEFC8C33B6D0BECAF57E4DD4DBAECD104C734D`: Facility, Ruin), run
   `pdz-restored --settings` and add them on the **Map packs** tab; they install
   into `tools/pdz-restored/user/0000000000000000/4D5307D3/00000002/`.

## Release pinning & headless preparation

The release zip (`PDZRestored-1.0.5.zip`, `SHA-256 1188679a6a876b96…`) is
pinned in `ansible/group_vars/all/pdz_restored.yml` and staged in
`<dg_roms_final_root>/PC/releases/PDZRestored-1.0.5.zip`.

During first install (whenever `tools/pdz-restored/data/setup.json` or
`cache/pdz-restored/native_shaders/generated.json` is absent), the role:

1. Sequentially extracts the owned ISO via `extract-xiso` and unpacks Title
   Update 3 into a temporary local NVMe folder (`cache/pdz-restored/setup-stage/`),
   avoiding random Wine seeks over NFS.
2. Runs `PDZRestored.exe --pdz_setup_source=… --pdz_setup_quiet=true --pdz_test_exit_s=2`
   under GE-Proton so the game's own setup hard-links the 4.9 GB disc tree into
   `tools/pdz-restored/data/game/`, unpacks the 29 TU3 files into
   `tools/pdz-restored/data/update/`, verifies the patched XEX image (`SHA-1 4e57d589…`),
   translates all ~2,125 Xbox 360 Xenos shaders to DXIL (`dxcompiler.dll`), and
   pre-builds the 2,352 D3D12 PSO seed recipes (`pso_seed.bin`).
3. Deletes `cache/pdz-restored/setup-stage/` and reaps all Proton background
   processes for `compatdata/pdz-restored`.

First play from `omarchy-games-menu` therefore boots straight into the title
screen with zero setup delay and pre-seeded pipeline caches.

## Install & launch

```sh
cd ansible
ansible-playbook install-pdz-restored.yml
```

The host-side GE-Proton launcher `<dg_box_home>/bin/pdz-restored` focuses
`DP-1`, pins the NVIDIA Vulkan ICD for `VKD3D-Proton`, and supports:

- `pdz-restored` — launch directly into the game (4K, 120 FPS, Restored mode)
- `pdz-restored --settings` — open the **PDZ Restored Settings** window first
  (holding `Shift` at launch does the same)
- `pdz-restored --safe-mode` — run the fallback emulated renderer (locked 60 FPS)
- `pdz-restored status` — verify the binary, `data/setup.json`, TU3 data, DXIL
  shader stamp, and TOML config files

Revert while preserving saves and settings:

```sh
cd ansible
ansible-playbook install-pdz-restored.yml -e dg_pdzr_revert=true
```

## Graphics & frame-rate baseline (RTX 5090 · 4K 240 Hz `DP-1`)

`tools/pdz-restored/config/hardware.toml` is seeded once (`force: false`) and
symlinked into `current/settings/hardware.toml` so later player edits survive
reruns and release bumps:

| Setting | Configured value | Notes |
|---|---|---|
| Renderer | Native D3D12 (`VKD3D-Proton` on RTX 5090) | `pdz_native_renderer` left at upstream auto-native default (dedicated record thread + cached untiling + background shader-variant worker pool `pdz_native_shader_prepare = 2`) |
| Output & render resolution | `3840×2160` borderless fullscreen on `monitor = 2` (`\\.\DISPLAY2` / `DP-1`, `fullscreen = true`, `fullscreen_exclusive = false`) | At 2160p desktop, `100%` render scale automatically selects integer `3×` (`1280×720 × 3 = 3840×2160` native 4K render targets) without mode-switching the 240 Hz `DP-1` display; `dg_pdzr_monitor: 2` selects `DP-1` (`240 Hz`) directly rather than XWayland's `+0+0` portrait `DP-2` (`60 Hz`) |
| Anti-aliasing & filtering | `swap_post_effect = "smaa"`, `anisotropic_override = 5` (**16× AF**), `present_effect = "fsr"` | Highest AA and AF tiers; PDZ draws no MSAA surfaces so `native_2x_msaa` is an upstream no-op |
| Visual preset (`Custom` max) | `pdz_visual_custom = true`, `pdz_far_lighting = true`, `pdz_far_lighting_beams = true`, `pdz_far_lighting_beams_no_fade = true`, `pdz_long_shadows = true`, `pdz_long_shadows_distance = 4.0` (**80 m**) | Enables every `Quality` visual upgrade (lifted 200-light cap, full streetlight beams, 80 m sun shadows) *without* `Quality`'s forced 60 FPS cap; keeps upstream's automatic Outpost long-shadow skip at fixed 120 FPS |
| Frame-rate cap & pacing | **120 FPS** campaign & menus (`pdz_sp_120 = true`, `pdz_sp_auto = false`, `vsync = true`, `pdz_present_pacing = "fixed"`, `host_vblank_pacing = true`) | Phase-locked `240 Hz / 2 = 120 FPS` cadence with `host_vblank_late_latch_ms = 3.0`; multiplayer and split-screen co-op remain locked at the engine's **60 FPS** simulation cap |
| Gameplay preset | `pdz_gameplay_preset_Wed02Dec = "restored"` | Rare bug fixes, guard cover AI fixes, stealth layer, controller aim enhancements, cut Plant the Flag & Protection modes, Sabotage/Protection bots (up to 31 bots), and restored unused Rare audio cues |

In-game hotkeys: `F3` toggles the guest FPS overlay; `F9` opens the **Local
profiles** manager (create or rename player profiles up to 15 ASCII characters).

## Controller policy (8BitDo Ultimate 2)

- **Native SDL3 gamepad backend** (`input_backend = "sdl"`,
  `hid_mappings_file = "gamecontrollerdb.txt"`, `guide_button = true`,
  `input_poll_on_read = true`, `pdz_rumble = true`).
- The launcher sets `PROTON_USE_XALIA=0`, `SDL_JOYSTICK_WGI=0`, and
  `WINEDLLOVERRIDES="windows.gaming.input=d"` so Wine's broken
  `Windows.Gaming.Input` layer cannot shadow XInput/HID enumeration.
- **Couch-first `mapping.toml`**: `mnk_mode = false`, `mnk_mouse = false`, and
  `pdz_mouse_look = false` disable keyboard-as-controller merging so stray desk
  mouse motion never steals player 1 or disables controller rotational aim
  assist / auto-aim (`pdz_mouse_aim_assist_off`). To play with mouse + keyboard
  at the desk, flip `mnk_mode`, `mnk_mouse`, and `pdz_mouse_look` to `true` in
  `tools/pdz-restored/config/mapping.toml`.

## Save data & backups

`PDZRestored.toml` separates persistent state cleanly across three roots:

- **Backed up (`dg_save_sets`: `pdz-restored`)**:
  - `tools/pdz-restored/user` — Xbox 360 profile saves (`pdzsave.dat`),
    `local_profiles.toml`, `profiles/<N>/`, and per-profile `mp_music.txt`
  - `tools/pdz-restored/config` — `hardware.toml` and `mapping.toml`
- **Excluded from backups (re-derived on rebuild)**:
  - `tools/pdz-restored/data` — 4.9 GB prepared disc + TU3 packages + `setup.json`
  - `cache/pdz-restored` — generated DXIL shaders (`native_shaders/`) and D3D12
    pipeline library (`native_cache/`)
