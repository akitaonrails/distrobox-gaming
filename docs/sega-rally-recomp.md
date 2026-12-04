# Sega Rally Championship & Plus — Sega Saturn Recompiled

Native 64-bit Linux static recompilation of both Sega Saturn releases of
**Sega Rally Championship** by devMiyax ([Yaba Sanshiro](https://www.yabasanshiro.com/rally-recompile)):

- **Sega Rally Championship Plus (NetLink Edition)** (`sr-recompile`) — builds
  from the North American `MK-81215 V1.001` disc image and enables native
  Saturn 3D Control Pad analog steering/pedals, USB wheel force feedback, and
  **Online Versus** (`pds_lobby_host` WebRTC room/matchmaking helper).
- **Sega Rally Championship (1995 Original)** (`src-recompile`) — builds from
  the North American `MK-81207 V1.006` disc image, mapping modern analog sticks
  and `RT`/`LT` triggers into the original replay/ghost-compatible input format
  alongside USB wheel force feedback.

Upstream distributes `pdt-recompile-builder-<ver>-linux-x64.tar.gz`, a
self-contained AOT SH-2 → C translator with a bundled Zig `0.15.2` compiler,
SDL2, and OpenGL 3.3 runtime (no game code or assets are shipped). At install
time, `install_sega_rally_recomp` translates and links each owned disc into a
native executable in ~6 seconds; both executables share `{{ dg_sr_saturn_game_dir }}`
(`libSDL2-2.0.so.0`, `pds_lobby_host`, and the Saturn `bup/` backup RAM folder).

## Required Owned Discs

At least one supported NTSC 60 Hz Saturn dump must exist (both are built side by
side when present; PAL 50 Hz dumps run unenhanced in upstream `3.2.1`):

| Edition | Variable (`dg_sr_saturn_editions`) | Expected Header | Output Binary |
|---|---|---|---|
| Sega Rally Championship Plus (NetLink Edition, USA) | `{{ dg_rom_root }}/saturn/Sega Rally Championship Plus Netlink Edition (USA).chd` | `MK-81215 V1.001` | `sr-recompile` |
| Sega Rally Championship (1995, USA) | `{{ dg_roms_final_root }}/saturn/Sega Rally Championship (USA)/Sega Rally Championship (USA).cue` | `MK-81207 V1.006` | `src-recompile` |

The role runs `builder --identify --disc <path>` first and asserts both the
expected Saturn product ID and `Enhancements on in 1 of 1 programs` before
compiling.

## Install, Update, and Revert

```sh
cd ansible
ansible-playbook install-sega-rally-recomp.yml
```

- **Builder staging**: `https://www.yabasanshiro.com/api/builder-url?os=linux`
  redirects (HTTP 302) to a presigned S3 URL for
  `pdt-recompile-builder-{{ dg_sr_saturn_version }}-linux-x64.tar.gz`, verified
  against `dg_sr_saturn_builder_sha256` and staged in
  `{{ dg_roms_final_root }}/PC/releases/`.
- **Online Versus helper**: CLI builds (`builder --disc … --out …`) do not copy
  `runtime/pds_lobby_host` automatically (unlike the GUI builder); the role
  installs `pds_lobby_host` beside `sr-recompile` so Plus's **Versus** menu
  works out of the box.
- **Launchers & desktop entries**:
  - `{{ dg_box_home }}/bin/sega-rally-plus-recomp` → `gaming-sega-rally-plus-recomp.desktop`
  - `{{ dg_box_home }}/bin/sega-rally-saturn-recomp` → `gaming-sega-rally-saturn-recomp.desktop`
- **Revert** (preserves Saturn `bup/` saves and `.ini` files registered in
  `dg_save_sets` via `revert_guard`):
  ```sh
  ansible-playbook install-sega-rally-recomp.yml -e dg_sr_saturn_revert=true
  ```

## Graphics & Frame-Rate Configuration (Maxed 4K Baseline)

Both executables render over **native Wayland** (`SDL_VIDEODRIVER=wayland`, with
`SDL_WINDOW_ALLOW_HIGHDPI` enabled in upstream `window.c` so `SDL_GL_GetDrawableSize`
reports full physical **3840×2160** on `{{ dg_sr_saturn_main_output }}`) using
**Mesa Zink (OpenGL 4.6 → Vulkan 1.4)** pinned to the **NVIDIA GeForce RTX 5090**
(`__EGL_VENDOR_LIBRARY_FILENAMES=/usr/share/glvnd/egl_vendor.d/50_mesa.json`,
`MESA_LOADER_DRIVER_OVERRIDE=zink`,
`VK_DRIVER_FILES=/usr/share/vulkan/icd.d/nvidia_icd.json`).

Why Zink over native Wayland instead of proprietary NVIDIA GLX or `gamescope`:

- Proprietary `libnvidia-glcore` (`615.78.08`) hangs indefinitely inside its
  GLSL shader optimizer on `pdt-recompile-builder` `3.2.1`'s Saturn VDP1/VDP2
  uber-shader before mapping a window, whereas Mesa Zink on the RTX 5090 Vulkan
  1.4 ICD compiles and maps in ~1 second (`gl: zink Vulkan 1.4(NVIDIA GeForce RTX 5090 (NVIDIA_PROPRIETARY)), 4.6 (Core Profile) Mesa`)
  and holds a locked **60.0 FPS**.
- Native Wayland avoids XWayland's `1.5×` logical downscaling (`2560×1440`) and
  avoids cross-GPU `gamescope` flicker. The launcher also resolves SDL2's
  1-indexed Wayland display number for `{{ dg_sr_saturn_main_output }}` at startup
  so the game never opens on the portrait secondary monitor if Wayland output
  order shifts.

On first install (guarded by `.dg-graphics-seeded` so in-game changes survive
reruns), the role seeds `sr-recompile.ini` and `src-recompile.ini` with
`dg_sr_saturn_ini_defaults`:

| Key | Seeded Value | Effect |
|---|---|---|
| `fullscreen` | `1` | Native 3840×2160 HiDPI Wayland fullscreen output on `{{ dg_sr_saturn_main_output }}` (`F11` toggles) |
| `monitor` | `2` | 1-indexed SDL Wayland display for `{{ dg_sr_saturn_main_output }}` (kept synchronized at launch by the wrapper) |
| `aspect` | `16:9` | True widescreen: VDP1 3D polygons and RBG0 ground plane render wider at native window resolution while keeping HUD telemetry centered (`4:3` and `21:9` also available in-game) |
| `tween` | `1` | **60 FPS interpolation** — interpolates VDP1 3D sprites/polygons and RBG0 scrolling road planes to 60 FPS while preserving authentic 30 Hz Saturn physics/timing |
| `vsync` | `1` | Tear-free 60 FPS presentation paced to display refresh |
| `crt` | `0` | Sharp 4K 3D output by default (`Hyllian`, `Lottes`, `Lottes grille`, and `NewPixie` CRT shaders can be toggled live from the in-game `Video` menu) |
| `analog` | `1` | Starts in Saturn **3D Control Pad / Multi controller** analog mode by default instead of digital Standard pad |

## Gamepad & Wheel Policy

The runtime uses its bundled SDL2 `GameController` and `Joystick`/`Haptic`
layers natively (`SDL_JOYSTICK_ALLOW_BACKGROUND_EVENTS=1` exported by the
launcher — no Wine, Xidi, or AntiMicroX bridge required):

- **Reference controller (8BitDo Ultimate 2, `2dc8:310b`)**:
  - **Left Stick**: proportional analog steering (native Saturn 3D Control Pad
    mode in `sr-recompile`; mapped into the replay-safe steering record in
    `src-recompile`).
  - **RT / LT**: analog throttle and brake (`rally_pedal` mapping).
  - **D-Pad**: menu navigation and digital steering fallback.
  - **Face buttons (`A` / `B` / `X` / `Y`) & Shoulders (`LB` / `RB`)**: gear
    shift up/down, handbrake, camera view toggle, and menu confirm/cancel.
  - **Start**: pause / start race.
  - **Back (`Select` / `View`) or `Esc`**: opens and closes the recompilation's
    in-game overlay menu (`Video`, `Sound`, `Input`, `Save/Load State`,
    `Versus` in Plus, `Quit`).
- **In-game customization**: open `Esc` / `Back` → **Input** to rebind any
  Saturn pad button, adjust deadzones, or configure a USB force-feedback racing
  wheel (direct-drive and belt/gear wheels supported via SDL2 Haptic).

## Save Data & Backups

Registered in `ansible/group_vars/all/backups.yml` under `sega-rally-recomp`:

- `tools/sega-rally-recomp/game/bup` — portable Saturn Backup RAM directory
  (championship progress, lap records, ghosts, car setups; shared across both
  editions).
- `file:tools/sega-rally-recomp/game/sr-recompile.ini` and
  `file:tools/sega-rally-recomp/game/src-recompile.ini` — display, shader,
  audio, and controller/wheel bindings (with `disc=` kept synchronized by the
  role).
- `state-sr/` and `state-src/` quick save-state slots are OS- and build-version
  specific per upstream `README_en.txt` and are deliberately excluded from NAS
  save backups.
