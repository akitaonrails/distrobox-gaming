# Forza Motorsport 3 — ReGPU (`FM3-ReGPU`)

[braaap-stututu/FM3-ReGPU](https://github.com/braaap-stututu/FM3-ReGPU)
(`v0.45.0-beta`) is a static recompilation of *Forza Motorsport 3 Ultimate
Collection (USA)* (Xbox 360, Title ID `4D53084D`, `default.xex` v0.0.0.8) built
on ReXenon + ReGPU's native **Vulkan 1.3** renderer (`dxcompiler.dll` translates
shaders directly to SPIR-V — no VKD3D D3D12 translation). It runs from the host
through **GE-Proton11-1**.

Launch from the menu's **Forza Motorsport 3 (ReGPU)** entry or run `fm3-regpu`
from the host (`fm3-regpu --launcher` opens the optional settings/profiles/wheel
web UI on `127.0.0.1` in your browser).

## Required & Optional Disc Images

Both discs are verified and unpacked headlessly during `ansible-playbook` using
the bundled `launcher/FM3Launcher.exe` (`--install-disc1` and `--install-disc2`)
after staging onto local NVMe (avoiding NFS XISO extraction hazards; temporary
ISO copies are deleted once verified):

| Disc | Variable | Hash | Destination |
|---|---|---|---|
| Ultimate Collection (USA) Disc 1 (Play Disc) | `dg_fm3_disc1` | ISO MD5 `a527154d…`, `default.xex` SHA-256 `aa15372c…` | `tools/fm3-regpu/game/` (~6.8 GB) |
| Ultimate Collection (USA) Disc 2 (Content Install Disc) | `dg_fm3_disc2` | ISO MD5 `e65ff1cd…` | `tools/fm3-regpu/user/dlc/` (all 8 car/track packs, ~3.4 GB) |

Because `game/` and `user/` sit beside `releases/<version>/`, release upgrades
preserve extracted game data, Disc 2 DLC, profiles, and Vulkan shader caches.

## Rebuild & Revert

```sh
cd ansible
ansible-playbook install-fm3-regpu.yml
# Revert (preserves registered saves & settings.ini via revert_guard):
ansible-playbook install-fm3-regpu.yml -e dg_fm3_revert=true
```

## Graphics & Frame-Rate Baseline (RTX 5090 + 4K 240 Hz)

First install seeds `tools/fm3-regpu/user/settings.ini` (`force: false` so
player edits survive reruns):

- **Resolution & Anti-Aliasing:** `resolution=3840x2160` (native 4K internal
  render, `upscaler=off`, `ssaa=1`), `msaa=4` (4× hardware MSAA — note TAA is
  intentionally not selected because upstream drops MSAA to 1× when TAA is on),
  `aa=smaa` (SMAA post-filter), `aniso_from_game=0` (forces **16× anisotropic
  filtering** across all texture fetches).
- **Frame Rate & Presentation:** `fullscreen=1` (borderless fullscreen focused
  onto `DP-1`), `vsync=1`, `max_fps=240` (matches `DP-1`'s 240 Hz refresh rate;
  FM3's native physics tick is 360 Hz and `max_fps` supports `30–360`; `240` is
  the configured cap, while sustained multi-car race FPS at 4K 4× MSAA still
  needs a hands-on check).
- **ReGPU Vulkan Optimizations:** `vram_upload_ring=1` (places per-frame upload
  ring in Resizable BAR VRAM for +18–26% FPS) and `async_present=1`. Leave
  experimental `engine_sound_crossfade` off (upstream notes it worsens steady-rev
  tone sweep). Avoid Alt-Tabbing mid-race (upstream known issue).

## Gamepad Policy

- `fm3.exe` reads Xbox-compatible controllers through **XInput** (`imports_xam`).
- Under GE-Proton, Proton's WineBus maps the **8BitDo Ultimate 2** (`2dc8:310b`)
  to XInput Slot 0 with rumble. The launcher sets
  `WINEDLLOVERRIDES="windows.gaming.input=d"`, `PROTON_USE_XALIA=0`, and
  `native_pads=0` in `settings.ini` so the port's experimental PS/Switch SDL3
  HIDAPI thread does not double-poll pads alongside XInput (`button_icons=xbox`).
  In-race steering, triggers, and rumble still need a hands-on check.

## Save Data

Registered in `dg_save_sets` (`backups.yml`) under `fm3-regpu`:

- `tools/fm3-regpu/user/profiles` — XUID-signed player profiles (`Akita`, etc.)
- `file:tools/fm3-regpu/user/settings.ini` — graphics, controller, and wheel config

Excluded from backups: `tools/fm3-regpu/game/` (6.8 GB Disc 1), `user/dlc/`
(3.4 GB Disc 2 packs), `run/fm3.log`, and shader caches.
