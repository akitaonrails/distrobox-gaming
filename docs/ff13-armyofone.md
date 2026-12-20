# Final Fantasy XIII Trilogy — ArmyOfOne Overhaul

Reproducible headless deployment of
[`KarpTheMagikarp/ArmyOfOne`](https://github.com/KarpTheMagikarp/ArmyOfOne)
(`v1.1.2`) across all three Steam releases of the *Final Fantasy XIII* trilogy
running under Proton inside the `gaming` box:

- **FINAL FANTASY XIII** — Steam AppID `292120` (`white_data/prog/win/bin/ffxiiiimg.exe`)
- **FINAL FANTASY XIII-2** — Steam AppID `292140` (`alba_data/prog/win/bin/ffxiii2img.exe`)
- **LIGHTNING RETURNS: FINAL FANTASY XIII** — Steam AppID `345350` (`LRFF13.exe`)

## How It Works on Linux Without WebView2

`ArmyOfOne`'s Windows GUI depends on `pywebview` / WebView2, but its entire
patching, journaled backup/revert, container builder, and INI engine
(`patcher/`) is pure standard-library Python with explicit Linux (`sys.platform != "win32"`)
paths.

The `install_ff13_armyofone` role combines two SHA256-pinned upstream artifacts
staged in `{{ dg_roms_final_root }}/PC/releases/`:

1. `ArmyOfOne-v1.1.2-src.tar.gz` — the Python `patcher/` core and game manifests
   (`manifests/{ffxiii,ffxiii2,ffxiii3}.json`).
2. `ArmyOfOne-v1.1.2-windows.zip` — the compiled 32-bit Windows `.dll`/`.asi`
   mod payloads and ReShade 6.8 shaders under `_internal/assets/`.

They are assembled into a self-contained portable tool tree at
`{{ dg_box_home }}/tools/army-of-one/v1.1.2/` (`portable.txt` keeps `.state/`
inside the tool folder) and driven headlessly by
`ansible/roles/install_ff13_armyofone/files/apply_armyofone.py`.

## Installed Fixes & Enhancements

### 1. Bundled `ArmyOfOne v1.1.2` Patches

| Game | Patch ID | Payload & Purpose |
|---|---|---|
| **All three** | `install_novafix` | [`Kartin8/FF13NovaFix`](https://github.com/Kartin8/FF13NovaFix) `1.0.2` (`d3d9.dll` proxy): high-FPS animation/simulation/timing fixes, dynamic controller/keyboard prompt switching, fast XInput hotplug + vibration, 4K UI clipping/sampling fixes, and offline LR Snapshot / Schemata / Chocobo renaming |
| **All three** | `flip_laa_flag` | Flips `IMAGE_FILE_LARGE_ADDRESS_AWARE` on the 32-bit game executable (`2 GB -> 4 GB` user address space, preventing OOM crashes; keeps `untouched.exe` beside `ffxiiiimg.exe`) |
| **FF XIII** | `install_dinput8_shim` | `dinput8.dll` CEG cover beside `ffxiiiimg.exe`: serves `untouched.exe` to Steam's 2014 CEG integrity check while running the 4GB-patched executable |
| **FF XIII** | `install_save_anywhere` | `addons/xiii-save-anywhere/xiii_save_anywhere.asi`: adds **Save** (`Y` / `Triangle` / `E`) directly to the field exploration pause menu and restores exact standing coordinates + story-area state on load (`save-locations/ff13-NN.where`) |
| **FF XIII-2** | `install_audio_fix` | `addons/xiii2-audio/xiii2_audio.asi`: bypasses the accidental XAPO low-pass voice muffle, replaces the 3× clipping `StereoMixdownAPO` with an ITU downmix + peak limiter, and eliminates 7.1 channel 7/8 buzz |
| **Lightning Returns** | `install_lr_engine_fixes` | `addons/lr-engine-fixes/lr_engine_fixes.asi`: five measured town-stutter fixes (staging texture streaming, persistent `shader-cache.bin`, dynamic texture `DISCARD`, late-frame limiter round-down so 17 ms frames aren't held to 33 ms, and previous-frame GPU event query overlap) while keeping LR's native 59.94 Hz simulation clock intact |
| **Lightning Returns** | `install_lr_mouse` | `addons/lr-mouse/lr_mouse.asi`: free mouse camera and left/right-click field strikes/jumps alongside pad input |
| **Lightning Returns** | `install_lr_shadows` | `addons/lr-shadows/lr_shadows.asi`: upgrades LR's 1024 cascade shadow maps to `4096` (`Extreme`) |
| **Lightning Returns** | `install_lr_ao` | `addons/lr-ao/lr_ao.asi`: half-res 12-tap horizon-based ambient occlusion with joint bilateral upsample and lit-surface protection (compiled via Proton's `d3dcompiler_47`) |
| **All three** | `install_reshade` | ReShade `6.8.0` (`ReShade/d3d9.dll`, chained automatically by NovaFix when `D3D9Backend=Automatic`) with game-specific **Fabula-Lous Shader** presets (`SMAA`, `LumaSharpen`, `Curves`, `Vibrance`, `FabulaLous.fx`, plus `FABULA_HAZE` veil removal on XIII-2) |

### 2. Auto-Staged NexusMods 4K UI & DLC Restoration (`dg_ff13_aoo_nexus_mods_mode: auto`)

Staged under `{{ dg_roms_final_root }}/PC/mods/NexusMods/ff13_trilogy/` (fetched
automatically via `scripts/nexus-download.py` when `NEXUS_MODS_API_KEY` is
exported) and installed through `ArmyOfOne`'s journaled `UiBridge.install_mod`:

- **FF XIII** — *4K HD Fonts and GUI v4.1 (Standalone Base Mod)* (`finalfantasy13` mod `67`, file `1317`): `version.dll` + `hd_textures/` redrawing fonts, menus, icons, and map tiles at 4K.
- **FF XIII-2** — *4K HD Fonts and GUI + Shader Fixes v2.2 (Standalone Base Mod)* (`finalfantasyxiii2` mod `40`, file `150`): `version.dll` + 4K fonts/menus/icons/maps + pixel shader fixes for shadow transparency, rain, and depth of field.
- **Lightning Returns** — *4K HD Fonts and GUI v1.0 (Manual Install)* (`lightningreturnsfinalfantasy13` mod `33`, file `119`): `version.dll` + `weiss_data/` 4K fonts, menus, and map tiles.
- **Lightning Returns** — *Outerworld Addons + Aerith Garb Restoration v1.1* (`lightningreturnsfinalfantasy13` mod `23`, files `98` & `99`): unlocks the cut Siegfried garb, Outerworld adornments, and Aerith outfit across both voice sets via `ArmyOfOne`'s pure-Python `patchdata` container builder (no `.NET` patcher execution).

## Graphics & Frame-Pacing Configuration (RTX 5090 / 4K / 240 Hz)

### FF XIII & FF XIII-2 (`NovaFix.ini`, seeded once)

- **Graphics Source**: `OverrideLauncherGraphics=On` (plus `setup.xml` `<confirm_mode>true</confirm_mode>` so Square Enix's launcher is skipped automatically once `setup.xml` exists; on FF XIII-2's very first boot, click **Start** once to let the launcher create `setup.xml`, or re-run the playbook afterward to hide it permanently).
- **Output & Window Mode**: `DisplayMode=BorderlessFullscreen`, `Width=3840`, `Height=2160`, `RefreshRate=Automatic`.
- **Frame Pacing**: `FrameRateLimit=120` (exact 1/2 cadence on the 240 Hz `DP-1` panel, backed by NovaFix's high-FPS animation, Titan route, Chocobo camera, and simulation timing fixes), `VSyncMode=On`, `TripleBuffering=On`.
- **Quality Ceiling**: `ShadowResolution=8192` (*Extreme*), `MSAA=8` (8× hardware MSAA under DXVK + Fabula-Lous SMAA), `AnisotropicFiltering=16`, `D3D9Backend=Automatic` (chains `game -> version.dll -> NovaFix d3d9.dll -> ReShade\d3d9.dll -> Proton system32 DXVK`).

### Lightning Returns (`NovaFix.ini`, `lr-shadows.ini`, `lr-ao.ini`, and in-game menu)

- **Preconfigured files**:
  - `NovaFix.ini`: `D3D9Backend=Automatic` (removes forced VSync stall and chains ReShade 6.8 -> Proton DXVK).
  - `addons/lr-shadows/lr-shadows.ini`: `Enabled=1`, `MapSize=4096` (*Extreme*).
  - `addons/lr-ao/lr-ao.ini`: `Enabled=1`.
  - `addons/lr-engine-fixes/lr-engine-fixes.ini`: all 5 engine stutter fixes enabled (`TextureStreaming=1`, `ShaderCache=1`, `PerFrameRewrites=1`, `FramePacing=1`, `GpuOverlap=1`), keeping LR's native **59.94 Hz (60 FPS)** simulation clock accurate for guard timing and stamina drain.
- **In-game setting (one-time)**: Lightning Returns has no external INI key for its window mode or internal render resolution (`docs/settings.md` in `ArmyOfOne`). On first launch, open **Configuration -> Graphics Settings** (or the top-of-screen menu bar with the mouse before fullscreen) and set:
  - **Display Mode**: `Full Screen`
  - **Resolution**: `3840x2160`
  - **Frame Rate**: `Dynamic` (uncaps from 30 FPS to LR's 60 FPS engine ceiling)
  - **Graphics**: `Advanced` (all sub-options `High` / `Glare: Standard` or `High`)

### In-Game Overlay Hotkeys

- **`F8`** — Opens the **NovaFix** in-game menu (`F10`, `` ` ``, and gamepad stick-click hotkeys are quieted by `ArmyOfOne` so they never fire accidentally mid-battle).
- **`Home`** — Opens the **ReShade 6.8** menu (`Fabula-Lous Shader` preset).

## Proton DLL Overrides & Gamepad Support (8BitDo Ultimate 2)

Proton defaults `d3d9`, `dinput8`, and `version` to Wine builtins, which would
ignore every proxy DLL beside the game executable (and trigger Steam CEG error
`3:0000065432` on FF XIII's 4GB-patched `ffxiiiimg.exe`). The role writes:

```text
WINEDLLOVERRIDES="d3d9,dinput8,version=n,b" %command%
```

into the in-box Steam `localconfig.vdf` for AppIDs `292120`, `292140`, and
`345350`.

- **Controller policy**: All three games use native XInput under Proton, enhanced
  by NovaFix's fast controller hotplug (`SmartControllerHotplug`), XInput rumble
  restoration, and automatic gamepad/keyboard button-prompt switching. No Xidi
  or AntiMicroX bridge is needed for the **8BitDo Ultimate 2**.
- **FF XIII Save Anywhere pad binding**: While paused during field exploration,
  press **`Y`** (Xbox layout / `SaveButton=4`) to open the game's save menu from
  anywhere.

## Save Backups

Registered as `ff13-trilogy` in `ansible/group_vars/all/backups.yml`:

- `<FINAL FANTASY XIII>/white_data/prog/win/bin/addons/xiii-save-anywhere/save-locations`
  (per-slot `ff13-NN.where` field coordinates and story-area state — **not**
  covered by Steam Cloud)
- Proton `compatdata/{292120,292140,345350}` `%LOCALAPPDATA%/SquareEnix/...` save
  directories

## Commands

```sh
cd ansible
# Install / update across all installed trilogy titles (close Steam first, or pass stop_steam):
ansible-playbook install-ff13-armyofone.yml -e dg_ff13_aoo_stop_steam=true

# Refresh host save-backup manifest:
ansible-playbook site.yml --tags backup_saves

# Cleanly revert all patches, Nexus drawer mods, and Steam launch options (preserves saves):
ansible-playbook install-ff13-armyofone.yml -e dg_ff13_aoo_revert=true -e dg_ff13_aoo_stop_steam=true
```
