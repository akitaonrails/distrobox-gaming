# Gran Turismo 6 (Recomp) — Project Grand Tourer Advanced

[PrimeTimerer/Project-Grand-Tourer-Advanced](https://github.com/PrimeTimerer/Project-Grand-Tourer-Advanced)
is a static recompilation (`ps3recomp` + Direct3D 12) of **Gran Turismo 6**
(PlayStation 3, European disc **BCES01893**, update **1.22**). Upstream ships a
Windows x64 D3D12 build; on this box it runs from the host through
**GE-Proton11-1** (VKD3D-Proton).

## Install

```sh
cd ansible && ansible-playbook install-gt6-recomp.yml
```

| Item | Path / Value |
| --- | --- |
| Release | `v20261218-1537` (`GT6_PC_20261218-1537.zip`, SHA256-pinned in `ansible/group_vars/all/gt6_recomp.yml`, staged in `ROMS_FINAL/PC/releases/`; adds 12× fewer HLSL shader variants via `LD_FP_DYN_B6`, startup shader warmup, real `Esc` quit confirmation preserving borderless fullscreen focus, 16-car 60 FPS RSX/SPU optimizations, and live `F2` display/input/physics menus) |
| Shader compiler | Microsoft's native `d3dcompiler_47.dll` (fxc2 build, SHA256-pinned) installed next to `GT6Recomp.exe` and loaded via `WINEDLLOVERRIDES` — **required**, see *Render backend* below |
| Owned disc | `ROMS_FINAL/ps3/Gran.Turismo.6.PS3-DUPLEX` (EU `BCES01893`, `GT.VOL` 15.4 GB verified, symlinked read-only as `game/dev_bdvd`) |
| Updates | Official PKGs `01.02`–`01.22` from `EmuDeck/roms_heavy/ps3-DLC/BCES01893/` plus `01.01` staged in `ROMS_FINAL/PC/releases/gt6-updates/`, extracted into `game/dev_hdd0/game/BCES01893` |
| Decrypted binaries | `game/EMAIN.ELF` (`d65b7e9c…`) and FW 4.93 `game/firmware/libsre.prx` + `libsre_image.bin` (`088bd136…`) prepared via the box's RPCS3 and verified against upstream SHA-256s |
| Install root | `{{ dg_box_home }}/tools/gt6-recomp/` (`releases/<ver>/`, `current/`, shared `game/`, `scratch/`, `logs/`, `GT6Menu.settings.json`) |
| Saves | `game/dev_hdd0/home/00000001/savedata/` + `GT6Menu.settings.json` — backed up by `backup-saves` under `gt6-recomp` |
| Launcher | `{{ dg_box_home }}/bin/gt6-recomp` (host-side GE-Proton11-1) |
| Desktop entry | **Gran Turismo 6 (Recomp)** (`gt6-recomp.desktop`) |

## Render backend (why `d3dcompiler_47` is required)

`GT6Recomp.exe` compiles its D3D12 shaders **from HLSL at runtime**. GE-Proton's
builtin `d3dcompiler_47` forwards those compiles to vkd3d-shader's HLSL
compiler, which does **not** implement `RWTexture2D<T>.GetDimensions()` — used by
the `depth_snapshot_compute` shader. vkd3d rejects it
(`E5005: Method 'GetDimensions' is not defined on type 'RWTexture2D<float>'` →
`Invalid shader`), so both the `live-draw` and legacy D3D12 backends fail to
initialise and the port drops to the **`null` render backend**: the window opens
but only shows the clear colour (an "empty window"), while the PS3 emulation
keeps running on the CPU. Bumping VKD3D-Proton (3.1 → 3.2) does not help — the
gap is in its HLSL front-end.

The fix is Microsoft's native `d3dcompiler_47.dll` (the same fxc2 build
`install_pgr1_recomp` uses), shipped next to the exe and forced native with
`WINEDLLOVERRIDES="d3dcompiler_47=n,b"`. With it the HLSL compiles cleanly, the
`live-draw` D3D12 backend comes up, and the game renders. This is the same
runtime-HLSL class of fix the sibling hk21x recomps need.

## Graphics & Performance

- `GT6Menu.settings.json` is seeded once (`force: false`, so in-game **F2** menu
  edits survive reruns) with `"MenuFullHd": true`, `"ScreenRealRes": 3`
  (**3840×2160** native 4K internal rendering), and `"MenuLang": 2` (English,
  matching upstream Patch `0151+` index order where `1` moved to Japanese).
- **Borderless 4K Fullscreen on `DP-1`:** `PLAY_GT6.bat` opens a `1920×1080`
  window by default (which also clamps `ld_backbuffer_follow`'s D3D12 swapchain
  to `1920×1080`); upstream's `GT6 Launcher.exe` enables fullscreen by exporting
  `GT6_FULLSCREEN=1` and `GT6_MONITOR`. Our launcher focuses
  `dg_gt6_recomp_main_output` (`DP-1`) via Hyprland IPC and exports
  `GT6_FULLSCREEN=1` (`dg_gt6_recomp_fullscreen: true`) plus `GT6_MONITOR=2`
  (`dg_gt6_recomp_monitor: 2`, selecting landscape 4K `DP-1` over portrait
  `DP-2` at `+0+0`) so the game opens borderless fullscreen at native
  **3840×2160** from the first frame. Press **`Alt+Enter`** in-game to toggle
  borderless fullscreen and windowed mode live.
- The launcher exports all upstream `PLAY_GT6.bat` GPU/audio/PDI acceleration
  flags (`GT6_AA=gpu`, `LD_GPU_AA=1`, `GT6_MOVIE_POST=gpu`, `LD_VTX_SLAB=1`,
  `LD_GPU_VERTEX_PULL=1`, `LD_PSO_PREWARM=1`, `GT6_AUDIO_AVX512=1`,
  `GT6_AUDIO_FIFO_CAP=8`, `PS3_AUDIO_BUF_MS=60`, `GT6_NATIVE_PDI_IRQ=1`,
  `GT6_NATIVE_PDI_LEAVES=1`, etc.) and pins the NVIDIA Vulkan ICD for
  VKD3D-Proton.
- `v20261210-0352`–`v20261216-0126` (`Patches 0121–0157`) include RSX night
  specular NaN/FP16/cubemap remap fixes, **Patch `0145` night/dark car-paint
  shadow crush & ambient specular reflection restore** (fixing dark car bodies
  at night), **Patch `0148`–`0150` SmoothMesh car-mesh tessellation** (toggleable
  live in the **F2** overlay), SSR5 dynamic `EnvCube` HGC zero-denominator
  guard and mirror-clear ordering, dusk/tunnel headlight switching (`L3`),
  same-surface sky/cloud panorama mipmaps, Time Trial ghost-car polygon stipple,
  Data Logger line rendering, PSO LRU eviction + 96 MiB `[async-pso]` track-load
  queue fixes, PPU/SPU lockline & RSX FIFO freeze coherency fixes, and the
  `DIV_SAT` UI coverage fix (`#69`).
- Press **F2** in-game for the settings overlay (resolution, looser chase camera,
  LAN mode, trainer/unlocks).
- **Credits Lock (`dg_gt6_recomp_money_cheat: true`):** Seeds `"CreditsLock": true`
  and `"CreditsLockValue": 50000000` (GT6 1.22's 50,000,000 Cr ceiling) in
  `GT6Menu.settings.json` once via `.dg-gt6-credits-seeded` so later **F2**
  toggles persist across reruns.

## Gamepad Policy

Native SDL2 gamepad support (`SDL2.dll` bundled in the release) mapped to XInput
(the port's `cellPad`). The launcher exports `SDL_JOYSTICK_ALLOW_BACKGROUND_EVENTS=1`
(input while the window is unfocused on DP-1), `PROTON_USE_XALIA=0` and
`SDL_JOYSTICK_WGI=0` (keep the live wireless 8BitDo instead of a stale
Windows.Gaming.Input handle — same env as the FM4 static recomp). The 8BitDo
Ultimate 2 works for menus and in-race; without a controller the port logs
`[cellPad] keyboard fallback active on port 0` and accepts the keyboard.
