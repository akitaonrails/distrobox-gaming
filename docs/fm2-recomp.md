# Forza Motorsport 2 — ReXGlue Direct3D 12 Static Recompilation

[Alexbeav/forza-motorsport-2-recompilation](https://github.com/Alexbeav/forza-motorsport-2-recompilation)
(`v0.1.0-alpha.2`) is an experimental static recompilation of **Forza Motorsport
2** (Xbox 360, Title ID `4D5307EA`) built on `ReXGlue` (`Alexbeav/rexglue-sdk`
commit `f16992c`) and its `Xenos` Direct3D 12 GPU plugin.

## Why Windows Direct3D 12 via GE-Proton (Instead of Native Linux Vulkan)

Upstream publishes deterministic source-only releases and **only validates the
Windows AMD64 + Direct3D 12 target**. On NVIDIA Blackwell (`RTX 5090`), building
`Alexbeav/rexglue-sdk` (`0.9.0.30-dev.gf16992c`) against its unvalidated Linux
Vulkan `spirv_translator` backend boots to the title screen and then triggers a
deterministic GPU context-switch timeout (`NVRM: Xid 109` → `VK_ERROR_DEVICE_LOST`
→ `VulkanCommandProcessor::CheckSubmissionFenceAndDeviceLoss`) ~4.5 seconds
after translating and submitting Xenos shader pair
`VS 9019CA190338DA7F / PS C2CEBB8B5B098150` (right when pressing **A** at the
title screen), even with `vulkan_sparse_shared_memory = false` and synchronous
FIFO presentation.

Switching to upstream's validated **Windows AMD64 Direct3D 12** build uses
Xenia's mature `dxbc_translator` → DXBC → D3D12 path, which **GE-Proton11-1**
(`VKD3D-Proton`) translates cleanly to Vulkan on the RTX 5090 with zero `Xid`
faults. Our `install_fm2_recomp` role cross-compiles the entire Windows D3D12
runtime (`rexgpu-xenos.dll`, `rexruntime.dll`, `TracyClient.dll`) and `fm2.exe`
reproducibly on Linux inside `gaming` using Clang, LLD, and SHA256-pinned
[Jake-Shadle/xwin](https://github.com/Jake-Shadle/xwin) (`0.10.0`), then launches
`fm2.exe` from the host through GE-Proton.

```sh
cd ansible
ansible-playbook install-fm2-recomp.yml
# Readiness check:
"$DG_BOX_HOME/bin/fm2-recomp" status
# Revert (preserves registered saves & fm2.toml via revert_guard):
ansible-playbook install-fm2-recomp.yml -e dg_fm2_revert=true
```

## Disc & Marketplace DLC Compatibility

| Asset | Variable | Notes |
| --- | --- | --- |
| Retail Xbox 360 ISO (`4D5307EA`) | `dg_fm2_iso` | Extracts once via `extract-xiso` into `tools/fm2-recomp/game/`. Both the European retail `default.xex` (Media ID `3E3180AE`, SHA-256 `9726066f…`) and this library's multi-language USA retail `default.xex` (Media ID `0DF2D3F6`, SHA-256 `95008eb3…`, identical `11,022,336`-byte size and PowerPC function/hook addresses) pass `rexglue codegen` and boot cleanly. |
| Optional Marketplace Car Packs | `dg_fm2_dlc_dir` | Unpacks `ROMS_FINAL/xbox360/Forza Motorsport 2 DLCs/*.zip` (December, February, Nissan Tournament, September STFS containers) into `tools/fm2-recomp/content/`. At startup `fm2.exe` validates and extracts all 4 packages into `user/0000000000000000/4D5307EA/00000002` (full 39-car offline entitlement activation awaits upstream's TU4 release). |

## Graphics & Frame-Rate Baseline (`fm2.toml`)

Seeded once at `{{ dg_box_home }}/tools/fm2-recomp/app/fm2.toml` (`force: false`
so user edits survive reruns):

- **Output Window & Display Placement:** `fullscreen = true`, `monitor = 2`
  (`dg_fm2_monitor`, targeting landscape 4K 240 Hz `DP-1` when portrait `DP-2`
  occupies XWayland `+0+0`), `window_width = 3840`, `window_height = 2160`,
  `window_size_in_pixels = true`, paired with Hyprland socket focus on
  `dg_fm2_main_output` (`DP-1`) before launch.
- **Internal Render Scale (Documented Upstream Limit):** `resolution_scale = 1`,
  `draw_resolution_scale_x = 1`, `draw_resolution_scale_y = 1`. Upstream
  `v0.1.0-alpha.2` explicitly documents that `2x` produces wavy / stained-glass
  graphics corruption and `3x` is untested, so internal Xenos scale is kept at
  the verified `1x` ceiling until upstream lands an upscale fix.
- **Anti-Aliasing & Texture Filtering:** `native_2x_msaa = true` (native Xenos
  2× MSAA surfaces) and `anisotropic_override = 5` (forced **16× anisotropic
  filtering**, upgraded from the SDK's `4×` default).
- **Frame Pacing:** `vsync = true`, `gpu_max_fps = 60` (uses upstream's
  `sdk-fps-cap.patch` host swap pacer matching FM2's 60 Hz guest vblank).
- **Intro Skip:** `FM2_SKIP_INTRO=1` is exported by `bin/fm2-recomp` (matching
  upstream's `Launch FM2.bat` / `Run-Local.ps1`).

## Gamepad Support

`fm2.exe` uses native **SDL3 Gamepad / XInput** (`input_backend = "sdl"`,
`mnk_mode = false` so keyboard/mouse controller emulation never steals slot 0)
under GE-Proton with `WINEDLLOVERRIDES="windows.gaming.input=d"`,
`SDL_JOYSTICK_WGI=0`, `PROTON_USE_XALIA=0`, and
`SDL_JOYSTICK_ALLOW_BACKGROUND_EVENTS=1`. Verified in `fm2.log`:

```text
SDL OnControllerDeviceAdded: "XInput Controller #1", JoystickType(1), GameControllerType(3), VendorID(0x2DC8), ProductID(0x310B)
SDL OnControllerDeviceAdded: Added at index 0.
```

## Save Data

Registered in `dg_save_sets` (`ansible/group_vars/all/backups.yml`) under
`fm2-recomp`:

- `tools/fm2-recomp/user/profiles/B13EBABEBABEBABE` (`ForzaProfile`, `PlayerDatabase`, `Thumbnails`)
- `tools/fm2-recomp/user/B13EBABEBABEBABE` (`4D5307EA/00000001/ForzaProfile`, `scoreboards`, `Headers/00000001`)
- `file:tools/fm2-recomp/app/fm2.toml`

Excluded from backups: `tools/fm2-recomp/game/` (~4.7 GB disc extract),
`user/0000000000000000/` (~200 MB re-derived DLC packages), `user/cache*`
(`.d3d12.xpso` / `.xsh` shader caches), `compatdata/fm2-recomp/`, `content/`,
`work/`, `rexglue-sdk/`, `sdk-install/`, `sdk-win-install/`, and `xwin*`.

## Known Upstream Alpha Limitations (`v0.1.0-alpha.2`)

- Experimental alpha build: upstream completed bounded races, arcade unlocks,
  career startup, and save/reload checks, while noting an unexplained
  spontaneous race crash in an earlier test run (long-session stability is not
  yet qualified).
- Showroom camera fade at full right-stick deflection can briefly blank until
  the stick is released.
