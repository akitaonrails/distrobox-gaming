# Required external assets

> Tool/installer downloads (what auto-downloads vs what you must
> fetch) are inventoried in [external-installers.md](external-installers.md).
> This page covers the game-asset side: layouts and per-file detail.

Paths + filenames that the Ansible roles expect to find for mods,
texture packs, cheat DBs, and DLC PKGs. None of these are shipped with
the repo — legal distribution rules — so copy them onto your NAS /
host disk and then point the relevant `dg_*` variable at your layout
via `ansible/host_vars/localhost.yml`.

**Everything here is optional.** If the source path doesn't exist,
the deploy task either warns and moves on, or the feature stays dark
until you add the asset. Nothing hard-fails.

## How paths are resolved

The defaults in `ansible/group_vars/all/main.yml` point at this maintainer's
local layout. To remap for yours, copy `ansible/host_vars/localhost.yml.example`
to `localhost.yml` and set the root variables. Each variable below lists the
override knob it derives from.

```sh
cp ansible/host_vars/localhost.yml.example ansible/host_vars/localhost.yml
$EDITOR ansible/host_vars/localhost.yml
ansible-playbook site.yml
```

## PS1 / PS2 / PS3 / PS4 game discs (BIOS, ROMs)

**Default roots** (derived from `dg_emudeck_root`):

```
dg_rom_root         → EmuDeck/roms/{psx,ps2,ps3,...}     # .chd/.iso game discs
dg_rom_heavy_root   → EmuDeck/roms_heavy/{xbox360,ps3}  # large ISOs, PKG staging
dg_rom_rare_root    → EmuDeck/roms_rare/{ps4}           # infrequently played
dg_bios_root        → EmuDeck/Emulation/bios            # per-emulator BIOS files
```

You source and copy ROMs into these trees yourself.

## Arcade Model 3 Virtua Fighter 3

The optional [Virtua Fighter 3 Recomp](vf3-recomp.md) requires the MAME
Revision D `vf3.zip` set at `dg_vf3_rom_zip`, derived from
`dg_roms_final_root/arcade/model3`. The launcher reads the archive in place;
the role verifies its SHA-256 and never moves or modifies it. `vf3tb.zip` is
not supported by this port.

## PCSX2 texture packs — GT4 & friends

The optional [GT4 SpecII Revisited](gt4-specii-revisited.md) native Linux
Vulkan engine reads the patched Gran Turismo 4 Spec II (`SCUS-97436`) ISO at
`dg_gt4_specii_iso` under `dg_rom_heavy_root` directly in place (replacing the
retired Wine-based `moesuito/gt4-staticrecomp` setup) and symlinks the same
PCSX2 HD HUD & UI texture packs below into its `mods/` folder.

**Variable:** `dg_pcsx2_ps2_root` (default `{{ dg_external_games_root }}/ps2`).

The `pcsx2_textures` role symlinks from this root into PCSX2's
per-game texture replacements dir. Expected subdir layout:

```
$dg_pcsx2_ps2_root/
├── Gran Turismo 4 Remaster/
│   ├── Gran Turismo 4 HD HUD & UI Texture pack by Silentwarior112/
│   │   └── replacements/                    ← symlinked as hd-hud-ui
│   ├── update 2.1/
│   │   └── replacements/                    ← symlinked as hd-hud-ui-update-2.1
│   ├── HD HUD & U.I. blocky haze fix v2/
│   │   └── text files jap kor usa pal shared/  ← symlinked as blocky-haze-fix
│   ├── 06AD9CA0.pnach                       ← auto-detected .pnach patches
│   └── 44A61C8F.pnach
├── Enthusia/
│   └── SLUS-20967/
│       └── replacements/                    ← symlinked as hd-textures
└── cheats/                                   ← auto-scan for *.pnach
    └── *.pnach
```

### Downloads

| Asset | Link | What you download |
|---|---|---|
| **GT4 HD HUD & UI (Silentwarior112)** | [GTPlanet thread 417873](https://www.gtplanet.net/forum/threads/gt4-hd-hud-and-user-interface-texture-pack-for-pcsx2.417873/) | Base pack, version 2.x-era zips. Extract into `Gran Turismo 4 Remaster/` keeping the `replacements/` subdir. |
| **GT4 HD HUD update 2.1** | same thread, later post | The incremental update; extract as `Gran Turismo 4 Remaster/update 2.1/replacements/`. |
| **GT4 HD HUD blocky haze fix v2** | same thread, fix post | Extract as `Gran Turismo 4 Remaster/HD HUD & U.I. blocky haze fix v2/text files jap kor usa pal shared/`. |
| **GT4 Retexture Mod v3.0.4 (cars/tracks)** | [GTPlanet thread 408852](https://www.gtplanet.net/forum/threads/gran-turismo-4-retexture-mod-v3-0-4.408852/) | Drop into PCSX2's texture dir OR merge into the HD HUD pack — PCSX2 scans all subdirs of `textures/<SERIAL>/replacements/` for hash-named PNGs regardless of subfolder layout. |
| **Silent's GT4 mods** (cameras, triggers, deinterlace) | [Silent's blog](https://silentsblog.com/mods/gran-turismo-4/) | Already pulled from a git raw URL at deploy time — no manual download needed. |
| **Spec II (GT4 community patch, v1.04 Full)** | [TheAdmiester install guide](https://www.theadmiester.co.uk/specii/install.html) | Download `Gran Turismo 4 Spec II (1.04 Full).xdelta` + base **USA Online Public Beta** ISO (MD5 `3306538778dda2ded87ceaf52c944a98`). Patch with xdelta. Output serial `SCUS-97436`, CRC `4CE521F2`. |
| **Enthusia Professional Racing HD textures** | community-sourced | Extract into `Enthusia/SLUS-20967/replacements/`. |

See `docs/gt4-spec-ii.md` and `docs/project-forza.md` for per-mod
usage details.

## DuckStation widescreen cheats for GT2

**Variable:** `dg_libretro_cheats_dir` (default derives from
`{{ dg_external_games_root }}`). The DuckStation `seed_configs` task copies one
`.cht` file per game out of this tree.

Required file: `$dg_libretro_cheats_dir/Sony - PlayStation/Gran Turismo 2 USA (v1.2) (Duckstation).cht`

### Download

Clone the full libretro cheat DB:
```sh
git clone --depth 1 https://github.com/libretro/libretro-database.git /path/to/libretro-database
# then in host_vars/localhost.yml:
# dg_libretro_cheats_dir: /path/to/libretro-database/cht
```

The task enables the 12 widescreen-related cheats automatically; leave
the rest off. See `docs/gt2-duckstation.md` for details.

## PS3 PKG DLC/patches

**Variable:** `dg_ps3_dlc_source` (default
`{{ dg_rom_heavy_root }}/ps3-DLC`).

Layout: one subdir per title ID, each containing update PKG files.
```
$dg_ps3_dlc_source/
├── BCES01893/                        ← Gran Turismo 6 (EU)
│   └── EP9001-BCES01893_00-*.pkg   ← one per version (1.02 → 1.22)
├── BCUS98114/                        ← Gran Turismo 5 (US)
│   └── *.pkg
├── BLES00246/                        ← Metal Gear Solid 4
│   └── *.pkg
└── ...
```

The `install_dlcs` role detects patch version from the filename
(`-A<major><minor>-` pattern) and routes patches to the title-ID dir
(`/dev_hdd0/game/<TID>/`), DLC PKGs to the content-ID dir. The
`PER_GAME_MAX_VERSION` dict in `extract_ps3_dlc.py` caps GT6 at v1.05
regardless of what PKGs you have.

### Where to get PKGs

- Official updates (through 2018 when PSN GT6 servers closed): use
  `nopaystation.com` / community archives. The repo's
  `install_dlcs/files/check_ps3_updates.py` can list the expected PKG
  filenames per serial from `ps3.aldostools.org`.
- Paid DLC requires RAP files — `extract_ps3_dlc.py` only handles
  unencrypted/free PKGs (type 0x0001 without RAP dependency).

## Switch ROMs, updates, DLCs, mods, and cheats (Eden)

**Variables:**
- `dg_switch_roms_source` (default `{{ dg_rom_heavy_root }}/switch`)
- `dg_switch_updates_source` (default `{{ dg_rom_heavy_root }}/switch_updates`)
- `dg_switch_cheats_source` (default `{{ dg_rom_heavy_root }}/switch_cheats`)

**Base game directory & flat symlink view (`seed_configs`):**
- `seed_configs` builds a flat directory of `.nsp`/`.xci` symlinks at
  `dg_eden_roms_dir` (`{{ dg_box_home }}/roms/switch`), skipping any subdirectory
  marked with `noload.txt` (such as unpacked `romfs/`/`exefs/` dumps or ES-DE
  `media/` trees that otherwise stall Eden's recursive directory scan) and
  deduplicating identical copies.
- `seed_configs` configures Eden's `qt-config.ini` (`[Data%20Storage]` and `[UI]`
  `Paths\gamedirs`) with `SDMC`, `UserNAND`, `SysNAND`, and `dg_eden_roms_dir`
  (`deep_scan=false`, `UIGameList\show_add_ons=true`) while preserving all
  user graphics, audio, and controller settings.

**Updates, DLCs, and LayeredFS mods (`install_dlcs` / `install_switch_updates.py`):**
- Drop update (`0x81`) and DLC (`0x82`) packages under `dg_switch_updates_source`
  as `.nsp`, `.nsz` (`.ncz` zstd + AES-CTR re-encryption with SHA-256
  verification), or `.rar` (single and multi-part `.rar`+`.r00`).
- `install_switch_updates.py` decrypts `.cnmt.nca` metadata using `prod.keys` +
  `title.keys` in `dg_eden_keys_dir`, installs strictly the highest `uint32`
  CNMT version per Title ID into `dg_eden_nand_registered`, and prunes any
  superseded older `.cnmt.nca`s and orphaned `.nca`s so Eden always loads the
  latest patch.
- Atmosphere LayeredFS trees (`**/atmosphere/{contents,titles}/<16-hex-tid>/`)
  placed under `dg_switch_updates_source` are symlinked automatically into
  `dg_eden_load_dir/<TID>/<mod>/`.

**Cheats (`switch_cheats`):**
- Per-title cheat folders (`<16-hex-tid>/cheats/*.txt`) under
  `dg_switch_cheats_source` are symlinked into `dg_eden_load_dir/<TID>/cheats/`.

## Xbox 360 / Forza assets

**Variable:** `dg_rom_heavy_root` + its `xbox360/` subdir.

```
$dg_rom_heavy_root/xbox360/
├── FM2 (Project Forza Plus Modded)/   ← extracted from ISO, PFP patch applied
├── FM3 (Project Forza Plus Modded)/
├── FM4 (Project Forza Plus Modded)/
├── Forza Horizon*.iso
└── <regular ISOs for other 360 titles>
```

Xenia Manager auto-indexes `xbox360/`. See `docs/project-forza.md` for
the PFP install flow — downloads are from the PFP author's Google
Drive links (listed at the end of that doc).

## Xbox (original) game assets

RalliSport Challenge 2 Recompiled uses the owned Xbox ISO at `dg_rsc2_iso`
(`dg_rom_heavy_root/xbox/` by default). The optional `install_rsc2` role
extracts the game files into `dg_rsc2_game_dir` under `dg_roms_final_root/xbox/`
and checks the NTSC `default.xbe` hash before linking that directory into its
native Linux release. See [RSC2 setup](rsc2.md).

## Genesis game assets

Mickey & Donald Collection needs three Genesis ROMs with the exact Castle of
Illusion, QuackShot Rev 0, and World of Illusion checksums in
`dg_mdc_roms`. The defaults source two from `dg_rom_root/genesis/` and QuackShot
from `dg_roms_final_root/genesis/`; the EmuDeck QuackShot Rev 1 dump is not
compatible. The role links the ROMs and leaves the originals untouched. See
[collection setup](mickey-donald-collection.md).

## N64 007 game asset

I Could Have Given You The World requires the USA revision 0 dump of
`007 - The World Is Not Enough`. The tested byte-swapped source is
`dg_twine_rom_source` under `dg_rom_mid_root/n64/`. `install_twine` verifies
its SHA-256, writes a normalized big-endian copy beside the installed
AppImage, and verifies that copy against upstream's exact required SHA-256.
The original dump stays untouched. See [007 setup](twine-007.md).

## Xbox (original) BIOS

**Variables:** `dg_xemu_bootrom_source`, `dg_xemu_flashrom_source`,
`dg_xemu_hdd_source` (all under `{{ dg_bios_root }}/`).

Files:
- `mcpx_1.0.bin` — MCPX boot ROM
- `Complex_4627.bin` — flashrom (modded BIOS)
- `xbox_hdd.qcow2` — pre-populated HDD image

Source separately — these are not redistributable.

## shadPS4 (Driveclub)

See `docs/driveclub-shadps4.md` for the full flow. The game lives
under `dg_ps4_rom_root/CUSA00003/` by default.

## Code Veronica X HD recomp

The Windows port needs the US PSN **NPUB30467** base game with `APP_VER=01.00`
as a folder containing `PARAM.SFO` and `USRDIR/EBOOT.BIN`. The optional role
extracts the owner-provided base PKG from `dg_cv_pkg` if `dg_cv_game_dir` is
absent. A matching owner-provided `.rap` license is required at
`dg_cv_rap_file`; the separate crack PKG is not a license and is not used.
See [the installation page](code-veronica-recomp.md).

## Troubleshooting

If an Ansible task logs `WARNING: missing texture source for ...` or
`WARNING: PS3 DLC source not found: ...` etc., the source path
doesn't exist. Either:

1. Point the variable at your actual path in `host_vars/localhost.yml`, OR
2. Leave it — the role skips that asset and moves on, nothing else
   breaks.
