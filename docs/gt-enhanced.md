# Gran Turismo Enhanced — PS1 Static Recompilation (1997 Vector UI Fork, 4K + GE-Proton)

[akitaonrails/GT-Enhanced](https://github.com/akitaonrails/GT-Enhanced) (fork of
`Stormy1701/GT-Enhanced` `v0.9.3` at commit `16ab8661b203`) runs **Gran Turismo**
(PlayStation, North America Rev 1 / Greatest Hits, `SCUS-94194`) as a statically
recompiled Windows x64 Direct3D 11 executable (`gtrecomp.exe`) cross-compiled
reproducibly inside the `gaming` box with MinGW-w64 and run from the host
through **GE-Proton** (DXVK for D3D11→Vulkan, `winegstreamer` Media Foundation
for H.264 course preview videos, and Proton's SDL→XInput layer for the **8BitDo
Ultimate 2**). Managed by `install_gt_enhanced` / `install-gt-enhanced.yml`.

The fork replaces upstream's generic card front-end with a **4K 16:9 GPU-vector
reinterpretation of Gran Turismo's original 1997 UI**: pitch-black `#000000`
canvas, ochre-amber hollow circles and wireframe cards, crimson-maroon active
row highlights, horizontal silver rules, yellow-gold circuit traces, vector
1997 GT emblem and 16-node Simulation Mode Town Map, analog loading tachometer,
and Helvetica / Nimbus Sans bold & bold-oblique typography (bundled in `hd/` as
`ui_font_bold.otf` and `ui_font_italic.otf`, rejecting serif fallbacks under
Wine/Proton).

```sh
cd ansible
ansible-playbook install-gt-enhanced.yml
"$DG_BOX_HOME/bin/gt-enhanced" status
```

## Release & Asset Inventory

| Item | Variable / Location |
| --- | --- |
| Fork source archive | `GT-Enhanced-16ab8661b2034ce21b4d791e997420fc246bfbb7.tar.gz` (`sha256: 1c6850383178263380c11be6705bd75c671fd9e49a141be9230f78dc0ab66856`), staged in `{{ dg_roms_final_root }}/PC/releases/` |
| Base HD asset archive | `gtrecomp-0.9.3-Windows-x64.zip` (`sha256: 0996d0761e42c5098a19aaa24d4974dcbf7c290f48b1cee93eddc48ecf1c9c60`), staged in `{{ dg_roms_final_root }}/PC/releases/` (unpacked for `hd/` skies, hills, carinfo, and H.264 course preview MP4s) |
| Native HLSL compiler | `GTE-d3dcompiler_47-x64.dll` (`sha256: 4432bbd1a390874f3f0a503d45cc48d346abc3a8c0213c289f4b615bf0ee84f3`, pinned `mozilla/fxc2` build installed beside `gtrecomp.exe`) |
| Owned PS1 disc | `dg_gte_disc` (`{{ dg_roms_final_root }}/psx/Gran Turismo (USA) (Rev 1).chd`, Redump `SCUS-94194`, `693,668,304` decoded bytes, CRC32 `2b3845aa`) |
| Active build & symlink | `{{ dg_box_home }}/tools/gt-enhanced/releases/0.9.3-16ab8661b203` (`current` symlink) |
| Persistent user data | `{{ dg_box_home }}/tools/gt-enhanced/data` (`gtrecomp.ini`, `saves/card1.mcd`, `screenshots/`, `cache/prepared.txt`) |
| Persistent mods folder | `{{ dg_box_home }}/tools/gt-enhanced/mods` (`.rtz`, `.zip`, or PNG texture packs overriding `hd/` assets) |
| GE-Proton prefix | `{{ dg_box_home }}/compatdata/gt-enhanced` |
| Host launcher / Desktop | `{{ dg_box_home }}/bin/gt-enhanced` (`gaming-gt-enhanced.desktop`) |

During installation, the role extracts a temporary `.cue`/`.bin` from the owned
`.chd` via `chdman`, lifts all five `SCUS-94194` executables (`SCUS_941.94`,
`GTOS.EXE`, `GTMENU.EXE`, `GTMAIN.EXE`, `GTEND.EXE`) to C via `tools/setup.py`,
removes the temporary `.bin`, cross-compiles `gtrecomp.exe` (`-DGT_DEV_TOOLS=OFF`
Release) with `x86_64-w64-mingw32-g++`, installs `NimbusSans-Bold.otf` and
`NimbusSans-BoldItalic.otf` (`gsfonts`) into `hd/ui_font_{bold,italic}.otf`, and
runs `gtrecomp.exe --prepare` headlessly under GE-Proton once to verify
`SCUS-94194` against the Redump sector CRC32 (`2b3845aa`).

## Graphics & Performance Baseline (RTX 5090 / 4K)

Seeded once into `data/gtrecomp.ini` (`.dg-gte-settings-v1`) so subsequent
in-game **Options** tweaks survive re-runs (`changed=0`):

- **4K Internal Render & Borderless Output:** `render_width=3840`,
  `render_height=2160` (`12×` horizontal / `9×` vertical VRAM scale),
  `window_width=3840`, `window_height=2160`, `fullscreen=1` (borderless 4K on
  `dg_gte_main_output`, default `DP-1`, with `xwayland:force_zero_scaling`).
- **Widescreen, PGXP & Draw Distance:** `widescreen=1` (true 16:9 3D projection
  in races and replays), `pgxp=1` (sub-pixel vertex precision, perspective-correct
  textures, and exact scenery camera translation), `full_track=1` (entire course
  drawn to the horizon with zero pop-in), `full_detail_cars=1` (near LOD car
  bodies and wheels at all distances), `full_mirror=1` (sky and hills in the
  rear-view mirror), and `texture_filter=1`.
- **1997 Vector UI, HD Presentation & Menu Supersampling:** `menu_art=1`
  (renders the fork's 4K 16:9 vector reinterpretation of the original 1997 GT1
  menus, Town Map, dealerships, tune shops, and H.264 `.mp4` course previews),
  `hud_style=1` and `hud=2` (4K vector race HUD and rev counter pulled to 16:9
  edges), `hd_sky=1`, `hd_hills=1`, `interior_view=1` (3D cockpit
  dashboard/wheel view + bumper view on the next `R1`/`RB` press), and
  `menu_ssaa=4` (maximum `4×` supersampling on 3D showroom/turntable cars,
  automatically bounded to D3D11's `16384` / `48 MP` limit).
- **Frame Pacing:** `gtrecomp.exe` paces frames to PS1 NTSC timing (**59.94 Hz**)
  via `QueryPerformanceCounter` and presents with `IDXGISwapChain1::Present(0, 0)`
  so DXVK never stacks a competing VSync wait on top of the internal pacer.
- **Preservation Modes:** Switchable live from **Options > Game Settings > Mode**
  (`Enhanced`, `Preservation+`, or `320×240` `Preservation`); press **Esc**,
  **F1**, or hold **Select / Back** on the pad to return to Enhanced Mode.

## Gamepad Support (8BitDo Ultimate 2)

GE-Proton exposes the **8BitDo Ultimate 2** (`2dc8:310b`) via SDL→XInput with
`PROTON_USE_XALIA=0`, `SDL_JOYSTICK_WGI=0`, `SDL_JOYSTICK_ALLOW_BACKGROUND_EVENTS=1`,
and `WINEDLLOVERRIDES="d3dcompiler_47=n,b;windows.gaming.input=d"`. Preconfigured
in `data/gtrecomp.ini`:

- `controller=dualshock`, `prompts=xbox`, `vibration=100`, `analog_triggers=1`
  (independent analog `RT` throttle and `LT` brake, allowing simultaneous
  trail-braking), and `trigger_effects=1`.
- Driving layout: Left Stick steers, `RT`/`LT` (or Right Stick) accelerate/brake,
  **`A` shifts up** and **`X` shifts down** while driving (remaining Confirm/Back
  in menus), `B` handbrake, `RB` cycles camera views (cockpit → bumper → chase),
  `LB` looks back, `Start` pauses. All actions can be rebound under
  **Options > Button Mapping**.

## Money & Credits Cheat

Enabled by default (`dg_gte_money_cheat: true`, matching
[docs/gt-money-cheats.md](gt-money-cheats.md); set `false` and re-run
`install-gt-enhanced.yml` to set `[game] credits_floor=0` in `gtrecomp.ini`
without rebuilding):

1. **Runtime `[game] credits_floor=99999999` (`runtime/autosave.cpp`):** Reads
   `game.credits_floor` in the settled `GTMENU` branch of `autosave_tick()` so
   Simulation Mode credits (`0x8009B8F4`) are automatically raised to
   **`99,999,999 Cr`** on new and loaded games and immediately refilled after
   every car, tuning-part, or car-wash purchase (test drives remain excluded).
2. **Existing memory-card top-up (`data/saves/card1.mcd`):** When an existing
   `BASCUS-94194GT` save is present on `card1.mcd` with fewer than
   `99,999,999 Cr`, backs up `card1.mcd.pre-cheat.bak`, raises block offset `+4`
   to `99,999,999 Cr`, and recomputes GT1's `(crc & 0xFFFF) | (sum << 16)` block
   checksum.

## Save Data

Registered in `dg_save_sets` (`ansible/group_vars/all/backups.yml`) under
`gt-enhanced`:

- `tools/gt-enhanced/data/saves` (`card1.mcd` + Custom Race / extra-course state)
- `file:tools/gt-enhanced/data/gtrecomp.ini`
