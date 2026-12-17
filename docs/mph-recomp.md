# Metroid Prime Hunters Recomp (`install_mph_recomp`)

[mstan/MetroidPrimeHuntersRecomp](https://github.com/mstan/MetroidPrimeHuntersRecomp) —
a native **recompilation** of the Nintendo DS *Metroid Prime Hunters* (built on
`ndsrecomp`), running as a real executable instead of emulating the hardware.
Opt-in role; installed 2026-08-14.

- **Form:** prebuilt **Linux AppImage** (`v0.8.2`) — no build, no
  deps beyond `libfuse2` / `APPIMAGE_EXTRACT_AND_RUN=1`. Renderer is **OpenGL 4.3
  compute**; input is **native SDL** (gamepad works out of the box).

Release sweep 2026-10-23: `v0.7.8-alpha` has Windows and source archives but no Linux binary. The working Linux AppImage stays at `v0.7.3-alpha` pending a tested Linux build or Wine migration.
- **Ships no game data.** It boots BIOS-less using the built-in **FreeBIOS +
  generated firmware**, so no DS BIOS/firmware dump is needed.

## Required ROM (strict)

The runner validates the ROM and accepts **only USA rev-0**:

- **`Metroid Prime - Hunters (USA).nds`** — game code **`AMHE`**, 64 MiB,
  **SHA-256 `7d0a98ff98e1b7c985d1f3d89b01730af1b2115061a4dfea847612d217a8b855`**.
- **Rejected:** `(USA) (Rev 1)` (`bcd9c2d4…`) and the Pt-Br fan translation
  (`044dfe47…`) — both are `AMHE` but modified/revised, so they fail the check.

The ROM stays on the NAS (`dg_mph_rom`) and is passed to the runner with
`--rom`; it is never copied.

## Install / run / revert

```sh
cd ansible
ansible-playbook install-mph-recomp.yml     # or: site.yml --tags mph_recomp
scripts/install-host-launchers.sh           # refresh the host menu entry
ansible-playbook install-mph-recomp.yml -e dg_mph_revert=true   # remove
```

Launcher: `{{ dg_box_home }}/bin/mph-recomp`. It pins the RTX 5090
(PRIME/GLX-nvidia, the renderer is OpenGL), focuses DP-1, then runs the
AppImage with the ROM and the default flags. Extra args win, so
`mph-recomp --supersampling 4` overrides for a one-off.

## Boot + gamepad

- **Boot flags:** `--freebios --generated-firmware --boot direct`. Note
  `--freebios` **requires** `--boot direct` — the runner refuses otherwise.
- **Gamepad:** native SDL. The key flag is **`--mph-prime-controls on`**, which
  maps the DS stylus-aim onto the **right stick** — that's what makes this
  stylus-aim FPS actually playable on a controller. The 8BitDo is auto-detected;
  remap bindings in the AppImage's launcher (Mods page), or via the runner's
  `--mph-pad-bind-<action>` / `--mph-pad-aim-sensitivity` flags.
- **Presentation:** defaults to `--adaptive-widescreen both --supersampling 3
  --antialiasing 4` — effectively free on the RTX 5090 for a DS-resolution game.
  Tune in `group_vars/all/mph_recomp.yml` (`dg_mph_flags`).

## Updating

The AppImage is a manual download (not auto-updated). Bump `dg_mph_version` +
`dg_mph_asset_sha256` in `group_vars/all/mph_recomp.yml` and re-run — the
checksum-gated `get_url` pulls the new build.

## v0.5.0 update notes (2026-09-02)

- **v0.5.0-alpha is the newest release with a Linux AppImage** — upstream ships
  Windows-only zips from v0.6.x on. Check for Linux assets before bumping.
- The 0.5.0 runner **defaults to a headless bounded diagnostic run** (cycle
  budget + instruction trace) — `--interactive` is now required for a game
  window, and `--diagnostics off --no-coverage-manifest` must be passed or it
  writes a coverage JSON **next to the ROM on the NAS**.
- `--adaptive-widescreen` is now refused for MPH ("supported: none") and makes
  the runner exit — dropped from `dg_mph_flags`.

## Release tracking (2026-10-27)

The periodic sweep reports `v0.7.11-alpha` as a candidate, but **that release
ships only a Windows build** (`MetroidPrimeHuntersRecomp-windows-x64-v0.7.11.zip`)
— the Linux AppImage stopped after `v0.7.3-alpha`. The pin intentionally stays
at **v0.7.3-alpha** (last Linux build). Revisit only if upstream resumes Linux
artifacts; the Windows zip could run under Proton if that ever becomes worth it.

## 2026-11-01 update check

The latest v0.7.11-alpha release provides a Windows ZIP and source archive but no native Linux AppImage. Keep the existing v0.7.3-alpha Linux build until a compatible asset is released. The new release defaults to 4× internal 3D resolution and 8× SSAA on supported builds.

> **2026-12-15 release check:** the Linux AppImage pin is at **`v0.8.2`**
> (`MetroidPrimeHuntersRecomp-linux-x86_64.AppImage`). Upstream `v0.8.3`
> published only a Windows x64 zip (`MetroidPrimeHuntersRecomp-windows-x64-v0.8.3.zip`)
> with no Linux artifact, so the pin stays at `v0.8.2` (and
> `scripts/check-github-game-updates.py` filters `gaming-mph-recomp` releases on
> `linux` assets).
