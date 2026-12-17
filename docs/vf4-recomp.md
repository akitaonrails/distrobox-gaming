# Virtua Fighter 4 Recomp

`install_vf4_recomp` installs [mr-finster/vf4-recomp](https://github.com/mr-finster/vf4-recomp),
a native PC recompilation of SEGA's NAOMI 2 **Virtua Fighter 4** (2001–2004). The
game's SH-4 program is statically recompiled to native code at startup; the rest
of the NAOMI 2 board (Elan geometry, the PowerVR2 renderer, the ARM7 + AICA sound
board, the GD-ROM / cartridge boards) is reimplemented. It covers **all five
arcade versions** — VF4 (cart and GD-ROM), Evolution (cart and GD-ROM) and Final
Tuned — and **Game → Version** switches between the ones you own.

It is the same family as our VF1 and VF3 recomps (prebuilt Steam Runtime "deck"
tarball, bundled SDL3, Vulkan 3D on the RTX, no source build, no Wine). It
**replaces** the retired `install_vf4ft_recomp`, which built only Final Tuned
from source on-box (djanice1980). The release is pinned by SHA-256 in
`group_vars/all/vf4_recomp.yml` (`v1.0.0-rc6`); bump `dg_vf4_release_tag` + `dg_vf4_asset_sha256`
together to upgrade (saves in `data/` survive, the release extracts over the top).

## ROMs (bring your own)

You supply your own MAME NAOMI 2 sets. **Every version also needs the NAOMI 2
BIOS `naomi2.zip` beside it**, and a GD-ROM version needs its `.chd`:

| Version | Files |
| --- | --- |
| Virtua Fighter 4 | `vf4cart.zip` |
| Virtua Fighter 4 (GD-ROM) | `vf4.zip` + `gds-0012c.chd` |
| Virtua Fighter 4 Evolution | `vf4evoct.zip` |
| Virtua Fighter 4 Evolution (GD-ROM) | `vf4evo.zip` + `gds-0024c.chd` |
| Virtua Fighter 4 Final Tuned | `vf4tuned.zip` + `gds-0036f.chd` |

The game sets live on the NAS at `EmuDeck/roms_rare/naomi2` (`dg_vf4_set_dir`);
the **`naomi2.zip` BIOS** comes from EmuDeck's standard BIOS tree,
`EmuDeck/Emulation/bios/naomi2/naomi2.zip` (`dg_vf4_bios_source`). The role
symlinks whichever game-set files it finds, plus the BIOS, into the gamedir's
`roms/` (never copying to the NVMe, never writing to the shared dirs), then
requires the BIOS **plus at least one game set**. The owned sets here are Final
Tuned (`vf4tuned.zip` + `vf4tuned/gds-0036f.chd`) and Evolution cart
(`vf4evoct.zip`). The port verifies ROMs per-file (name/size/CRC), not by
whole-zip md5, so any correct MAME set works regardless of its packaging.

## Install

From `ansible/`:

```sh
ansible-playbook install-vf4-recomp.yml                 # install / update
ansible-playbook site.yml --tags vf4_recomp             # same via site.yml
ansible-playbook install-vf4-recomp.yml -e dg_vf4_revert=true   # retire (saves kept)
```

Override `dg_vf4_set_dir` in `host_vars/localhost.yml` if your sets live
elsewhere. The role stages the pinned tarball in `ROMS_FINAL/PC/releases/`,
extracts the `VirtuaFighter4/` folder into `tools/vf4-recomp/`, verifies the
binary links inside the box, symlinks the sets, seeds a maxed display config
once, and renders the launcher + desktop entry.

## Graphics and controls

The launcher (`~/bin/vf4` in the box, `gaming-vf4.desktop` on the host) focuses
DP-1, pins the NVIDIA ICD so the Vulkan 3D runs on the RTX (not the iGPU), and
runs the game from its folder. A maxed baseline is seeded once into
`settings.ini` (scale 6, 16:9, fullscreen, Auto/Vulkan renderer, antialiasing,
smooth motion up to 120 fps); the game owns the file after the first launch, so
later in-game **Display** changes stick. Gamepads work natively through the
bundled SDL3 (8BitDo); remap in the in-game menu (Esc, or View/Back on a pad).

> **First-run verification (rc1):** the seeded `settings.ini` keys mirror the VF3
> Recomp schema and the save path is assumed portable (`data/` in the folder).
> On the first real launch, confirm the display settings applied and that saves
> land in `tools/vf4-recomp/VirtuaFighter4/data` (registered for backup as
> `vf4-recomp` in `dg_save_sets`); adjust if this rc differs.

## Saves

VF4 Recomp keeps settings, saves, looks (Customize cards) and progress in its own
folder in portable mode. `tools/vf4-recomp/VirtuaFighter4/data` is registered for
backup as `vf4-recomp` in `dg_save_sets`. The MAME sets are NAS symlinks and are
not backed up. `revert_guard` preserves the registered save path on revert.
