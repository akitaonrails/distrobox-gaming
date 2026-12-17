# Sega Arcade Systems (Model 1, Model 2, Model 3, NAOMI 1/2)

> **Pre-configured NVRAM (Free Play / casual).** Arcade difficulty,
> lives, time, continues and Free Play are **not** config-file settings
> — each game stores them in binary NVRAM written from its own
> Test/Service menu (no global toggle, and the menus can't be driven
> headlessly). Instead the roles seed the standard **pre-configured
> NVRAM packs** from the NAS (Model 2 `NVDATA/*.DAT`, Supermodel
> `NVRAM/*.nv`, NAOMI `*.zip.nvmem/.eeprom`), which are the
> Free-Play + calibrated + English distributions. This gives unlimited
> credits/continues (the core of "easy") for ~44 Model 2, ~37 Model 3
> and ~97 NAOMI games. Seeding is **one-time** (guarded by a
> `.dg-*-seeded` marker so in-game changes you make later are never
> clobbered) and **non-destructive** (any existing NVRAM is moved to a
> sibling `*.pre-easymode/` backup dir first). Exact per-game
> difficulty/lives/time beyond what the packs set can't be verified
> from the binary NVRAM — if a specific game needs tuning, set it in
> that game's Test menu (Model 2/3: Test button; NAOMI: Service→Test),
> then copy the resulting NVRAM file back into the pack source so it
> stays reproducible.


The Sega arcade ROM sets live under `{{ dg_emudeck_root }}/roms_rare/`
(`model1/`, `model2/`, `model3/`, `naomi/`, `naomi2/`) and each shows up as its own
system in ES-DE. Several emulators cover them:

| System  | Emulator                | Install path                    |
|---------|-------------------------|---------------------------------|
| Model 3 | Supermodel (native)     | AUR `supermodel` package        |
| Model 2 | Model 2 Emulator (wine) | see its section below           |
| Model 1 | Wanszai/MAME           | `tools/model1/`                 |
| NAOMI 1/2 | Flycast (native)      | AUR `flycast-git` (already in)  |

## Sega Model 1 — Wanszai and MAME

Model 1 is opt-in: run `ansible-playbook install-model1.yml` (or
`ansible-playbook site.yml --tags model1`). It installs native MAME plus
**two** Wanszai Wine frontends (Virtua Racing and Virtua Fighter), each
in its own prefix; ES-DE calls `model1-launch` for
`roms_rare/model1/*.zip`. ROM archives are user-supplied and remain in
place: the role never copies or modifies ROM contents.

Pinned Wanszai releases (SHA256-checked, extracted immutably then
rsynced into a work dir that preserves settings/NVRAM):
- **Virtua Racing** `1.0.2b` (`PC-VirtuaRacing102b.zip`)
- **Virtua Fighter** `1.0.4` (`PC-VirtuaFighter.zip`)

Routing: exact `vr` → Wanszai Virtua Racing, exact `vf` → Wanszai Virtua
Fighter; `swa`, clones, Wing War and every other Model 1 set use native
MAME with explicit ROM/config/NVRAM paths. Both Wanszai wrappers need
the **MAME 0.150** game set of their ROM (`vr.zip` / `vf.zip`); box MAME
0.288 reports these missing only a post-0.150 BIOS split (`m1comm` for
vr, `model1io` for vf), which is expected — the game-ROM set is correct
for the wrappers' 0.150 core. Parent/clone compatibility is checked
informationally with MAME, never made a role failure.

Both have desktop entries — **"Virtua Racing"** (`model1-launch vr`) and
**"Virtua Fighter"** (`model1-launch vf`) — for direct Walker/menu
launch, alongside the ES-DE `model1` system.

Run `model1-launch status` for artifact hashes, ROM/prefix/MAME/controller and
config checks. `configure-vr` / `configure-vf` open the respective Wanszai
frontend in its working directory; use its in-app controller/deadzone
settings. Select+Start injects Alt+F4 through a
no-grab `evsieve` helper for both Wine and MAME. Wanszai may stutter under Wine,
so MAME is the fallback.

## Sega Model 3 — Supermodel

Installed by the **`install_supermodel`** role from
[trzy/Supermodel](https://github.com/trzy/Supermodel)'s pinned Linux release
tarball — a self-contained tree at `{{ dg_box_home }}/tools/supermodel/`
(binary + `Config/Games.xml`, `Music.xml`, `Assets/`, `NVRAM/`, `Saves/`).
The AUR `supermodel` snapshot package is **removed**: it lagged upstream
(`0.4_20261108_git_239a77b` vs `0.4-20261116-git-0b82a98`) and its
`/usr/bin/supermodel` wrapper drops its arguments, so a frontend could never
pass a ROM. Do not add `supermodel-git` (orphaned) or `supermodel-bin` (an
unrelated AI tool). Full write-up: [supermodel.md](supermodel.md).

The release tree resolves its data relative to the working directory, so
`supermodel-launch` (`{{ dg_box_home }}/bin/`, deployed by the role) `cd`s
into the tree and passes the ROM through. ROM sets stay on the NAS:
`Config/Supermodel.ini` sets `ROMDirectory={{ dg_supermodel_roms_dir }}` and
`ROMs/` is a symlink to the same folder. The ES-DE `model3` entry launches the
wrapper.

Managed INI keys (`dg_supermodel_settings` in `group_vars/all/supermodel.yml`):
`ROMDirectory`, `FullScreen`, `XResolution/YResolution` (3840×2160), `Throttle`
and the pad mappings. Render flags are on the wrapper's command line:
`-wide-screen -wide-bg -new3d -vsync -ss=2 -upscalemode=3` — true 16:9 FOV
with wide backgrounds (Model 3 has a real widescreen mode, unlike Model 2),
the accurate 3D engine, 2×2 supersampling and the sharpest 2D-layer filter.

**Renders directly on the RTX 5090 via XWayland — NOT gamescope**
(changed 2026-07-29; see below). Supermodel only applies its 4K
resolution in *exclusive fullscreen*, and that mode-set needs a real
video mode. SDL2 defaults to its **Wayland** backend under Hyprland,
which exposes *no* modes — that is the "Unable to enter fullscreen mode:
Couldn't find any matching video modes" error. The wrapper forces SDL
onto **X11** (`SDL_VIDEODRIVER=x11`); XWayland *does* expose the
monitor's real `3840x2160@240` mode, so `-fullscreen` succeeds natively
at 4K. (Supermodel's windowed/borderless path is a dead end — it ignores
`-res` and opens a tiny 496x384 window, ~330x256 at the 1.5 monitor
scale, the "small window, no game" symptom.)

**Why gamescope was dropped (2026-07-29).** It used to run under
`gamescope -f`, but the July host bump (gamescope 3.16.25 + mesa 26.1.5)
broke it: the 7950X3D's **integrated Radeon** now exposes a RADV Vulkan
device, and gamescope grabbed *that iGPU* to composite a Model 3 game →
epilepsy-strobe flicker that never advanced past the boot screen.
Pointing gamescope at the NVIDIA GPU (`--prefer-vk-device 10de:2b85`)
instead threw `vkGetPhysicalDeviceFormatProperties2 returned zero
modifiers` DRM errors → black screen. Native XWayland has none of this.

**GPU is hard-pinned to the RTX 5090** so GL/Vulkan can never fall back
to the iGPU: `__GLX_VENDOR_LIBRARY_NAME=nvidia` +
`__NV_PRIME_RENDER_OFFLOAD=1` route Supermodel's OpenGL (GLX) to the
NVIDIA driver (verified renderer `NVIDIA 610.57.04`), and the `VK_*`
vars keep any Vulkan off the iGPU. Supermodel is native (no wine), so the
wrapper's EXIT trap tears down evsieve cleanly.

**Always opens on the main horizontal monitor (DP-1), never the portrait
DP-2.** SDL exclusive fullscreen needs a matching mode on the window's output.
Since 2026-11-18 Xwayland's screen is the *union* of both outputs
(6000×3840), so an SDL-centred window straddles them and the mode-set still
fails with "no matching video modes" even with DP-1 focused. The wrapper
therefore reads DP-1's offset from `xrandr` and passes
`-window-pos=<x>,<y>`, pinning the video mode to that output, and before that
focuses `${DG_MAIN_OUTPUT:-DP-1}` and re-asserts
`xwayland:force_zero_scaling=true` through Hyprland's Lua IPC — the compositor
socket is shared into the box, but `hyprctl` isn't installed there and
`distrobox-host-exec hyprctl` fails (exit 127), so it talks to
`$XDG_RUNTIME_DIR/hypr/$HYPRLAND_INSTANCE_SIGNATURE/.socket.sock` with
`python3` (`eval hl.dispatch(hl.dsp.focus({ monitor = … }))` and
`eval hl.config({ xwayland = { force_zero_scaling = true } })`; the legacy
`[[BATCH]]dispatch focusmonitor` string is rejected by Hyprland ≥ 0.56).
Best-effort — a no-op off Hyprland.

Verified 2026-07-29 (0.3a/AUR): Scud Race boots and renders fullscreen at 4K
on DP-1 (GL 4.5 core profile, `NVIDIA 610.57.04`) via the ES-DE command path.
Verified 2026-11-18 (pinned `0.4-20261116-git-0b82a98`): `daytona2.zip` opens
from the NAS, `ROMDirectory`, `Supersampling=2`, `UpscaleMode=3` and the
managed inputs are parsed, the renderer is the RTX 5090, and the fullscreen
3840×2160 window lands on DP-1 with no mode error.

Controls: Supermodel's `JOY1_BUTTONn` is 1-based over the SDL joystick
button list, and on xpad-ordered pads (8BitDo dongle, Xbox) the
defaults land wrong: Start on Guide, Coin on L3, accel/brake on the
d-pad, gears 3/4 colliding with Back/Start. The managed
`dg_supermodel_settings` fix this: Start=Start, Coin=Back,
accel/brake=RT/LT, sequential shift on RB/LB (the 4-way shifter is
keyboard-only to avoid the collision). Verify with
`WAYLAND_DISPLAY= $DG_SUPERMODEL_ROOT/supermodel -print-inputs` (or the same
flag on `tools/supermodel/supermodel`). Per-game overrides go in sections named after the ROM set (e.g. `[ daytona2 ]`).

**Exit chord**: `Select+Start` quits — the `supermodel-launch` wrapper
runs an evsieve bridge (no grab) that injects Escape (Supermodel's
UIExit) on a virtual keyboard when the chord fires on any connected
pad. Note the chord necessarily also sends Coin+Start to the game for
an instant — harmless since you're leaving.

**No per-game config needed (unlike Model 2).** Supermodel is native
SDL with a single global mapping — there is no wine joypad-number split
and no per-game `.input` files, so the class of problem Model 2 had
cannot occur here. The pad's SDL axis layout was verified against the
kernel (`/proc/bus/input/devices` ABS bitmap `3003f` = X, Y, Z, RX, RY,
RZ + HAT0, the standard xpad order), confirming the managed mapping is
hardware-correct: steering = left-stick X, **accel = RT** (`RZAXIS`,
SDL axis 5), **brake = LT** (`ZAXIS`, SDL axis 2). Button numbers are
1-based over SDL's list, so `BUTTON8` = Start, `BUTTON7` = Back (Coin),
`BUTTON6`/`BUTTON5` = RB/LB (shift up/down), `BUTTON1` = A (view). The
pad is detected automatically (it's a clean `js0`); the only thing that
can't be verified without hands-on is per-button in-game feel.

## Sega Model 2 — Model 2 Emulator (Wine)

ElSemi's Windows-only Model 2 Emulator v1.1a, run under Wine by the
opt-in **`install_m2emulator`** role
(`ansible-playbook site.yml --tags m2emulator`; knobs in
`group_vars/all/m2emulator.yml`).

Source is the copy already on the NAS at
`{{ dg_external_games_root }}/M2emulator_1.1a` — the segaretro.org
download page is **captcha-gated**, so if that copy is ever lost, fetch
it manually in a browser from <https://segaretro.org/Model_2_Emulator>.

What the role does:

- Copies the emulator **box-local** to
  `{{ dg_box_home }}/emulators/m2emulator` (`rsync --ignore-existing`)
  because NVDATA (high scores), CFG (per-game inputs) and EMULATOR.INI
  are all mutated next to the exe — the NAS original is never run in
  place.
- Creates a dedicated wine prefix (`wineprefixes/m2emulator`) with
  `d3dx9`, `d3dcompiler_47` (the emulator compiles its `scripts/*.ps`
  pixel shaders at runtime) and `dxvk`.
- Symlinks the ROM dir as `ROMS/` next to the exe — the emulator always
  scans that subdir (README), which sidesteps `[RomDirs]` Windows-path
  backslash escaping entirely (a first attempt via ini_file produced a
  mangled `Z:\mnt\\terachad\...` value; don't reintroduce it).
- Manages EMULATOR.INI: `FullScreenWidth=3840`, `FullScreenHeight=2160`
  (fills the 16:9 output — see aspect note), `AutoFull=1` (safe —
  gamescope hosts the mode), 4x FSAA, bilinear, XInput on.
- Deploys `m2emulator-launch`: reduces ES-DE's `%ROM%` path to the
  romset name (`EMULATOR.EXE` takes names, not paths, and resolves the
  zip via the ROMS dir), runs `emulator_multicpu.exe` (the multicore
  build) under gamescope.

**Aspect ratio.** Model 2 games are natively 4:3. Two ways to fill a
16:9 screen exist, and which a game gets depends on whether a *working*
per-game widescreen script is present:

- **True 16:9 (where it works).** ElSemi's emulator can render real
  horizontal-FOV widescreen via a per-game `scripts/<romset>.lua` that
  calls `Model2_SetWideScreen(1)`. Norm's "True 16:9 Widescreen Project"
  scripts are seeded from the NAS pack (`dg_m2_scripts_source`). The
  fighters (VF2 et al.) render correct-proportion widescreen this way —
  verified 2026-08-04.
- **16:9 stretched (fallback).** Games without a working script render
  the 4:3 image stretched ~33% to fill the output.

**Racer widescreen — attempted, unsuccessful, parked (2026-08-04).**
Daytona USA and Sega Rally (`srallyc`) ship widescreen scripts, but they
gate `SetWideScreen(1)` behind an in-game state check keyed to a RAM
address that does **not** match the `emulator_multicpu` build here, so
the call never fires and both render 4:3-stretched. Forcing the call
**always-on** (the same unconditional pattern the fighters use) was
tried on both through the real gamescope path — they *stayed stretched*
rather than gaining FOV, so the emulator's widescreen genuinely does not
engage for these titles under this build. Left at the stable 16:9
stretch; the stock (conditional) pack scripts are restored and no
always-on override is shipped.

**A proper 4:3 pillarbox** was also attempted (emulator renders
2880x2160, gamescope `-w 2880 -h 2160 -S fit`, plus a Hyprland `opaque`
rule) but proved **unstable with this emulator**: it starts centered
with black bars, then the `AutoFull` fullscreen mode-switch (~1s after
launch) drifts the surface off-centre and re-exposes gamescope's
transparent letterbox — the desktop bleeds through and the edges
tear/blink in motion (a screenshot forces a repaint and misleadingly
looks correct; only OBS or the naked eye shows the real state). A
gamescope pillarbox retry in this session never displayed a window at
all (gamescope instability on this box). Filling the whole 16:9 output
(FullScreenWidth = the gamescope width) sidesteps all of it — no
letterbox, no bleed, no drift. The ~33% horizontal stretch is accepted
as the stable trade-off (verified fine by the user). If a future
gamescope/emulator version fixes the drift, revert to the 4:3 approach
in git history (commit `1ee9d1c`).

The ES-DE `model2` system lists `roms_rare/model2/*.zip` and launches
through the wrapper. Verified 2026-07-13: Daytona USA and Sega Rally
boot and render (16:9) cleanly.

Controllers: the prefix gets the same winebus policy as the pc-racing
prefixes (`DisableHidraw=1`, `DisableInput=1`, `Enable SDL=1`,
`Map Controllers=1`) so Wine presents one clean XInput pad to the
emulator's `XInput=1` mode, and the launcher exports the pc-racing SDL
environment (`SDL_JOYSTICK_HIDAPI=0`, background events, the pad
allow-list). The `+xinput` trace confirms the emulator polls
`XInputGetState` with the 8BitDo on slot 0.

**Controller maps are pre-seeded, not hand-configured.** The stock
`M2emulator_1.1a` ships only `daytona`/`daytonam` `.input` files, and
those are a broken **two-device** setup (analog axes on joypad 1,
buttons/hats on joypad 2 — a wheel-plus-buttonbox arcade rig) that does
nothing with a single pad. The `.input` format is a flat array of
4-byte little-endian entries in the game's control display-order plus
an 8-byte analog-enable footer (keyboard = scancode in byte 0; button =
button# in byte-0 high nybble + joypad# in byte-1 low nybble; hat =
0..3 dir in byte 0; axis = axis id in byte 0, joypad in byte 1,
`00 FF` in bytes 2-3). Rather than hand-write these blind (the
per-game control *order* is undocumented), the role seeds a
**pre-configured single-XInput-pad pack** (41 games, all bindings on
joypad 1) from `dg_m2_cfg_source` into the install `CFG/`, **once**,
guarded by a `.dg-cfg-seeded` marker so later in-GUI remaps persist.

Re-mapping in the GUI: the config dialog captures the mouse (a
double-click registers "Mouse Left" instantly, and mouse motion reads
as an axis). Click a control field **once** then press the pad
button / move the stick — don't move the mouse. Windowed mode is
`AutoFull=0` (temporary) or just run `m2emulator-launch <romset>` from
a terminal.

**Exit chord**: `Select+Start` quits. Note Esc only *leaves
fullscreen* in this emulator (it resizes the window, doesn't quit), so
the chord injects **Alt+F4** (WM_CLOSE) via the evsieve bridge, not
Esc.

**Clean exit under gamescope**: gamescope only exits once its whole
child process tree is empty, but `wine <exe>` returns while wine's
background `winedevice.exe` service keeps running — leaving gamescope
as an empty, unclosable window (had to be killed from btop) and
hanging the launcher's `wait`. The gamescope child therefore runs
`wine …; wineserver -k`, so winedevice is torn down the instant the
emulator quits and gamescope exits on its own.

## Sega Rally Championship 1995 — Wanszai decomp port (Wine)

A higher-quality option for **one** Model 2 game: wanszai's
[*Sega Rally Championship (1995)*](https://github.com/wanszai/Sega-Rally-Championship-1995)
— a **native decompilation port** of the Model 2 original (not emulation),
with render up to 8K, multiple aspect ratios, replays, Time Attack with
ghost racers, 2-player split screen, LAN and online, and custom MP3
soundtracks. This **replaces** the earlier Wanszai Model 2 "HD" MAME-core
wrapper (same author/game). The PC build is a Windows binary
(`srally_pc.exe` + bundled `SDL2.dll`), run under Wine by the opt-in
**`install_sega_rally`** role (`ansible-playbook install-sega-rally.yml`,
or `site.yml --tags sega_rally`).

What the role does (knobs in `group_vars/all/sega_rally.yml`):

- Downloads the **pinned** PC release (`SegaRally-PC-0.0.6.zip`,
  sha256-checked, staged in `ROMS_FINAL/PC/releases/`) to the box, extracts it to an immutable `releases/`
  dir, then `rsync`s the app into a work dir **excluding `soundtrack/`,
  `saves/`, `ghosts/`, `nvram/` and `*.ini/*.cfg/*.sav/*.dat`** so a
  future release bump never wipes saves/config (per-version
  `.dg-release-*` marker).
- **Symlinks** the owned ROM beside `srally_pc.exe` as `srallyc.zip` —
  never copied; the port ships no ROM. **Critical ROM gotcha:** the port
  verifies one specific split set,
  **`srallyc.zip` md5 `453f85c575236f1e28b96fe217387e10` (17,280,900 bytes)**.
  This is a **different revision** from the set the old MAME-core wrapper
  used (md5 `386faa66…`) and from the Model 2 Emulator `srallyc` in
  `roms_rare/model2` (md5 `41bf0e8d…`, the decrypted/merged format). The
  role pins and asserts the md5 and links the set **only when it matches**;
  if the matching file is missing it warns and installs anyway (the game
  will not boot a race until you place that exact set at
  `dg_sega_rally_rom_source`, or point that var at it).
- Dedicated Wine prefix with `vcrun2022` and the pc-racing WineBus pad
  policy (`DisableHidraw`/`DisableInput`/`Enable SDL`/`Map Controllers`)
  so the 8BitDo/Xbox pad presents as one clean XInput device. SDL2-based,
  so the pad is native.
- Deploys `sega-rally-launch` (SDL pad env + `Select+Start → Alt+F4`
  exit chord via a no-grab evsieve bridge, `wineserver -k` on exit) plus
  the **"Sega Rally Championship 1995"** desktop entry.

Launch via the desktop entry. Resolution (up to 8K), aspect ratio, custom
soundtrack (`OPTIONS → SOUND → SOUNDTRACK → CUSTOM`, MP3s in a `soundtrack`
folder beside the exe) and controls are set inside the game.
`sega-rally-launch status` prints install/ROM/pad state. **Not yet verified
on the box** (needs the matching `srallyc.zip`): confirm boot, 4K/aspect,
pad, and where saves/ghosts/settings land (for a `dg_save_sets` entry) on
first launch.

## ES-DE gamelists: hiding MAME clone sets

ES-DE never reads the Skraper `gamelist.xml` inside the ROM dirs, so
model2/model3 games showed as raw MAME filenames — and with scraper art
attached, every clone set (daytona/daytonam/daytonase/daytonata all
scrape to "Daytona USA") looked like duplicated entries. The
`configure_esde` role now generates
`ES-DE/gamelists/<system>/gamelist.xml` from the Skraper file via
`arcade-clone-gamelist.py`: entries sharing a display name keep the
shortest filename visible (MAME parents are prefixes of their clones)
and hide the rest (`model2`: 7 hidden, `model3`: 13 hidden). Systems
covered are listed in `dg_esde_arcade_clone_systems`; regeneration
happens on every configure run and discards ES-DE-side
favorites/playcounts for those systems (Skraper file is the source of
truth). Hidden clones stay on disk and can be shown again with ES-DE's
"show hidden games" setting.

## Sega NAOMI 1/2 — Flycast

Both systems run in the already-installed Flycast (`flycast-git`),
launched via the existing `flycast-hires` wrapper (4K internal
resolution).

**ROM layout** (MAME-style, both dirs): `<game>.zip` at the top level;
GD-ROM games additionally keep their `gdl-*/gds-*.chd` inside a folder
named after the zip — flycast resolves the CHD from there
automatically. This is why the ES-DE `naomi`/`naomi2` entries list
**zips only**: a wider extension list would surface the bare CHDs as
duplicate entries that can't boot on their own.

**BIOS**: flycast only finds arcade BIOS sets (`naomi.zip`,
`naomi2.zip`, `awbios.zip`) in its data dir or a configured content
path — NOT in the EmuDeck bios tree. `seed_configs` symlinks them from
`{{ dg_bios_root }}/dc/` into `~/.local/share/flycast/`. Without the
links, NAOMI games fail to boot with no visible error from ES-DE.

Verified 2026-07-13: `azumanga.zip` (NAOMI GD-ROM) and `initdexp.zip`
(NAOMI 2 GD-ROM, Initial D Export) both boot — game ID read, EEPROM
initialized, CHD resolved from the per-game folder. The
`naomi2: Cannot open epr-*.ic27` warnings at startup are flycast
probing for BIOS revisions this `naomi2.zip` set doesn't carry before
settling on a working region — harmless.
