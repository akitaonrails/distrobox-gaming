# Import Tuner Challenge (native PC port)

`install_itc_recomp` installs [Spooky098529/ITC-Recomp](https://github.com/Spooky098529/ITC-Recomp),
a native Linux port of the Xbox 360 game **Import Tuner Challenge** (Genki /
Ubisoft, 2006; the Western release of *Shutokou Battle X*). It began as a
[ReXGlue](https://github.com/rexglue/rexglue-sdk) static recompilation but ships
as hand-written C++ with its own renderers — **native Vulkan 1.3**, not an
emulator and not Wine. It runs on the discrete NVIDIA GPU via the native Vulkan
path (verified: `native renderer: using NVIDIA GeForce RTX 5090`, 16x
anisotropy, PipeWire audio, no errors).

This is the same family as [Midnight Club: Los Angeles](midnightclub-la.md) and
the other rex Xbox 360 ports — launcher + checksums here, you supply the disc.

## What you need

Your own copy of the game, as an Xbox 360 disc image. The role defaults to the
USA dump already on the NAS:

```
{{ dg_rom_heavy_root }}/xbox360/Import Tuner Challenge (USA).iso
```

Override `dg_itc_iso` in `host_vars/localhost.yml` to point elsewhere. On
install the box's `extract-xiso` unpacks `default.xex` + the `DATA/` tree
(~3.2 GB) once into `tools/itc/game/`, and the retail USA executable is locked
by size + sha256:

| | |
|---|---|
| `default.xex` size | 6 959 104 bytes |
| `default.xex` sha256 | `411e7314f129eea930c73d89769640187413c1b1972b64c96ac8f81583fcfaba` |

A disc that does not match is rejected with a clear message. (The NAS ISO is
read-only inside the box, so the extracted copy lives in box home.)

## Install

```sh
cd ansible
ansible-playbook install-itc.yml        # or: ansible-playbook site.yml --tags itc
```

Launch **"Import Tuner Challenge · ITC"** from the app grid, or run
`{{ dg_box_home }}/bin/itc`.

## Graphics

The launcher passes our max-quality settings as command-line flags (they win
over `itc.toml`, so they never fight your own `itcconfig`/F1 tweaks):

- native **4K** fullscreen on **DP-1** (`--width=3840 --height=2160 --fullscreen=true`);
- the game's own **Vulkan** renderer at **8x MSAA** and **16x** anisotropic filtering, high-detail textures;
- **unlocked frame rate** (`--delta_time=true`) capped at the panel's **240 Hz** (`--max_fps=240`).

Two optional renderers exist (set `dg_itc_renderer`, or press **F1** in game for
their live panel):

- `vulkan-enhanced` — the game's own look plus ambient occlusion, enhanced
  dynamic lighting, per-object motion blur and optional FSR upscaling;
- `vulkan-rt` — experimental ray tracing (needs a fast RT GPU).

The RTX handles 4K/8x MSAA on this 2006 engine with ease; `vulkan-enhanced` is
a reasonable everyday upgrade if you want AO and lamp lighting.

## Controls

Native SDL3 → XInput gamepad input; the 8BitDo works out of the box. The
keyboard can stand in for player 1 (`input_type = "keyboard"` in `itc.toml`).
PC hotkeys: `Ctrl+Q` quit, `F1` renderer panel (see upstream `docs/config.md`).

## Saves, logs, updates

The port resolves everything from the executable's folder (`tools/itc/app/`):

- **saves** → `saves/` (`TXR_DATA_1` game progress, `rep_*` + `*.title`
  replays) — backed up as the `itc-recomp` save set (`backup-saves` /
  `restore-saves`);
- **logs** → `logs/` (set `log_level = "info"` in `itc.toml` to report a bug);
- the Vulkan **pipeline cache** → `cache/`.

A version bump re-extracts only the four shipped files (`itc`, `itcconfig`,
`itcprogress.so`, `itc.toml`), so saves and caches survive. To update, bump
`dg_itc_version` + `dg_itc_asset_sha256` and re-run the playbook
(`check-github-game-updates.py` flags new releases).

## Revert

```sh
ansible-playbook install-itc.yml -e dg_itc_revert=true
```

Removes the launcher, desktop entry and binary tree; your saves in
`tools/itc/app/saves/` and the extracted game data in `tools/itc/game/` are kept.
