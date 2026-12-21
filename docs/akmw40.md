# Alex Kidd in Miracle World: 40 Year Edition

Native 64-bit Linux static recompilation and 16-bit remaster of the 1986 Sega
Master System classic **Alex Kidd in Miracle World** by `mr-finster`
([akmw40.pages.dev](https://akmw40.pages.dev/) ·
[mr-finster/akmw40](https://github.com/mr-finster/akmw40)), built from
`lhsazevedo/akmw`'s Z80 disassembly with `SDL3` (`SDL_GPU` Vulkan + OpenGL 3.3
fallback) and `emu2413` FM audio:

- **40 Year 16-bit art (`alexkidd16.pack`)** — algorithmically redrawn from your
  owned ROM in Mega Drive 9-bit color with 1,871 material variants, parallax
  skies, and 3D drop shadows (instant toggle back to 1986 8-bit art via **`LB`**
  or **`F9`**).
- **True widescreen (16:9 up to 32:9)** populated directly from the game's level
  maps, plus **240 Hz sub-pixel smooth motion** while Z80 gameplay runs at
  authentic 60 Hz.
- **YM2413 FM Sound Unit arrangements** for every stage (toggleable with
  Original PSG in *Options → Sound → Music*), **20-second rewind**, **Miracle
  Run** seeded randomizer mode, **4-player / CPU Arena**, and 13 languages.

## Required Owned ROM

Upstream accepts only **Alex Kidd in Miracle World (USA, Europe) (Rev 1)** with
inner ROM SHA-1 `6d052e0cca3f2712434efd856f733c03011be41c` (as `.sms` or inside
a `.zip`):

- Default variable (`dg_akmw40_rom_src`):
  `{{ dg_roms_final_root }}/mastersystem/Alex Kidd in Miracle World (USA, Europe, Brazil) (En) (Rev 1).zip`
  (outer ZIP SHA-256 `05879530bcdc9d44657b2ff07a2c2896e6a83f40233832e4c5688c0ede6c510a`,
  inner `.bin` SHA-1 `6d052e0cca3f2712434efd856f733c03011be41c`).
- Symlinked read-only into `{{ dg_akmw40_gamedir }}/roms/alexkidd.zip` so no ROM
  bytes are copied or modified.

## Install, Update, and Revert

```sh
cd ansible
ansible-playbook install-akmw40.yml
```

- **Staging**: `AlexKidd-linux-x86_64-{{ dg_akmw40_version }}.tar.gz` (`v1.3.0`, adding 2.2×–9× faster art-native shading, Miracle Run fixes, and a Linux minimized-window memory-leak hotfix) is
  SHA256-verified and staged in `{{ dg_roms_final_root }}/PC/releases/`.
- **Install layout**: `{{ dg_akmw40_gamedir }}` (`portable.txt` keeps
  `settings.ini`, `quicksave.state`, and `alexkidd16.pack` inside the game
  folder; extraction is gated on `version + sha256[:12]` in `.dg-installed-ref`
  so same-tag upstream hotfixes are picked up cleanly while preserving saves).
- **Launcher & menu entry**: `{{ dg_akmw40_launcher }}` →
  `gaming-akmw40.desktop` (**Alex Kidd in Miracle World: 40 Year Edition**).
- **Revert** (preserves `settings.ini` and `quicksave.state` via `revert_guard`):
  ```sh
  ansible-playbook install-akmw40.yml -e dg_akmw40_revert=true
  ```

## Graphics & Audio Baseline (Maxed 4K 240 Hz)

The launcher runs natively on the host (`$ORIGIN/lib/libSDL3.so.0`), focuses
`{{ dg_akmw40_main_output }}` (`DP-1`), and pins `SDL_GPU` Vulkan (plus OpenGL
fallback) to the **NVIDIA GeForce RTX 5090** (`nvidia_icd.json`). `SDL3` opens
with `SDL_WINDOW_HIGH_PIXEL_DENSITY` at native **3840×2160**.

On first install (`force: false` so later in-game edits survive reruns), the
role seeds `{{ dg_akmw40_settings }}` with:

| Key | Seeded Value | Effect |
|---|---|---|
| `fullscreen` / `fullscreen_chosen` | `1` / `1` | Fullscreen 3840×2160 on `{{ dg_akmw40_main_output }}` (`F11` / `Alt+Enter` toggles) |
| `enhanced` / `art` | `1` / `1` | **Remastered** mode with **40 Year** 16-bit art (`alexkidd16.pack`, built automatically on first launch in ~15–25 s) |
| `widescreen` | `1` (`Auto`) | True widescreen matching the 16:9 display (supports up to 32:9) |
| `smooth` | `2` (`On`) | Sub-pixel smooth motion at display refresh rate (**240 FPS** on 240 Hz `DP-1`, 60 Hz simulation) |
| `vsync` / `fps` | `1` / `0` | VSync paced to screen refresh (`0` = screen's full rate; switch to `60` in *Options → Screen → Frame rate* for 60 FPS lock) |
| `fx3d` | `1` | 3D drop shadows enabled (`F3` toggles) |
| `shader` | `sharp` | Crisp 4K pixels (`F2` or *Options → Picture → Shader* cycles `crt-scanlines`, `crt-curved`, `lcd`, `composite`) |
| `fm_music` | `1` | YM2413 FM Sound Unit arrangements (*Options → Sound → Music* switches back to Original PSG) |

## Gamepad Policy

Bundled `SDL3` supports modern gamepads (including the reference **8BitDo
Ultimate 2**, `2dc8:310b`, plus up to 4 controllers in **The Arena**) and rumble
natively (`SDL_JOYSTICK_ALLOW_BACKGROUND_EVENTS=1`):

- **D-Pad / Left Stick**: Move
- **X or B**: Punch · **A or Y**: Jump
- **Start**: Pause / Item map
- **LT (hold)**: Rewind (up to 20 seconds) · **RT (hold)**: Fast-forward
- **LB (`F9`)**: Instant live flip between **40 Year 16-bit art** and **1986 8-bit art**
- **L3 / R3 (`F7` / `F8`)**: Quick Save / Quick Load state
- **Back (`View`) or Guide (`Esc`)**: In-game Recomp Options menu (including full per-player button remapping under *Options → Controls*)

## Save Data & Backups

Registered in `ansible/group_vars/all/backups.yml` under `akmw40`:

- `file:tools/akmw40/AlexKidd/settings.ini` — display, audio, Miracle Run /
  Arena preferences, and per-player controller bindings.
- `file:tools/akmw40/AlexKidd/quicksave.state` — quick save-state slot.
- `alexkidd16.pack` (derived automatically from the owned ROM) and `alexkidd.log`
  are excluded from save backups.
