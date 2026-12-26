# New Super Mario Bros. DS — Vanilla Deluxe

Native PC port of *New Super Mario Bros.* (Nintendo DS) built from its decompiled C++ core (`nsmb_core.exe` + `nsmb_core.windows.x86_64.dll`) and a Godot 4.8 Forward+ Vulkan frontend ([seiiimy/VanillaDeluxeGodot](https://github.com/seiiimy/VanillaDeluxeGodot)), featuring both Vanilla and Deluxe power-up modes (Ice Flower, Propeller Mushroom, Super Acorn), five live-switchable visual styles, local/online co-op, and optional *New Super Mario Bros. U* Wii U models, scenery, maps, menus, and sounds.

Because upstream currently ships Windows x64 builds only (`VanillaDeluxe-<ver>-Windows-x64-DLSS5.zip`), the `install_vanilla_deluxe` role runs it directly from the host through **GE-Proton** (Vulkan Forward+ backend, never wrapped in `distrobox-enter`).

## Prerequisites (user-owned dumps)

- **Required:** clean USA (`A2DE`) *New Super Mario Bros.* `.nds` ROM (SHA-1 `a22713711b5cd58dfbafc9688dadea66c59888ce`), configured via `dg_vd_rom` (default `{{ dg_roms_final_root }}/nds/New Super Mario Bros. (USA).nds`). Europe (`A2DP`) dumps are rejected by upstream `RomCheck`.
- **Optional (used automatically when present):** decrypted *New Super Mario Bros. U* Wii U dump with `code/`, `content/`, and `meta/` (`dg_vd_wiiu_dir`, default `{{ dg_roms_final_root }}/wiiu/New Super Mario Bros U [USA]`). Unlocks the **Wii U** style (models, scenery, world maps, menus) and supplies Wii U character/object models and extra power-up sounds (`content/CAFE/sound/cafe_redpro_sound.bfsar`) for **Deluxe** mode.

## Install & Revert

```sh
cd ansible
ansible-playbook install-vanilla-deluxe.yml
# or via site.yml:
ansible-playbook site.yml --tags vanilla_deluxe
```

Revert (preserves registered saves and user settings via `revert_guard`):

```sh
ansible-playbook install-vanilla-deluxe.yml -e dg_vd_revert=true
```

Launch from the desktop menu (**New Super Mario Bros. · Vanilla Deluxe**), `omarchy-games-menu`, or terminal:

```sh
vanilla-deluxe          # boot directly into the game
vanilla-deluxe status   # verify binaries, prepared ROM cache, Wii U assets, and configs
```

## Layout & Reproducibility

- Release archive (SHA256-pinned): `ROMS_FINAL/PC/releases/VanillaDeluxe-1.0.6-Windows-x64-DLSS5.zip`
- Versioned binaries: `<dg_box_home>/tools/vanilla-deluxe/releases/<ver>/...` (symlinked at `current`)
- Persistent game data (`RECOMPLAUNCHER_DATA`): `<dg_box_home>/tools/vanilla-deluxe/data/VanillaDeluxe/`
  - `rom/nsmb.nds` & `nsmb_ds_cache.bin` — prepared headlessly once via `Vanilla Deluxe.exe --headless --prepare --game=... --wiiu=...`
  - `wiiu/` — extracted Wii U models, scenery, maps, menus, and `suit_sounds.bin`
  - `saves/{vanilla,deluxe}/nsmb.sav` — 8 KB DS saves per mode
  - `settings.json`, `core/options.cfg`, `core/controls/` — user settings and controller profiles
- Proton prefix: `<dg_box_home>/compatdata/vanilla-deluxe`

## Graphics & Display Defaults

Seeded once via `.dg-vd-settings-v1` (later in-game edits and `F8` style switches persist across playbook reruns):

| Setting | Default | Notes |
|---|---|---|
| Display | Borderless (`window=1`), `3840×2160` (`size=4`) | Launcher focuses `dg_vd_main_output` (`DP-1`) before boot |
| Frame pacing | Monitor refresh (`fps_mode=1`, `fps_cap=240`) + `vsync=true` | Upstream avoids stacking a duplicate FPS cap with V-Sync; Run-Ahead=`2`, Low Delay=`1` |
| Starting style | **Wii U** (`look=2`, `scenery="N_wiiu"`) when Wii U dump is prepared; else **Deluxe** (`look=3`, `scenery="clean"`) | Press **`F8`** in-game anytime to cycle all 5 styles (*Original*, *Original Widescreen*, *Original + New UI*, *Wii U*, *Deluxe*) |
| Deluxe Quality | **Ultra** (`deluxe_quality=3`), 100% native scale (`deluxe_share=100`, `fits_itself=false`) | Locked so auto-fit never downgrades on the RTX 5090 |
| Classic styles | **HD (Redrawn)** (`classic_look=2`), **Widescreen** (`classic_wide=true`) | For strict 4:3 DS pixels, switch in **Options → Video** |
| Optional RTX features | `upscale=0` (Off), `rays=0`, `neural=0`; **More Options** unlocked (`more=1`) | Ships `nvngx_dlss.dll` + `nvngx_dlssnr.dll` (DLSS/DLAA, Ray Tracing, and RTX 50 Neural Rendering) for optional in-game toggles under **Options → Video → More Options** (native 4K Ultra is left default for clean pacing and Proton stability) |

## Gamepad Support

Uses Godot 4 / `CoreInput` native XInput controller support under GE-Proton. The launcher disables Wine's broken `windows.gaming.input` (`WINEDLLOVERRIDES="windows.gaming.input=d"`, `SDL_JOYSTICK_WGI=0`, `PROTON_USE_XALIA=0`) so the reference **8BitDo Ultimate 2** (`2dc8:310b`) enumerates cleanly without input drop-outs. Per-device bindings, deadzone, and rumble are configurable in-game under **Options → Controls** (`Esc` or **Select** opens the PC overlay menu in Classic styles).

## Save Data Backups

Registered under `vanilla-deluxe` in `ansible/group_vars/all/backups.yml`:
- `tools/vanilla-deluxe/data/VanillaDeluxe/saves`
- `tools/vanilla-deluxe/data/VanillaDeluxe/core/controls`
- `file:tools/vanilla-deluxe/data/VanillaDeluxe/settings.json`
- `file:tools/vanilla-deluxe/data/VanillaDeluxe/core/options.cfg`

Derived/re-extractable assets (`rom/nsmb.nds`, `nsmb_ds_cache.bin`, `wiiu/`, `reports/`, and the Proton prefix) are intentionally excluded.
