# Country-Box — DKC Returns HD / Tropical Freeze (native recomp)

[Country-Box](https://github.com/zWalt01/Country-Box) (zWalt01, MIT) is a native
Linux / Steam Deck **static recompilation** of two Nintendo Switch titles:

| Game | id | `--play` | Title ID | Accepted version |
|------|----|----------|----------|------------------|
| Donkey Kong Country Returns HD | `dkcrhd` | `returns` | `01009D901BC56000` | 1.0.0 or 1.1.0 (US) |
| Donkey Kong Country: Tropical Freeze | `dkctf` | `freeze` | `0100C1F0051B6000` | 1.0.0 or 1.0.2 (US) |

It is **not an emulator** and ships **no game content**. The game's code is lifted
to C and compiled into a native Vulkan program **on this box** from the user's own
extracted copy. Built on the [Metroid Prime 4 Recomp](https://github.com/jaigner-hub/metroid-prime-4-recomp)
core (Jeff Aigner), the N64Recomp/RT64 family this repo already uses elsewhere.

> **Distinct from `install_dkc_recomp`** — that role is the *SNES* DKC1/2/3
> trilogy. This one is the *HD Switch* games. Different upstream, different ROMs.

Role: `install_country_box` · vars: `group_vars/all/country_box.yml` ·
playbook: `ansible-playbook install-country-box.yml`.

## Requirements (all satisfied on this box)

- **Native x86-64, AVX2 CPU, Vulkan GPU** — no Wine, no emulator. Runs on the RTX.
- **Build toolchain in the box**: `dotnet-sdk` (for the dump extractor), `clang`,
  `lld`, `ninja`, `pkgconf`, `python`, and the dev libs `sdl3`, `vulkan`, `opus`,
  `libvpx`, `zlib` — the role installs them (`dg_country_box_packages`).
- **Your own Switch dump of each game**, plus your Switch keys (the Eden
  `prod.keys` / `title.keys`). The role extracts the dump for you; Country-Box
  itself never touches keys or decrypts anything.

## How a game gets installed

Each game is wired **only if its owned base NSP is present** (`dg_country_box_games`);
a game whose NSP is absent is skipped. For every present game the role:

1. **Extracts** the owned base NSP to plain `exefs/` + `romfs/` under
   `tools/country-box/dumps/<id>/` (on the NVMe — the NAS is mounted read-only
   inside the box). Uses the box LibHac tool `scripts/totk-dump-extractor`
   (generalized to a base `.nsp`/`.xci` with an optional update); the per-title
   key is read from the NSP's own ticket, so `title.keys` need only exist.
   The base NSPs here are US **v1.0.0** — an accepted version, so no update merge.
2. **Validates** the copy (`--add`): Country-Box checks every file by size and
   SHA-256 (Returns HD 368 files, Tropical Freeze 88) and reports the version.
3. **Builds** it (`--prepare`): lifts the code to C, compiles it, prepares the
   shaders. Measured on this box: Tropical Freeze ~40 s, Returns HD ~2.7 min
   (resumable; gated by a per-launcher-version marker so re-runs are cheap).
4. Deploys the `country-box-launch` wrapper + a per-game desktop entry, and
   registers both with the omarchy games menu.

The launcher (prebuilt, SHA256-pinned) is the `Country-Box-linux-x86_64.tar.gz`
release — unpacked to a plain AppDir (`AppRun` + `usr/`), so it runs in the box
with no FUSE. All durable state (per-game builds, shaders, saves, settings) lives
under `--home` = `tools/country-box/data/`.

## Launch, graphics and controls

```sh
country-box-launch returns   # Donkey Kong Country Returns HD
country-box-launch freeze    # Donkey Kong Country: Tropical Freeze
country-box-launch status    # install / build status (JSON)
```

Desktop entries: **"… · Country-Box (on gaming)"**. Each launches fullscreen at
the desktop's native 4K on **DP-1**.

- **Graphics**: fullscreen 4K on the RTX; render scale / FSR are tuned live in
  the in-game overlay (`F1`). Returns HD runs 60 fps across all 81 levels;
  Tropical Freeze is native 16:10 (some shaders still compile during the first
  level loads — short pauses, upstream known issue).
- **NVIDIA/Wayland**: the launcher renders through **XWayland** by default;
  native Wayland on the NVIDIA driver renders broken (upstream issue #26), so
  the wrapper does **not** force `SDL_VIDEODRIVER=wayland` (unlike some other
  recomp roles here). The Vulkan ICD is pinned to the RTX.
- **Gamepad**: the 8BitDo works via SDL3 (`SDL_JOYSTICK_ALLOW_BACKGROUND_EVENTS`).
- **Save states** (experimental upstream): `F5`/`F6`, or **Select+Start** opens
  the in-game menu — so the wrapper adds no Select+Start exit chord (it would
  collide). Game saves, save states and `mp4.ini` live in
  `tools/country-box/data/games/<id>/profile/` and are backed up as the
  `country-box` save set.

## Updates

```sh
country-box-launch status            # or: AppRun --home <data> --check-update
```

Bump `dg_country_box_version` + `dg_country_box_checksum` and re-run the playbook;
`--prepare` then rebuilds only what changed. (The GitHub update checker maps both
launcher stems to `dg_country_box_version`.)

## Notes

- The NSPs this box uses (US, `[…][v0]` base = v1.0.0):
  `ROMS_FINAL/switch/Donkey.Kong.Country.Returns.HD.NSW-nogrp/…` and
  `ROMS_FINAL/switch/Donkey Kong Country - Tropical Freeze/…`. Override NSP paths
  or key locations in `host_vars/localhost.yml`.
- The extracted `dumps/<id>/` (~7 GB Tropical Freeze, ~bigger Returns HD) and the
  `data/` build output are generated state — never committed, and not backed up
  (reproducible from the owned NSP). Only the per-game `profile/` is backed up.
- Windows is upstream-experimental and irrelevant here (we build native Linux).
