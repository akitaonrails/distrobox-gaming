# Flycast Resolution

Flycast reads `rend.*` keys inside the `[config]` section of `emu.cfg`.
Do not create a separate `[rend]` section.

The important fix for low-resolution rendering was:

```ini
[config]
rend.EmulateFramebuffer = no
rend.Resolution = 4320
rend.WideScreen = yes
```

Full framebuffer emulation is a compatibility fallback. When enabled globally,
it can force low-resolution rendering and prevent upscaling/widescreen behavior.

The wrapper installed by this repo forces the critical runtime values:

```sh
$DG_BOX_HOME/bin/flycast-hires
```

It passes:

```sh
-config config:pvr.rend=4
-config config:rend.Resolution=4320
-config config:rend.EmulateFramebuffer=no
-config config:rend.WideScreen=yes
-config config:rend.DupeFrames=yes
-config config:rend.DelayFrameSwapping=no
-config config:pvr.AutoSkipFrame=0
```

Use absolute wrapper paths in ES-DE and desktop entries. `distrobox-enter` does
not load the interactive shell PATH used by your terminal.

## Per-Game Widescreen Cheats vs. Generic PVR Widescreen (`Metropolis Street Racer`)

Flycast has two distinct 16:9 mechanisms that must **not** be stacked on the
same title:

1. **Generic PVR viewport hack (`rend.WideScreen = yes`):** Widens the PowerVR2
   horizontal viewport beyond `0..640` without stretching 2D HUD elements.
   Works well for Dreamcast/NAOMI games that submit geometry past the 4:3 edges,
   so it stays the global default.
2. **Built-in anamorphic 16:9 game cheats (`rend.WidescreenGameHacks = yes`):**
   Patches the game's SH-4 camera FOV and horizontal frustum-culling constants
   in RAM (`core/cheats.cpp`) so the game itself renders 16:9 inside `640×480`,
   then stretches horizontally by `134%` (`4:3 → 16:9`).

**Why Metropolis Street Racer (`MK-51012` USA / `MK-5102250` PAL) had blue
left/right bands:** MSR's SH-4 engine aggressively frustum-culls road, skybox,
and building polygons at the 4:3 boundaries (`X = 0..640`). With generic
`rend.WideScreen = yes`, the expanded left/right 16:9 wings had no road or sky
geometry — only the Dreamcast PVR ISP solid royal-blue background plane and
half-clipped trackside barriers.

`dg_flycast_settings` (`ansible/group_vars/all/emulators.yml`) writes per-game
sections into `emu.cfg` (which override both `[config]` and `flycast-hires`'s
`-config` defaults when `MK-51012` / `MK-5102250` loads):

```ini
[MK-51012]
config.rend.WideScreen = no
config.rend.WidescreenGameHacks = yes
config.rend.ScreenStretching = 134

[MK-5102250]
config.rend.WideScreen = no
config.rend.WidescreenGameHacks = yes
config.rend.ScreenStretching = 134
```

Matching per-ROM `.opt` files (`reicast_widescreen_hack = "disabled"`,
`reicast_widescreen_cheats = "enabled"`) are also deployed for the RetroArch
`Flycast` core via `dg_retroarch_core_options` (`ansible/group_vars/all/main.yml`).

**Known MSR engine quirks with the 16:9 memory cheat:**

- **Attract / demo mode:** MSR's self-playing attract demo resets its camera
  differently from live gameplay, so only judge framing inside an actual race.
- **Horizontal centering:** The SH-4 widescreen patch (`0x10A01C = 0x3F99999A`,
  `0x1146FC = 0x3F900000`) can sit slightly right-shifted depending on camera
  view; if noticeable, nudge **Options → Settings → Game Settings → Center
  Screen** inside MSR.

