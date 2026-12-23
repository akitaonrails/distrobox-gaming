# Zebes — Metroid Prime Trilogy (native recompilation)

[Zebes](https://github.com/Azrapha3l/zebes) is a from-source **static
recompilation** of the Wii *Metroid Prime Trilogy* (`R3ME01`). The game's
PowerPC code is recompiled to C++ and linked into native binaries with the
project's own **native Vulkan 1.3** renderer — it is **not** an emulator and
**not** Wine. Same ReXGlue/recomp family as the Xbox 360 ports in this repo
(Jet2, ITC, Midnight Club).

The role is `install_zebes` (opt-in: `--tags zebes` or `install-zebes.yml`).

## Why this role builds from source

Upstream ships **Windows binaries only** and lists Linux as a "future M7"
milestone (unverified). But like every recomp here, upstream never builds the
*game* executable — the game is recompiled on your machine from your own disc.
So there is no prebuilt Linux release to download; the role **builds the whole
thing on the box** from the box's Clang + the system Vulkan/SDL3, then runs the
launcher's headless `--prepare` to recompile and link the native game. It runs
on the RTX at 4K.

This was proven end-to-end on this box: all four modules (`fe`, `mp1`, `mp2`,
`mp3`) recompile with **0 fallback instructions**, the native `Zebes` ELF boots,
initializes Vulkan 1.3 on the RTX 5090 and renders cleanly (`mpt_tests`:
108/108 pass).

## Three Linux build fixes

The documented Linux build recipe does not work as-is on Arch. The role carries
three small, behaviour-preserving portability fixes (see
`roles/install_zebes/files/zebes-linux-build.patch`):

1. **`src/app/CMakeLists.txt`** — the link-kit staging step passes archive lists
   to `cmake -P` as `-D` values. An unescaped `;` is both split by CMake into
   extra arguments *and* treated as a command separator by `/bin/sh` (which then
   tried to execute the `.a` paths). The patch escapes `;` → `\;` so each list
   arrives as one argument.
2. **`cmake/StageLinkKit.cmake`** — the external libraries resolve to bare `.so`
   dev symlinks (`libvulkan.so` → `libvulkan.so.1`, `libpng16.so`, `libz.so`).
   `file(COPY)` copied the symlink but not its target, leaving a dangling link
   the host link step could not open. The patch adds `FOLLOW_SYMLINK_CHAIN`.
3. **VMA include shim (not a source edit)** — the source includes
   `<vma/vk_mem_alloc.h>`, but Arch's `vulkan-memory-allocator` installs the
   header flat at `/usr/include/vk_mem_alloc.h`. The role stages a `vma/` dir of
   symlinks and points the build at it with `-DMPT_VMA_HEADER_DIR`.

These are good upstream-PR candidates; they are not this repo's bugs.

## What the role does

1. Verifies your owned `dg_zebes_iso` (Metroid Prime Trilogy, USA, `R3ME01`).
2. Requires the box build toolchain (`clang`, `cmake`, `ninja`, `wit`, the VMA
   header — all from `bootstrap_packages`; see `group_vars/all/packages.yml`).
3. Shims the `vma/` include dir.
4. Clones the pinned `dg_zebes_version` tag and applies the Linux patch.
5. `cmake --preset linux-clang-release` (+ `MPT_VMA_HEADER_DIR`) and builds the
   tools, runtime and link-kit with Clang/Ninja.
6. `wit COPY … --wia --compression NONE` converts the disc to a **keyless**
   uncompressed WIA once (a `.rvz`/`.wia` needs no Wii common key; a raw `.iso`
   would — `wit` has the key built in). Stored under `tools/zebes/rom/`.
7. `Zebes-Launcher --prepare --data … --game=…wia --target all` recompiles every
   module's PowerPC to C++, links the native `Zebes` ELF + the four
   `libmpt_<mod>.so` game modules, and builds the Vulkan pipeline cache. The
   long step (minutes). Gated by a per-version marker so it runs **once**.
8. Asserts the role-owned max-quality graphics + aim keys in `zebes.ini` (the
   runtime writes a 720p default on first `--prepare`, so these are merged in
   each run), deploys the launcher, desktop entry and host launcher.

## Graphics (maxed)

Seeded `zebes.ini` (`group_vars/all/zebes.yml`): **borderless fullscreen at
3840×2160** on `DP-1`, `internal_resolution=8` (8× EFB supersampling — trivial
for the RTX on a Wii-era game), vsync on, HD texture packs enabled. The
Hyprland rule (`~/.config/hypr/gaming.lua`) pins the `Zebes` window fullscreen
on `DP-1`. These graphics/aim keys are re-asserted by the role each run (the
game loads them at startup and keeps them through its own rewrites); your other
keys — deadzones, sensitivity, overlays — are preserved.

## Gamepad

The 8BitDo works natively through SDL3 — no mapping layer. `dual_stick_controls=1`
gives the modern twin-stick aiming scheme (vs the original Wii-pointer scheme).

## Playing

Launch **"Metroid Prime Trilogy · Zebes"** (or run `~/bin/zebes` in the box).
The launcher boots the Trilogy front end (`fe`); pick **Metroid Prime**,
**Echoes** or **Corruption** from its menu — the runtime re-execs the chosen
game module in place.

## Saves

The game writes to an in-memory Wii NAND flushed to disk under
`tools/zebes/data/nand`. Registered for NAS backup as the `zebes` save set
(`group_vars/all/backups.yml`): `backup-saves` / `restore-saves`.

## Disk use

The build is heavy on `dg_box_home`: the source + build tree (~1 GB), the
extracted disc + translated C++ + native binaries under `tools/zebes/data`, and
the 7.9 GB keyless WIA under `tools/zebes/rom`. Budget ~17 GB free. The WIA is
only needed for `--prepare`; it can be deleted afterward and regenerated on a
rebuild.

## Updating

Bump `dg_zebes_version` to a newer upstream tag and re-run `install-zebes.yml`.
The new version marker forces a fresh clone + rebuild + recompile (your saves
and converted disc are kept). `scripts/check-github-game-updates.py` reports
when upstream tags a newer release.

## Rebuild from scratch

`ansible-playbook install-zebes.yml` — idempotent. The heavy build/recompile
runs only when the per-version marker is absent. Requires the owned disc image
at `dg_zebes_iso`.
