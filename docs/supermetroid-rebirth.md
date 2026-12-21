# Super Metroid: Rebirth

[MrJackSpade/SuperMetroidDecomp](https://github.com/MrJackSpade/SuperMetroidDecomp)
is Super Metroid **rebuilt new in Godot** from the decompilation — not an
emulator and not a straight port, but the whole game rewritten the way a Godot
developer would build it today, matching the cartridge frame-for-frame (checked
against recorded 100% playthroughs). It adds widescreen, dynamic lighting,
in-depth 3D effects, shader filters, VARIA quality-of-life options and a full
options menu. Native Linux x86_64, **no Wine**.

Installed by the opt-in role `install_supermetroid_rebirth` (tag
`supermetroid_rebirth` / `smr`). Variables live in
`ansible/group_vars/all/supermetroid_rebirth.yml`.

```sh
cd ansible
ansible-playbook install-supermetroid-rebirth.yml
# revert (keeps your ROM):
ansible-playbook install-supermetroid-rebirth.yml -e dg_smr_revert=true
```

## What you supply

Your own **Super Metroid (Japan, USA) NTSC v1.0** ROM (`.sfc`/`.smc`),
unheadered or with a 512-byte copier header. **PAL images, other revisions and
patched ROMs are rejected** by the extractor. The role defaults to
`{{ dg_emudeck_root }}/roms/snes/Super Metroid (Japan, USA) (En,Ja).sfc`;
override `dg_smr_rom` in `host_vars/localhost.yml` if yours is elsewhere. The
ROM is only read — never modified.

## How it installs

The release ships **nothing of the game**: its assets are made from your ROM.
The role:

1. Stages the pinned `SuperMetroid-Rebirth-v2.1.0-linux-x86_64.tar.gz` in
   `ROMS_FINAL/PC/releases/` (SHA256-pinned in
   `ansible/group_vars/all/supermetroid_rebirth.yml`) and extracts it flat into
   `{{ dg_box_home }}/tools/super-metroid-rebirth/game/`
   (`SuperMetroidRebirth.x86_64`, the `SuperMetroidRebirthAssets` extractor, and
   the `data_Engine_linuxbsd_x86_64/` runtime).
2. Seeds `userdata/options.json` with **4K fullscreen**
   (`DisplaySettings:FullScreen="true"`, `DisplaySettings:Resolution="2160"`).
   Widescreen (`16X9`), dynamic lights and the in-depth 3D effects are already
   the game's defaults; `force: false` keeps any later in-game changes.
3. **Builds the assets from your ROM on-box** by running the bundled
   `SuperMetroidRebirthAssets <rom> <assets folder>` CLI directly, keeping the
   ROM as `assets.source` and stamping `assets.made` with the extractor's exact
   version string. This is gated by a `.dg-prepared-<version>` marker, so it
   runs once per release. First launch then boots straight into the game with
   **no desktop-portal ROM picker**.

### Why the extractor CLI, not the game's `--prepare`

The game also exposes a headless `--prepare --source=<rom>` flag, but that Godot
process **reliably hangs on exit** after the (synchronous) build completes — the
assets end up correct, but the process never terminates, which would wedge the
Ansible task. The bundled `SuperMetroidRebirthAssets` is the same extractor the
game shells out to; run directly it validates the ROM (non-zero exit = rejected)
and exits cleanly. The one wrinkle: it aborts ("the game that asked for the
assets went away") the instant its **stdin** hits EOF — which it does under a
non-interactive runner — because the game normally keeps that pipe open. The
role does the same, holding stdin open with a backgrounded `sleep` feeding a
fifo on fd 3, killed once the build returns.

## Graphics & controls

- **Graphics maxed from the role:** 4K fullscreen, 16:9 widescreen, dynamic
  lighting + 3D-in-depth all on. Runs on the RTX via Godot's OpenGL
  Compatibility renderer (the project's Linux default; the Options menu also
  offers Vulkan if you want to try it). The launcher pins the NVIDIA GPU and
  opens on the main landscape 4K monitor (`DP-1`).
- **Gamepad:** native Godot input — the 8BitDo works out of the box. First
  launch writes default pad bindings (jump/attack/run/item-select/angle, Modern
  control style); rebind or switch to Classic/GBA controls on the Options page.

## Player files & saves

All player files (saves, options, mods) are pinned beside the game via
`RECOMPLAUNCHER_DATA={{ dg_box_home }}/tools/super-metroid-rebirth/game/userdata`,
instead of Godot's generic `app_userdata/Engine`. That folder
(`tools/super-metroid-rebirth/game/userdata`) is registered in `dg_save_sets`
(`super-metroid-rebirth`) for NAS backup/restore.

## Updating

Part of "update the box". `scripts/check-github-game-updates.py` reports when
the upstream release moves past `dg_smr_version`; bump the version + asset
`dg_smr_asset_sha256` and re-run. The new tarball re-extracts the binaries, and
the version-stamped `.dg-prepared-<version>` marker forces a one-time rebuild of
the assets from the kept `assets.source` (no ROM re-pick needed).
