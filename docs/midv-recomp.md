# MidV Recomp — Cruis'n USA / Cruis'n World / Cruis'n Exotica / Off Road Challenge (Wine)

[Endprodukt/midv-recomp](https://github.com/Endprodukt/midv-recomp) (`v0.5.0`) is a static
recompilation of Midway's **V-Unit / Zeus / Seattle** arcade racers (Cruis'n USA 4.5, Cruis'n
World 2.4/2.5, Cruis'n Exotica 2.4, Off Road Challenge 1.63, and California Speed), forked from
`historicalsource/cruisin-usa`. Both board processors are recompiled to C++ and
shipped as `modules/*.dll`; each game's small `.exe` starter (via the shared
`MidV Recomp Launcher.exe`) loads its module and reads the MAME ROM set for the
assets (graphics, sound, data). It is **not** an emulator and **not** a port of
the games' source.

Role: `install_midv_recomp` (opt-in, `never`-tagged). Run with:

```sh
cd ansible
ansible-playbook install-midv-recomp.yml
```

## Windows-only upstream, run under Wine

Upstream ships a **Windows-only** build (the v0.4.0 notes state "there is no
Linux build", and make no Wine/Proton claim). It renders with **OpenGL 4.5** or
Vulkan 1.1 — **not** Direct3D — so the box runs it under **Wine with the GLX
backend** (`UseEGL=N`, the wine-11 EGL-regression pin shared with the other Wine
roles) and **no DXVK**. The MSVC runtime is added with `winetricks vcrun2022`.
This is not an upstream-supported configuration; treat a first launch as a
"try it and see".

## ROMs — install what you own

Each game is installed **only if its MAME set is present** on the NAS; a game
whose set is missing is skipped (no launcher, no desktop entry). The recomp
accepts merged, non-merged or split MAME sets and reads the set's files directly
(it does not pin a whole-zip checksum).

| Game | Launcher stem | MAME set |
|---|---|---|
| Cruis'n USA | `midv-cruisn-usa` | `crusnusa.zip` (`ROMS_FINAL/mame`) |
| Cruis'n World | `midv-cruisn-world` | `crusnwld.zip` (`ROMS_FINAL/arcade/mame`) |
| Cruis'n Exotica | `midv-cruisn-exotica` | `crusnexo.zip` (`ROMS_FINAL/arcade/mame`) |
| Off Road Challenge | `midv-offroad-challenge` | `offroadc.zip` (`ROMS_FINAL/mame`) |
| California Speed *(optional)* | `midv-california-speed` | `calspeed.zip` + `calspeed/calspeed.chd` |

The sets are looked up in `dg_midv_rom_dir` (default `ROMS_FINAL/mame`, a
current-MAME set); override it in `host_vars/localhost.yml` if yours live
elsewhere. The role symlinks each present set into the game's `roms/` folder
(never copies — the NAS stays the single source of truth).

> **Revision-strict.** The recomp's modules are built from specific revisions —
> Cruis'n USA **4.5** (`crusnusa` parent), Cruis'n World **2.5** (or 2.4), Off
> Road Challenge **1.63** — and reject any other at load ("ROM u10 is not the one
> of version 4.5…"). The old MAME **2003-Plus** reference set ships USA **4.1**
> (`crusnusa41`) and World **2.3** (`crusnwld23`) and will NOT load; use a
> current-MAME romset. `ROMS_FINAL/mame` on this box carries the right revisions.

## Launch and controls

A single wrapper fronts all three games:

```sh
midv-launch usa        # Cruis'n USA
midv-launch world      # Cruis'n World
midv-launch offroad    # Off Road Challenge
midv-launch status     # install / ROM-link / pad status
```

It runs `MidV Recomp Launcher.exe --play <game> --rom Z:<roms/…>` directly (no
GUI launcher), with the shared SDL pad environment so the 8BitDo is seen as a
single clean XInput pad, and a **Select+Start → Alt+F4** exit chord (evsieve, no
grab). In-game: `P` opens the options overlay (video/audio/controls/FFB), `Esc`
quits, `F5`/`F6` internal resolution, `F8` VSync. Pads, wheels, pedals and
shifters can be rebound in the overlay's Controls page.

### Steering sensitivity

The pad/wheel `[analog]` section has **no** sensitivity multiplier — the only
gain lever is `steer_range`, *"percent of the stick's travel that gives full
lock."* Raising it means more travel is needed for full lock, i.e. **less**
sensitive. We seed `steer_range=125` (full lock at 125% travel → a full stick
deflection reaches ~80% lock), a uniform ~20% cut from the linear (100)
baseline. Lower it toward 100 for a snappier, less-capped stick. (The "Steering
sensitivity" item in the options menu is an *arcade NVRAM operator* setting, not
pad input.) `steer_range` is `dg_midv_ini_defaults.steer_range`; the game owns
`cruisn.ini` after the first seed, so tune it live in-game via `P > Controls`.

## Graphics (maxed) and saves

`midvunit.ini` (shared across all installed titles; migrated automatically from legacy `cruisn.ini` on `v0.5.0+`) is seeded once for maximum quality, then the
game owns it:

- `renderer=opengl` (reliable through Wine→GLX on the RTX)
- `window_mode=borderless` — native-4K borderless avoids the Wine
  exclusive-fullscreen RandR refresh crash
- `internal_scale=8` — 8× the arcade's 512×400 (4096×3200), supersampled down
- `aspect=16:9` — widescreen on DP-1 (21:9 also supported)
- `vsync=true`, `draw_distance=600` (max), `shadows=modern`

Saves are the per-game calibrated CMOS files in `nvram/`; these plus `midvunit.ini`
are registered in `dg_save_sets` as `midv-recomp` and backed up by
`backup-saves`. Dumped textures/screenshots are not backed up.
