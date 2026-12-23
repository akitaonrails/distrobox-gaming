# Gran Turismo money cheats (all installed titles)

Money cheats for every Gran Turismo in the library, deployed Ansible-managed
and **on by default** (user request, 2026-09-29). All of them are
continuous/pinned writes: credits stay at the cap, purchases never drain.

| Game | Platform | Mechanism | Amount |
|---|---|---|---|
| GT1 (SCUS-94194, v1.1 Greatest Hits) | DuckStation | native `.cht` + game-ini enable | 1,000,000,000 Cr |
| GT1 Enhanced (`akitaonrails/GT-Enhanced` `0.9.3+16ab866`, SCUS-94194) | GE-Proton (`install_gt_enhanced`) | compiled `[game] credits_floor=99999999` hook in `autosave_tick()` + `card1.mcd` top-up | pinned floor at 99,999,999 Cr |
| GT2 Simulation v1.2 (SCUS-94488) | DuckStation | native `.cht` + game-ini enable | pinned at 354,615,039 Cr |
| GT2 PC Port (`UGT2R` `0.5.1`, SCUS-94488 v1.0) | Native Linux (`install_gt2_pc`) | `--save-edit 'credits=99999999'` (`Insert` hotkey) + `slot*.gt2s` top-up + `mods/economy-boost` (`10×` prizes, `90%` off cars & parts) | 99,999,999 Cr + 10× prizes / 90% off |
| GT3 A-spec (PBPX-95503/8AA991B0) | PCSX2 | NAS pnach cheat + `[Cheats] Enable` | pinned at ~1e12 Cr |
| GT3 PC Enhanced (`1.0.4`, NTSC-U) | Wine + DXVK (`install_gt3_pc_enhanced`) | `gt3pc.ini` `StartingCreditsCustom=100000000` + `FillMoney=1` + SQLite `paramdb_us`/`product` (`10×` prizes, `90%` off cars & parts, `1 Cr` oil/wash/wheels) | 100,000,000 Cr + 10× prizes / 90% off |
| GT4 Spec II (SCUS-97436/4CE521F2) | PCSX2 | repo pnach `SCUS-97436_4CE521F2-money.pnach` + `[Cheats] Enable` | pinned at 99,999,999 Cr |
| GT4 SpecII Revisited (`1.1.0`, SCUS-97436) | Native Linux (`install_gt4_specii`) | reversible 5-site ELF patch to `GameNatives::make_game` credit bindings in `bin/gt4r` (`gt4r.orig.bak` preserved) | locked at 99,999,999 Cr |
| GT5 (BCUS98114, 2.11 + Master Mod) | RPCS3 | one-shot save edit (see below) + Master Mod free-car shortcuts | cash + cash_limit set to 99,999,999 |
| GT5 Recomp (`0.1.242`, BCUS98114 2.11 + Master Mod) | Native Linux (`install_gt5_recomp`) | `GT5/mods/economy-boost/mod.json` (`10×` prizes, `90%` off cars) + `GT5.0` save top-up + Master Mod free-car shortcuts | 99,999,999 Cr + 10× prizes / 90% off |
| GT6 (BCUS98296) | RPCS3 | nothing applied — no save exists yet | — |
| GT6 Recompiled (`Project Grand Tourer Advanced`, BCES01893 1.22) | GE-Proton (`install_gt6_recomp`) | built-in `F2` trainer `CreditsLock: true`, `CreditsLockValue: 50000000` in `GT6Menu.settings.json` | locked at 50,000,000 Cr (1.22 cap) |
| GT Sport (`RyGT` `gt-sport-2026-10-22`, CUSA03220 1.69) | Wine (`install_rygt`) | reversible `"product\0"` → `"debug\0\0\0"` patch in `GTSport.exe` & `convert/eboot.elf` enabling PDI's native 1.69 Debug Menu | on-demand credits / cars / unlocks in Debug Menu |

## Native Ports & Static Recompilations (GT1, GT2, GT3, GT4, GT5, GT6, GT Sport)

Every native port and static recompilation has a role-level toggle
(`dg_*_money_cheat` or `dg_rygt_debug_menu`, defaulting to `true`) that applies
idempotently and can be reverted cleanly (`*.orig.bak` / mod removal):

- **GT1 Enhanced (`install_gt_enhanced`, `dg_gte_money_cheat`):**
  1. Wires `[game] credits_floor` into the settled `GTMENU` branch of
     `autosave_tick()` in `runtime/autosave.cpp` when cross-compiling
     `gtrecomp.exe` from `akitaonrails/GT-Enhanced`, and sets
     `credits_floor=99999999` (`0` when disabled) in `data/gtrecomp.ini`,
     clamping Simulation Mode credits (`0x8009B8F4`) to at least
     **`99,999,999 Cr`** on new/loaded games and immediately refilling after
     any dealer, tune-shop, or car-wash purchase.
  2. Tops up any existing `BASCUS-94194GT` save on `data/saves/card1.mcd`
     (offset `+4` + GT1 CRC/sum checksum, preserving `card1.mcd.pre-cheat.bak`).
- **GT2 PC Port (`install_gt2_pc`, `dg_gt2_money_cheat`):**
  1. Passes `--save-edit 'credits=99999999'` to `UGT2R-x86_64.AppImage` so
     pressing **`Insert`** in-game immediately refills credits to `99,999,999 Cr`,
     and tops up existing `.local/share/gt2-pc/saves/slot*.gt2s` (`META` + `PROG`
     chunks with CRC-32 recalculation) to `99,999,999 Cr`.
  2. Generates `mods/economy-boost/carparam/{usa_gtmode_race.dat,usa_gtmode_data.dat}`
     (enabled in `mods/load-order.txt`), scaling all 248 event prize slots by
     `10×` (capped at `65,535 × 100 Cr`), all 618 dealer car prices by `÷10`,
     and all 21 tuning-part `GTDT` tables by `÷10`.
- **GT3 PC Enhanced (`install_gt3_pc_enhanced`, `dg_gt3pc_money_cheat`):**
  1. Sets `[Game] StartingCredits=custom`, `StartingCreditsCustom=100000000`, and
     `[Debug] FillMoney=1` in `gt3pc.ini`.
  2. Preserves `*.orig.bak` backups of `paramdb_us.sqlite3`, `paramdb.sqlite3`,
     and `product.sqlite3`, then sets `services.initial = 100000000`, `1 Cr`
     oil change / car wash / wheels, `10×` `EVENT.Prize1..Prize6`, and `÷10`
     (`90%` off) across `CAR.Price` and every tuning-part `Price` column.
- **GT4 SpecII Revisited (`install_gt4_specii`, `dg_gt4_specii_money_cheat`):**
  Reversibly patches the 5 unique `GameNatives::make_game()` credit bindings in
  `bin/gt4r` (`money` getter, `money` setter, `incMoney`, `setMoneyZero`, and
  `isEnoughMoney`, preserving `bin/gt4r.orig.bak`), locking displayed, checked,
  and saved credits at **`99,999,999 Cr`** with zero background trainer processes.
- **GT5 Recomp (`install_gt5_recomp`, `dg_gt5_recomp_money_cheat`):**
  Deploys `GT5/mods/economy-boost/mod.json` (`GT5_MOD_ECONOMY_BOOST=1`: `10×`
  event prizes + `90%` cheaper dealer cars via `v0.1.242`'s `BCUS98114` `2.11`
  hooks), tops up `GT5.0` saves (`user_profile/cash` + `config/cash_limit`) to
  `99,999,999 Cr` (Master Mod) or `20,000,000 Cr` (vanilla), and retains Master
  Mod's `START` / `TRIANGLE` free-car shortcuts.
- **GT6 Recompiled (`install_gt6_recomp`, `dg_gt6_recomp_money_cheat`):**
  Seeds `"CreditsLock": true` and `"CreditsLockValue": 50000000` (GT6 1.22's
  50M Cr ceiling) in `GT6Menu.settings.json` once via `.dg-gt6-credits-seeded`
  so the user can still toggle it live in the **F2** overlay menu.
- **GT Sport (`install_rygt`, `dg_rygt_debug_menu`):**
  Reversibly patches Polyphony Digital's mode string `"product\0"` →
  `"debug\0\0\0"` (surrounded by verified 16-byte NUL guards, preserving
  `*.orig.bak`) at `0x02B82AF0` in `GTSport.exe` and `0x02AB2AF0` in
  `convert/eboot.elf`, exposing GT Sport 1.69's built-in Debug Menu options for
  adding credits, cars, and unlocks.

## DuckStation (GT1, GT2)

Two-part mechanism, both in `dg_duckstation_cheats` (emulators.yml) and
`seed_configs/tasks/duckstation.yml`:

1. `content` + `tag` deploys a DuckStation-native-format cheat file to
   `cheats/<serial>_<tag>.cht` (the loader glob-matches `<serial>*.cht`).
2. `enable_names` writes `[Cheats] EnableCheats = true` plus repeated
   `Enable = <name>` lines into `gamesettings/<serial>.ini`. On current
   DuckStation this game-ini string list is the ONLY thing that activates
   cheats at boot (`ReloadEnabledLists` in src/core/cheats.cpp).

Gotchas discovered while wiring this up:

- **GT2 disc set is anchored on SCUS-94455.** The log shows `Loading game
  settings from 'SCUS-94455.ini'` even when booting the Simulation disc
  (SCUS-94488), so the `[Cheats]` enable list must live in the 94455 ini.
  The money .cht is shipped under both serials.
- **GT1 revision matters.** Our CHD is redump Rev 1 / Greatest Hits (v1.1):
  EXE date 1998-06-17 read from the ISO9660 tree (v1.0 = 1998-04-15). The
  v1.0 money code (0x09B864) does not apply; we use the v1.1 address
  0x09B8F4 (`9009B8F4 3B9ACA00`).
- GT2's code is **v1.2-specific** (801D156A 1525 / 801D1568 E0FF). The
  commonly copied "Max Cash After One Race" codes are v1.0 and do nothing
  on our disc.

## PCSX2 (GT3, GT4 Spec II)

Mechanism (pcsx2.yml + pcsx2_textures role):

- `dg_pcsx2_cheat_files` deploys repo-local pnach files into `cheats/`.
- `dg_pcsx2_cheat_enables` writes repeated `Enable = <exact header>` lines
  under `[Cheats]` in `gamesettings/<SERIAL>_<CRC>.ini`; per-game
  `[EmuCore] EnableCheats = true` rides along in `dg_pcsx2_per_game_settings`.
- Bracketed cheats are OFF unless named in that list; unbracketed pnach
  lines always apply when cheats are enabled (the GT3 NAS pnach has none).

Game specifics:

- **GT3**: our "USA (v1.10)" ISO actually boots as the **PS2 Bundle** serial
  PBPX-95503, CRC 8AA991B0 (verified via emulog — plain crc32 of the ISO is
  NOT the PCSX2 CRC). Its symlinked NAS pnach already contained
  `[Simulation Mode Codes\Max Money]`; we just enable it. The retail
  SCUS-97102/85AE91B3 ini gets `Max Money` enabled too, in case the dump
  is ever swapped.
- **GT4**: the ISO is the **Spec II mod** (CRC 4CE521F2), so vanilla money
  codes don't apply — GT4 XOR-obfuscates credits with key
  `0x7A726F706C6C525E`, and under Spec II the variable sits at **0x9C86A8**
  (vanilla: 0xA1FCA8; address per ike9000's Spec II credits research,
  github.com/ike9000e/game-patches-or-codes). The old "ported experiment"
  cheats were removed: they used the vanilla address AND misunderstood the
  XOR encoding (the madcatz variant writes >4 quadrillion credits and
  glitches saves). Our file writes the correct XOR pair for the
  99,999,999 display cap. Re-verify the address if Spec II is ever updated
  to a build with a different CRC.
- Caveat: GT4 saves can corrupt if PCSX2's EE/FPU clamping is changed from
  defaults — leave clamping alone for GT4.

## RPCS3 (GT5, GT6)

No cheat-code path exists for PS3; it's save editing.

- **GT5**: RPCS3 stores saves **decrypted** and writes **no PARAM.PFD**, so
  upstream zyzalfors/GT5SaveEditor (which insists on PFD decryption) can't
  be used as-is. We rebuilt its GT5Save class as a small CLI wrapper
  (dotnet, in-box) that edits the plaintext `GT5.0` directly. Archived at
  `{{ dg_external_games_root }}/tools/gt5-save-editor/` (source + prebuilt
  `bin/`), deployed to the box at `~/.local/share/gt5-save-editor/` by the
  `install_gt5_master_mod` role (`--tags tools`).
  Usage: `gt5tool <path-to-GT5.0> read | set cash 99999999`.
  Already applied 2026-09-29: `cash` and `cash_limit` set to 99,999,999
  (backup of GT5.0 + PARAM.SFO at `~/.local/share/dg-backups/gt5-20260929/`).
  Note the save carries its own `cash_limit` field (was 2,000,000) — the
  Master Mod's raised money cap did not retro-apply to this existing save,
  so we raised it in the save itself.
  The Master Mod also gives free cars (START in Used Car Dealer, TRIANGLE
  on a color in New Dealer) and debug tickets (hold R1) — no save edit
  needed for those.
- **GT6**: no savedata exists yet (game never played far enough to save),
  so there was nothing to bump. When a save exists, use GTSaveData 2.3.0
  (linux-amd64, archived at `Emulators/tools/gtsavedata/`) or Razerman's
  GT6 Save Editor (Windows GUI, handles RPCS3 encrypted saves natively).
  Caveat: editors target 1.22-era saves while we pin GT6 at 1.05 for RPCS3
  stability — back up before the first edit.

## Sources

- [gamehacking.org GT1](https://gamehacking.org/game/88919) /
  [GT2 v1.2](https://gamehacking.org/game/88923) ·
  [Almar's Guides GT1 v1.1](https://almarsguides.com/retro/walkthroughs/PS1/Games/GranTurismo/Gameshark/Version1.1/) /
  [GT2 v1.2](https://almarsguides.com/retro/walkthroughs/PS1/Games/GranTurismo2/Gameshark/Version1.2/)
- [ike9000e/game-patches-or-codes](https://github.com/ike9000e/game-patches-or-codes) — GT4 Spec II credits address + XOR key
- [zyzalfors/GT5SaveEditor](https://github.com/zyzalfors/GT5SaveEditor) — GT5 save structure + crypto (we use the save layer only)
- [Razer2015/GTSaveData](https://github.com/Razer2015/GTSaveData) — GT5/GT6 save decrypt/encrypt (archived for GT6)
- [DuckStation cheats.cpp](https://github.com/stenzek/duckstation/blob/master/src/core/cheats.cpp) — game-ini enable mechanics
- [PCSX2 Patch.cpp](https://github.com/PCSX2/pcsx2/blob/master/pcsx2/Patch.cpp) — pnach enable mechanics
