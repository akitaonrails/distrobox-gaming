# Mortal Kombat Recomp (`install_mk_recomp`)

[PocketLucho/MORTALKOMBAT-RECOMP](https://github.com/PocketLucho/MORTALKOMBAT-RECOMP)
(`v2026.12.04`) is a native Linux x86-64 static recompilation and Midway
T-Unit / Wolf Unit runtime covering all four mainline arcade **Mortal Kombat**
games in a single portable application (**replaces** the retired
`VistaLargaGames/Mortal-Kombat-Platinum` single-game remake):

| Game | Arcade Board & Audio | Verified Owned MAME Set | Native Recomp Module |
|---|---|---|---|
| **Mortal Kombat** (1992, rev 5.0) | Midway T-Unit + Williams ADPCM (6809 + YM2151 + OKI6295) | `{{ dg_roms_final_root }}/mame-2003-plus-reference-set/roms/mk.zip` (17 chips) | `recomp/mk.so` (**REC**) |
| **Mortal Kombat II** (1993, rev L3.1) | Midway T-Unit + DCS 2K (ADSP-2105) | `{{ dg_roms_final_root }}/mame-2003-plus-reference-set/roms/mk2.zip` (20 chips) | `recomp/mk2.so` (**REC**) |
| **Mortal Kombat 3** (1995, rev 2.1) | Midway Wolf Unit + DCS 8K | `{{ dg_roms_final_root }}/arcade/mame-neogeo/mk3.zip` (26 chips, including DCS `u2` `0x5273436f`) | `recomp/mk3.so` (**REC**) |
| **Ultimate Mortal Kombat 3** (1995, rev 1.2) | Midway Wolf Unit + DCS 8K | `{{ dg_roms_final_root }}/mame-2003-plus-reference-set/roms/umk3.zip` (26 chips) | `recomp/umk3.so` (**REC**) |

## Install, Direct Launch, & Revert

```sh
cd ansible
ansible-playbook install-mk-recomp.yml

# Revert program files while preserving CMOS saves, mk_recomp.ini, and *.miss logs:
ansible-playbook install-mk-recomp.yml -e dg_mk_recomp_revert=true
```

- **Staged release (`AUTO`)**: `MKRecomp-v2026.12.04-linux-x64.tar.gz` (`SHA256: 9b81450740920b4fdab8d0113809ab9d73b819687`), staged in `{{ dg_roms_final_root }}/PC/releases/` and unpacked to `{{ dg_box_home }}/tools/mk-recomp/MKRecomp/`.
- **Ahead-of-time TMS34010 static recompilation**: During `ansible-playbook`, the bundled `tools/recomp/mkrecomp` + host `g++` translates and compiles all four games' TMS34010 programs directly from your symlinked MAME ROMs into `recomp/{mk,mk2,mk3,umk3}.so` (and deletes intermediate C++ sources immediately), so every game boots with **`REC`** active from the very first launch. Any dynamic jump targets discovered at runtime are logged to `recomp/<game>.miss`; run `mk-recomp --recompile` anytime to fold them into the `.so` modules.
- **Launcher & CLI shortcuts** (`{{ dg_box_home }}/bin/mk-recomp`, desktop entry **Mortal Kombat · Recomp** / `gaming-mk-recomp.desktop`):
  - `mk-recomp` — opens the 4-game launcher menu on `DP-1`.
  - `mk-recomp mk` / `mk2` / `mk3` / `umk3` — boots straight into that title (`--game <id>`).
  - `mk-recomp status` — prints binary, ROM link, and `REC` `.so` status for all four games.

## Graphics & Cabinet Configuration (RTX 5090 · 4K 240 Hz)

`mk_recomp.ini` is seeded once (`force: false` so later changes in **Settings → Video / Machine** persist across reruns), and the launcher focuses `DP-1` and pins NVIDIA OpenGL (`__NV_PRIME_RENDER_OFFLOAD=1`, `__GLX_VENDOR_LIBRARY_NAME=nvidia`):

| Setting | Seeded Value | Effect |
|---|---|---|
| `fullscreen` / `scale` | `1` / `8` | Borderless 4K (`3840×2160`) fullscreen on `DP-1` with HiDPI drawable (`F11` toggles `8×` windowed mode) |
| `opengl` / `shader` | `1` / `0` (**Sharp**) | GPU OpenGL subpixel-sharp 4K shader; press **`R3`** on gamepad or **`F4`** live to cycle **Smooth → Scanlines → CRT → Curved CRT** |
| `aspect` / `integer_scale` | `0` (**4:3**) / `0` | Full-height `2880×2160` 4:3 arcade geometry without horizontal fighter stretching (`F7` cycles **16:9 / 16:10 / Fill**, `F5` toggles integer scaling) |
| **Frame Pacing** | Authentic board clock (~`54.71 Hz`) | Midway T-Unit / Wolf Unit deterministic hardware frame clock (online rollback/lockstep netplay compatible) |
| **Cabinet DIPs** | `free_play=1`, `country=0` (USA), `blood=1`, `violence=1`, `low_blows=1`, `attract_sound=1` | Full uncut arcade presentation with Free Play enabled out of the box |

## Built-In Cheats & Character Unlocks

Open the pause menu (**`Back + Start`** on gamepad, or **`Esc`** / **`F1`**) → **Cheats** to toggle per-revision MAME cheats or write permanent character unlocks directly into the board's CMOS (with valid CMOS checksum):

- **MK (rev 5.0)**: Infinite Energy P1/P2, Go to Bottom of The Pit.
- **MK II (rev L3.1)**: Infinite Energy P1/P2, Fight **Smoke**, Match Before `?` (**Jade**), Winner Fights **Noob Saibot**.
- **MK3 (rev 2.1)**: Permanently **Unlock Smoke** in CMOS, Infinite Energy & Run P1/P2.
- **UMK3 (rev 1.2)**: Permanently **Unlock Mileena, Ermac, and Classic Sub-Zero** in CMOS, Infinite Energy & Run P1/P2.

## Gamepad Support (8BitDo Ultimate 2)

Static `SDL2` GameController input works natively on the host with background events enabled (`SDL_JOYSTICK_ALLOW_BACKGROUND_EVENTS=1`):

| Input | Action |
|---|---|
| **D-Pad / Left Stick** | Move, jump, crouch |
| **Y (North) / X (West)** | High Punch / Low Punch |
| **B (East) / A (South)** | High Kick / Low Kick |
| **RB or RT** | Block |
| **LB or LT** | Block 2 (MK / MK II) · **Run** (MK3 / UMK3) |
| **Start / Back** | Start / Insert Coin |
| **Back + Start** (`Esc` / `F1`) | Open pause / settings / cheats menu (remap any button under **Settings → Controls**) |
| **R3** (`F4`) | Cycle Sharp / Smooth / Scanlines / CRT / Curved CRT filter live |

## Save Data & Backups

Registered in `ansible/group_vars/all/backups.yml` under `mk-recomp`:

- `tools/mk-recomp/MKRecomp/saves` — per-game `mk.nv`, `mk2.nv`, `mk3.nv`, `umk3.nv` CMOS NVRAM (audit stats, high scores, unlocked hidden fighters).
- `file:tools/mk-recomp/MKRecomp/mk_recomp.ini` — display, shader, DIP switch, cheat, and controller configuration.
- `file:tools/mk-recomp/MKRecomp/recomp/{mk,mk2,mk3,umk3}.miss` — discovered runtime jump targets (while `recomp/*.so` binaries are excluded because they recompile from the owned ROMs).
