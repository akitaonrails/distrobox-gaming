# Super Mario Galaxy 2 — FaceShip Static Recompilation

[tangerineturtle1/Faceship](https://github.com/tangerineturtle1/Faceship)
(`v1.1.2`, formerly `tangerineturtle1/Starship`, crate family `sb4`) is a native Rust + **Vulkan 1.3** + **SDL3**
static recompilation of **Super Mario Galaxy 2** (`SB4E01` / `SB4P01` / `SB4J01` / `SB4W01`). Every PowerPC function in `sys/main.dol` is translated
ahead of time into Rust and compiled against a native Rust Wii hardware/OS
reimplementation — no Dolphin core, interpreter, or Wine/Proton layer.

> **Naming note:** Upstream renamed **Starship** to **FaceShip** after `v1.0.0` to avoid colliding with HarbourMasters' Star
> Fox 64 port (`install_starfox64_recomp`) and `/usr/bin/starship`. Internal role, save, and launcher paths keep
> `smg2-starship` (`install_smg2_starship`, `dg_smg2_*`) for backward compatibility.

## Install, Run, and Revert

```sh
cd ansible
ansible-playbook install-smg2-starship.yml
# Revert (preserves NAND saves & settings via revert_guard):
ansible-playbook install-smg2-starship.yml -e dg_smg2_revert=true
```

| Item | Path / Value |
|---|---|
| Release | `v1.1.2` (`FaceShip-Setup-v1.1.2-linux-x86_64`, SHA256-pinned in `ansible/group_vars/all/smg2_starship.yml`, staged in `ROMS_FINAL/PC/releases/`) |
| Owned Wii disc | `EmuDeck/roms_heavy/wii/Super Mario Galaxy 2 [SB4E01]/Super Mario Galaxy 2 [SB4E01].wbfs` (`SB4E01`, Disc 1, Revision 0 — verified and extracted once inside `gaming` with `nodtool` so no Wii common-key file is needed) |
| Install layout | `{{ dg_box_home }}/tools/smg2-starship/` — `app/` (`extracted/` with `sys/main.dol` + `files/`, `sb4-launcher`, and `game/target/release/sb4-game`), `nand/` (persistent Wii saves, symlinked at `app/game/nand`) |
| Settings | `{{ dg_box_home }}/.config/sb4-recomp/settings.toml` (`version = 4`) |
| Launcher & menu | `{{ dg_box_home }}/bin/smg2-starship` → **Super Mario Galaxy 2 · FaceShip** (`gaming-smg2-starship.desktop`) |

### Launcher Subcommands

- `smg2-starship` *(default / desktop entry)*: Focuses `DP-1`, enters `gaming`,
  pins the NVIDIA Vulkan ICD, and boots `sb4-game` directly into *Super Mario
  Galaxy 2*.
- `smg2-starship launcher`: Opens the graphical `sb4-launcher` UI (game-themed
  settings, Dolphin texture-pack selector, Wii `data.bin` save import/export).
- `smg2-starship hd-pack`: Builds or resumes the optional **4× AI-upscaled HD
  texture pack** (`app/hd/pack`) on the RTX 5090 (~50 minutes of GPU inference;
  left off during automated Ansible runs via `dg_smg2_build_hd_pack: false`
  because upstream marks the Linux HD-pack builder experimental in `v1.0.0`).

## Graphics & Frame-Rate Baseline (RTX 5090 / 4K 240 Hz `DP-1`)

`~/.config/sb4-recomp/settings.toml` is seeded once (`force: false`, so in-game
**F2** / **L3 + R3** menu edits survive reruns):

- **Display & Aspect**: `window_mode = "borderless"`, `3840×2160`,
  `aspect_ratio = "auto"` (true widened 16:9+ 3D projection and full-width UI,
  never stretched), `color_depth = "10"` (16-bit internal colour buffer output
  at 10-bit/dithered to eliminate sky/glow banding).
- **Resolution, AA & Filtering**: `internal_resolution = "2160p"` (native 4K
  render), `msaa = 8` (**8× MSAA**), `anisotropy = 16` (**16× AF**),
  `hd_textures = true` (automatically loads `hd/pack` if built, or falls back to
  original textures). Dolphin-format custom texture packs (`tex1_...`) can also
  be pointed at via `smg2-starship launcher` → *Graphics*.
- **Frame Rate & Latency**: `framerate_cap = "monitor"`, `vsync = "on"`,
  `frame_interpolation = true`, `reflex = "on"` (NVIDIA Reflex via
  `VK_NV_low_latency2`). Game logic ticks at authentic **60 Hz** while
  transforms interpolate up to the **240 Hz** display refresh rate (`monitor` is
  the configured cap; Linux GPU windowing is marked experimental upstream in
  `v1.0.0`).
- **Path Tracing (optional)**: Built-in Vulkan ray-traced global illumination /
  reflections (`path_tracing = false` by default so rasterized 4K 8× MSAA holds
  high refresh rates; toggle live in **F2 → Graphics**).

## Gamepad Policy (8BitDo Ultimate 2)

Native **SDL3** gamepad support (`sdl3 3.4+` in the box, `prompts = "xbox"`,
`rumble = true`, `SDL_JOYSTICK_ALLOW_BACKGROUND_EVENTS=1`):

- **Left Stick**: Move Mario
- **Right Stick** *(+ gyro on motion-capable pads)*: Wii Pointer (Star Bits,
  Pull Stars, Yoshi Tongue aiming)
- **A** *(or **RB** while aiming Right Stick)*: Jump / Pull Star grab
- **RT** *(or **B**)*: Shoot Star Bits / Yoshi Tongue / Menu Back
- **X** or **Y**: Spin (`Shake`)
- **LT**: Crouch / Ground Pound (`Z`) · **LB**: Center Camera (`C`)
- **D-Pad**: Camera turn / Look Around / Camera Back
- **Start / Select**: `+` / `-` Pause
- **Hold L3 + R3 (~0.8 s)** *(or **F2** on keyboard)*: Open/close the in-game
  Starship Settings & Quit Game overlay (fully navigable with the controller).

## Save Data (`dg_save_sets`)

Registered in `ansible/group_vars/all/backups.yml` under `smg2-starship`:

- `tools/smg2-starship/nand` — Wii NAND save files
- `file:.config/sb4-recomp/settings.toml` — display, graphics, audio, and controller bindings

Excluded from backups: `tools/smg2-starship/app` (`extracted/` re-extracted
from the owned `.wbfs`, recompiled Rust crates, and optional `hd/` pack) and
`.config/sb4-recomp/texture-dump`.
