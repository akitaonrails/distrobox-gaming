# Jet Set Radio Future (Jet2) — native source port

[`install_jet2`](../ansible/roles/install_jet2) installs **Jet2**
([2Jet2Set/Jet2](https://github.com/2Jet2Set/Jet2)), a native Linux source port
of the Xbox game *Jet Set Radio Future*, built from a 100% byte-matching
decompilation (Ship-of-Harkinian family). It is **not** an emulator and **not**
Wine: a self-contained ELF with bundled SDL3 + `libdxcompiler`, rendering on
**native Vulkan**. On this box it runs on the RTX via the NVIDIA XWayland path at
a locked frame rate (confirmed ~240 fps at the attract screen), so it needs none
of the Proton/gamescope workarounds the Windows games do.

Beyond the base game it adds: up to **480 Hz** game logic, free-look camera, HD
font/HUD/menu assets, custom music / skins / character / graffiti mods, and
**online multiplayer**.

## What you supply

Your own **JSRF disc data** — a folder containing `default.xbe` and a `Media/`
tree, extracted from an owned *Jet Set Radio Future* disc. No ISO or unpack step
is needed: `JSRF_DATA` reads `Media/` in place.

The default points at the copy already on the NAS:

```
ROMS_FINAL/xbox-hdd-ready/Jet Set Radio Future/
  ├── default.xbe
  └── Media/
```

Override with `dg_jet2_data` in `host_vars/localhost.yml` if yours lives
elsewhere.

## Install

```sh
cd ansible
ansible-playbook install-jet2.yml
# or: ansible-playbook site.yml --tags jet2
```

Then launch **"Jet Set Radio Future · Jet2"** from the app grid, or run
`~/bin/jet2` inside the box.

## How it is wired

- **Pinned, reproducible, direct-launch.** Upstream ships several builds a day
  and the bundled GUI `launcher` self-updates. We instead pin one release by
  sha256 (`dg_jet2_version` / `dg_jet2_asset_sha256`), stage the tarball in
  `ROMS_FINAL/PC/releases/`, and launch the **game binary directly** — fast, no
  updater, version-gated re-extraction on a bump.
- **Binary vs state are separated.** The versioned tree lives in
  `tools/jet2/app/` (re-extracted on a version bump). All mutable state is
  redirected out of it:
  - `JSRF_SAVE=tools/jet2/state` → `save/`, `cache/`, `graffiti/`, `mods/`
  - `JSRF_INI=tools/jet2/state/jsrf.ini` → settings
  so a version bump never touches your saves, and backups are a single dir.
- **Max quality (`jsrf.ini`, seeded once).** Native **4K** fullscreen on DP-1,
  **480 Hz** logic, **16× AF**, **8× MSAA**, 20× object draw distance.
  `renderscale` stays 100 (native 4K already meets the bar). The file is seeded
  with `force: false`, so any tweak you make in-game or in the launcher is kept.
  Supersampling (`renderscale` 200/400) is available in the bundled launcher.
- **GPU + display.** Pins the nvidia Vulkan ICD and focuses DP-1 before launch.
- **Gamepad.** 8BitDo works natively over SDL3 (`SDL_JOYSTICK_ALLOW_BACKGROUND_EVENTS=1`);
  the keyboard hints on the title screen only show when no pad is connected.

## Online, custom music & skins

The game binary plays what the launcher has prepared. For the extras, run the
bundled GUI launcher once:

```sh
distrobox-enter -n gaming -- sh -lc \
  'JSRF_DATA="$HOME/.local/...";  tools/jet2/app/launcher'
```

- **Custom music** — drop `.mp3/.flac/.wav` into `tools/jet2/state/mods/music/`;
  the launcher encodes them into the cache on Play.
- **Skins / characters / graffiti** — managed from the launcher's mods UI;
  they live under `tools/jet2/state/mods/`.
- **Online** — playing against the live server may require the **latest** build.
  Either bump `dg_jet2_version` (+ sha256) and re-run the playbook, or let the
  bundled launcher self-update.

## Saves

Registered in `dg_save_sets` as `jet2`: `state/save` (game saves), `state/graffiti`
(player-drawn tags) and `state/jsrf.ini` (settings). The disc `cache/` and
user-supplied `mods/` are excluded (regenerable / kept by you). Backed up by
`~/.local/bin/backup-saves`, restored by `restore-saves.yml`.

## Updating

`scripts/check-github-game-updates.py` tracks `gaming-jet2` against the repo's
releases. To update: bump `dg_jet2_version` and `dg_jet2_asset_sha256` in
`ansible/group_vars/all/jet2.yml` and re-run `install-jet2.yml`.

## Revert

```sh
ansible-playbook install-jet2.yml -e dg_jet2_revert=true
```

Removes the launcher, desktop entry and `tools/jet2/app/`. Your saves/settings
in `tools/jet2/state/` and the JSRF data are left untouched.
