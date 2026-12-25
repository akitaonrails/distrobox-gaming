# ROM romhack patches (`install_rom_patches`)

Data-driven patcher for GBA/console/handheld romhacks distributed as **IPS**,
**BPS**, or **xdelta** (`.xdelta`) patches. Each entry hard-patches a
hash-verified base ROM/ISO and writes a finished ROM (or deterministic CISO v1
`.cso`) into a library the emulators already scan (EmuDeck `roms/`,
`roms_mid/…`), so it plays with nothing to load at runtime. Entries can also
fetch a SHA-256-pinned remote patch (`patch_url` + `patch_sha256`) or install a
**pre-patched ROM** instead (`prepatched_src`, hash-verified copy; with
`backup: true` an entry can replace a library ROM in place, keeping the previous
file as `<name>.bak` and restoring it on revert).

The applier asserts the **base** SHA-1 before touching a byte and the **output**
SHA-1 after, so a wrong-region/revision base or a corrupt patch fails loudly
instead of producing a broken ROM. It is chosen by the patch extension:
`files/apply_ips.py` for IPS; `files/apply_bps.py` for BPS (which additionally
verifies the format's built-in source/target/patch CRC32s). The role is
idempotent: a patch runs only when its output is missing or not the expected
build.

**Small patches** live committed in `roles/install_rom_patches/files/`. A
**large** patch (a multi-MB BPS is effectively the whole hacked ROM) is instead
**NAS-staged** and referenced by an absolute `patch_src` on the entry, so it
never bloats the repo — `out_sha1` plus the BPS's own CRC32 still guarantee a
correct result.

> This role writes each hack to a **separate** hardpatched ROM and leaves the
> base untouched. For the manual/one-off flow — xdelta hacks, in-place swaps
> that reuse the original's ES-DE entry and artwork, recovering a pristine base
> from NAS snapshots, and save-compatibility caveats — see
> [rom-hack-patching.md](rom-hack-patching.md).

## Current patches (`dg_rom_patches`)

| Hack | Base ROM (SHA-1) | Output |
| --- | --- | --- |
| **Donkey Kong Country (GBA) SNES colour restoration** — marc_max v1.1, re-palettes the washed-out GBA port toward the SNES original (in-game palettes only; minigame/map screens untouched). | `Donkey Kong Country (Europe) (En,Fr,De,Es,It).gba` — `8995f0be…`. **EU only**; the USA dump doesn't match. | `…(SNES Restoration).gba` (`005b5571…`) |
| **Final Fight ONE: Arcade Edition v3.0 (USA)** — restores the arcade roster/moves over the GBA port. | `Final Fight One (USA).gba` — No-Intro `17918e12…` (CRC `052c9997`). | `Final Fight One - Arcade Edition (USA) [v3.0].gba` (`e189ae8a…`) |
| **F-Zero: Vintage Velocity I (EN v2.1)** — remakes the 15 SNES courses in the Maximum Velocity engine. | `F-Zero - Maximum Velocity (USA, Europe).gba` — `8a08e29e…` (CRC `bd5e9798`). | `F-Zero - Vintage Velocity I (v2.1).gba` (`40aab9df…`, expands to 8 MiB) |
| **F-Zero: Vintage Velocity Ace (EN v3.0)** — F-Zero 99 course layouts + larger Mute City tracks. | same Maximum Velocity base (`8a08e29e…`). | `F-Zero - Vintage Velocity Ace (v3.0).gba` (`962f357d…`, expands to 8 MiB) |
| **Super Metroid Redux (v1.5)** — large overhaul (map system, Project Base features, bugfixes). Main IPS only; the zip's optional add-on patches are not applied. | headerless No-Intro `Super Metroid (Japan, USA) (En,Ja).sfc` — `da957f0d…` (CRC `d63ed5f8`). | `Super Metroid Redux.sfc` (`0f4133f2…`, matches the author's prebuilt Redux ROM) |
| **Return to Yoshi's Island — Demo 2 (Kaze Emanuar, N64)** — a **BPS** patch (NAS-staged `patch_src`), output into `roms_mid/n64` alongside the stock Mario ROMs. **HEAVY hack — emulator-picky** (see below). | `Super Mario 64 (USA) [!]` `.z64` — `9bef1128…` (read from the SM64 decomp-port baserom, the only verified copy on the box; never modified). | `Return to Yoshi's Island (Demo 2 v1.06).z64` (`4e91e237…`) |
| **F-Zero Community Grand Prix P1/P2/P3 (CGP)** — 55 tracks (the 15 main, both BS leagues, 30 new), improved CPU, free boosting from lap 2, LEGEND difficulty. Three packs differing only in vehicle roster (see the group_vars comment); all three coexist. **MSU-1 audio** — see below. | headerless No-Intro `F-Zero (USA).sfc` — `d3efd32b…` (CRC `aa0e31de`), from `roms/snes/originals/` (the 1 MiB `roms/snes/F-Zero (USA).sfc` is a different dump — don't use it). | `F-Zero Community Grand Prix P1 (CGP).sfc` (`be5fc510…`), `…P2…` (`bf288290…`), `…P3…` (`b4dc5f38…`), each 2.5 MiB |
| **Sonic the Hedgehog Vol.2 v1.7b (Terwilf, NES)** — turns Somari into a full Sonic 1 port: redesigned levels, fixed physics + spin dash, new soundtrack (EPSM expansion audio on Mesen2, classic OST otherwise), Super Sonic with all 7 emeralds, level select on Select, Konami-code secret menu. **Pre-patched ROM installed in place** (`prepatched_src`, no base check): the hack expects the "Somari (Sonic Retro Version)" dump (CRC `51589DAF`) but the box's Somari.nes is a different dump (CRC `bc879cab`). Original kept as `Somari.nes.bak`; revert restores it. | n/a — prebuilt ROM (NAS-staged `ROMS_FINAL/nes/romhack-patches/Sonic Vol 2 (v1.7b).nes`) | `nes/Somari.nes` **replaced in place** (`2b8ad733…`, 768 KiB) |
| **Castlevania: The Holy Relics (Optomon, NES, 2017)** — complete CV1 overhaul: all-new stages, graphics, music, sub-weapons and relics. Patches the **PRG1 (Rev 1)** ROM per the author. Installed **alongside** the untouched original (second ES-DE entry). User's zip in `ROMS_FINAL/PC/mods/romhacks/`; patch NAS-staged in `ROMS_FINAL/nes/romhack-patches/`. | `nes/Castlevania (USA) (Rev 1).nes` — `2d1dcd85…` | `nes/Castlevania (USA) (Rev 1) - The Holy Relics.nes` (`7ac40468…`) |
| **Fantasia Gameplay Hack v0.1 (tryphon, Genesis, RHDN #8579)** — removes turnaround, jump-prep and landing lag animations so Mickey keeps momentum, lightens swimming physics, shrinks Mickey's hurtbox when attacking, and adds built-in cheats (`A+B+C+Start` on title = invulnerability; while paused: `A+B+C+Right` = next scene, `A+B+C+Up` = next stage). Committed in `roles/install_rom_patches/files/fantasia_gameplay_hack_v0.1.ips` (zip archived in `ROMS_FINAL/PC/mods/romhacks/fantasia-0.1.zip` and `ROMS_FINAL/genesis/romhack-patches/`) and registered in ES-DE's cached `genesis` gamelist so `LoadGamelistOnly` picks it up immediately. | `ROMS_FINAL/genesis/Fantasia.gen` (World Rev 00 `GM MK-1021 -00`, CRC `34e04627`) — `e1d84357…` | `genesis/Fantasia (World) (Gameplay Hack v0.1).md` (`2316aba8…`, expands 512 → 640 KiB) |
| **Gran Turismo PSP Career v1.2 (Memetrix, PSP)** — upgrades our earlier Career v1.0.0 install in place (`Gran Turismo.cso.bak` kept; vanilla disc preserved at `roms_mid/psp/originals/Gran Turismo.cso`). Full 289-event GT4-style career across 9 halls, 74 championships, 18 segmented endurance races, 46 added cars (14 new in v1.2 incl. McLaren F1, F40, 330 P4, Ford Mark IV, Miura, Murciélago SV, LFA, SLS AMG, Zonda R, Red Bull X1, FT-86, Vector W8/M12 LM, Dacia Lodgy), 5 restored cut tracks in Career/Single Race/Time Trial, up to 8-car grids (PPSSPP `PSPModel = 1`), 5-tab `R`-button tuning menu (gear ratios, LSD, brake balance, suspension, factory repaints), HUD editor, right-stick analog pedals, and Chase View presets. Career saves (`UCUS98632-CAREER`) carry over; stock save (`UCUS98632-GAMEDAT`) seeds starting garage & credits. | `ROMS_FINAL/psp/Gran Turismo (USA) (En,Fr,Es).iso` (USA UMD v1.00, CRC `9613AC93`) — `37b7ccb3…` | `roms_mid/psp/Gran Turismo.cso` **replaced in place** (`0882d124…`; intermediate ISO SHA-256 `defe5669…`, CRC `5C3DC3FA`) |
| **Donkey Kong DX v1.0 (kensuyjin33, Jorge2D, toruzz & marc_max, GBC)** — full Game Boy Color colorization remaster of 1994 Game Boy *Donkey Kong* ('94) across all 100 levels with slowdowns removed and RetroAchievements support (#692). Expands the 512 KiB World Rev 1 GB ROM to a 1 MiB CGB ROM (`CRC32 f6d88ee0`), installed in `roms/gbc/` under the same basename so RetroArch Gambatte reuses the existing `.srm` save (monochrome GB original removed from `roms/gb/` and preserved in `ROMS_FINAL/gb/`; `Donkey Kong Country` in `roms/gbc/` is untouched). Committed in `roles/install_rom_patches/files/donkey_kong_dx_world_rev1_v1.bps` (zip archived in `ROMS_FINAL/PC/mods/romhacks/donkey_kong_dx_v1.zip` and `ROMS_FINAL/gbc/romhack-patches/`) and registered in ES-DE's `gbc` gamelist as *Donkey Kong DX* with official cover art. | `ROMS_FINAL/gb/Donkey Kong (World) (Rev 1) (SGB Enhanced).gb` (World Rev 1, CRC `f777a5d8`) — `397ad2ff…` | `gbc/Donkey Kong (World) (Rev 1) (SGB Enhanced).gbc` (`bc5b9769…`, 1 MiB) |

### F-Zero CGP — MSU-1 audio sidecars

The CGP packs ship MSU-1 CD-audio (61 `.pcm` tracks + a `.msu` marker per pack,
~1.1 GB each; zips + extracted folders archived at
`ROMS_FINAL/snes/romhack-patches/F-Zero CGP P*/`). MSU-1 emulators find audio
**by ROM basename**, so the entries set `msu_src` + `msu_prefix` and the role
**hardlinks** every sidecar next to the patched ROM, renamed from the pack
prefix (`F-Zero CGP P1-7.pcm`) to the ROM basename
(`F-Zero Community Grand Prix P1 (CGP)-7.pcm`). Hardlinks cost no extra space
(same NAS filesystem) and survive either path being moved/deleted. Verified
2026-09-22: RetroArch Snes9x reports `ROM+RAM+BAT+MSU-1` on the P1 ROM (music
needs an MSU-1 core — bsnes/Snes9x; on other cores the game plays silent).
Reverting (`dg_rom_patches_revert=true`) removes the sidecars too.

The archives also ship JP/Europe patch variants; only the International (EN/US)
patches are committed, matching the box's dumps. The two F-Zero hacks are kept as
separate ROMs alongside the untouched `F-Zero - Maximum Velocity` original, so
all three coexist in the library.

### Return to Yoshi's Island — emulator caveat

This is a **very heavy Kaze Emanuar hack** with custom rendering. Per the
author, **Mupen64Plus-Next won't boot it**; **ParaLLEl** only "kind of works,
NEWEST version only, with parallel RDP + parallel CPU core". On the box's
RetroArch **ParaLLEl-N64** core (Vulkan parallel-RDP + LLE ParaLLEl-RSP — the
seeded default for heavy SM64 hacks) it boots and the game logic runs, **but the
3-D world renders black**: RetroArch's bundled parallel-rdp is older than the
"newest only" the hack requires.

**Solved** by the **standalone Parallel Launcher** (`install_parallel_launcher`,
see [parallel-launcher.md](parallel-launcher.md)) — its own newer RetroArch
AppImage + the newest ParaLLEl core render RTYI Demo 2 correctly on the RTX. In
ES-DE, pick the **"Parallel Launcher (standalone)"** alt-emulator for this game
(not Mupen or the RetroArch ParaLLEl core).

## Install / revert

```sh
cd ansible
ansible-playbook install-rom-patches.yml            # or: site.yml --tags rom_patches
ansible-playbook install-rom-patches.yml -e dg_rom_patches_revert=true   # remove patched ROMs
```

Reverting deletes only the patched outputs; base/original dumps on the NAS are
untouched. After a run, rescan the GBA gamelist in ES-DE to pick up new entries.

## Adding a hack

1. Drop the patch into `roles/install_rom_patches/files/` (IPS **or** BPS; give
   it a clear name). If it is large (multi-MB BPS), stage it on the NAS instead
   and point `patch_src` at it.
2. Append an entry to `dg_rom_patches` in `group_vars/all/rom_patches.yml`:
   `name`, `base` (path), `base_sha1`, `ips` (filename — its extension picks the
   IPS vs BPS applier), optional `patch_src` (absolute path for a NAS-staged
   patch), `out` (path), `out_sha1`. Get `out_sha1` by applying the patch once
   and hashing the result.
3. **MSU-1 hacks (SNES CD-audio packs):** also set `msu_src` (directory with
   the extracted pack) and `msu_prefix` (the pack's original file prefix). The
   role hardlinks every `<prefix>.msu` / `<prefix>-*.pcm` beside the patched
   ROM, renamed to the ROM's basename — MSU-1 pairs audio by filename, so if
   you rename `out`, the sidecars follow automatically.
4. Run the playbook. The base and output are both hash-checked.
