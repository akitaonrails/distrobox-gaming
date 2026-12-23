# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What This Repo Does

Ansible playbooks for reproducibly creating and configuring an Arch-based distrobox named `gaming`. The box hosts ES-DE, standalone emulators (shadPS4, Dolphin, PCSX2, DuckStation, Flycast, Ymir for Sega Saturn, xbased, RPCS3, PPSSPP, Azahar for 3DS, RetroArch, and Supermodel for Sega Model 3), and Walker desktop entries.

Beyond the core emulators, a large set of **opt-in** roles (all `never`-tagged in `site.yml`, or run via a standalone `install-*.yml` playbook) install:

- **Sega arcade** (see `docs/sega-arcade.md`): Model 1 via the Wanszai Virtua Racing / Virtua Fighter Wine frontends (`install_model1`), plus **Virtua Fighter Recompiled** — mr-finster's native static recomp of the Model 1 VF (prebuilt Linux "deck" tarball, bundled SDL3, Vulkan on the RTX; symlinks the shared NAS `vf.zip`, portable `data/` saves; supersedes the Wine VF path for actually playing; `install_vf1_recomp`, `docs/vf1-recomp.md`). Model 2 via ElSemi's Model 2 Emulator (`install_m2emulator`) and the Wanszai Sega Rally HD wrapper (`install_sega_rally`).
- **Namco arcade**: Wanszai Ridge Racer Collection (System 22: Ridge Racer, RR2, Rave Racer) via a D3D11/DXVK Wine wrapper (`install_ridge_racer`, see `docs/ridge-racer.md`).
- **Xbox 360**: Wine-managed Xenia Manager (`install-xenia.yml`).
- **Native recomp / decomp / source ports**: Ship of Harkinian (OoT), 2Ship2Harkinian (Majora's Mask), Star Fox 64 Recompiled (sonicdcer's N64Recomp+RT64 native Linux recomp, Vulkan/widescreen; prebuilt release, Rev A ROM picked on first launch; supersedes the retired Starship libultraship port; `install_starfox64_recomp`, `docs/starfox64-recomp.md`), Render96ex (SM64), SpaghettiKart (MK64), Sonic P-06, Unleashed Recomp, PrBoom-Plus Doom II RT, DUDE (Doom 3, `docs/dude.md`), GoldenEye 007 Recompiled (`docs/goldeneye-recomp.md`), SymphonyRecomp (Castlevania: SotN, `install_sotn_recomp`, `docs/sotn-recomp.md`), Doom 64 RT (path-traced Retribution, native Linux AppImage; `install_doom64_rt`, `docs/doom64-rt.md`), Donkey Kong 64 Recompiled (prebuilt N64Recomp+RT64 release; `install_dk64_recomp`, `docs/dk64-recomp.md`), and the Perfect Dark PC port (native decomp port, OpenGL; rolling `ci-dev-build` pinned by sha256 + NAS-staged tarball; `install_perfect_dark`, `docs/perfect-dark.md`), and the Donkey Kong Country SNES recomp trilogy DKC1+DKC2+DKC3 (source-built at pinned commits with our Linux-port patches — no upstream Linux builds; revision-strict ROMs, DKC1/DKC2 need USA v1.0 dumps; `install_dkc_recomp`, `docs/dkc-recomp.md`), and Banjo-Kazooie via **Lighthouse** — HarbourMasters' libultraship PC port (Ship of Harkinian family; prebuilt release + baserom next to the appimage, LUS generates `bk.o2r` on first launch; replaced the old BanjoRecomp recompilation; `install_lighthouse`, `docs/lighthouse.md`), and **Midnight Club: Los Angeles** — CrownParkComputing's native Xbox 360 recompilation (rex/ReXGlue: 30k PowerPC functions → x86-64 + native Vulkan; launcher + checksums only, the user supplies the USA disc which `import_content.sh` extracts into `assets/`; `install_midnightclub_la`, `docs/midnightclub-la.md`). Road Rash 64 Recompiled (N64Recomp native Linux AppImage, 60 FPS/widescreen; user supplies the USA v1.0 ROM, auto-loaded via `--auto-rom`; `install_roadrash64_recomp`, `docs/roadrash64.md`), and **Super Mario All-Stars** — Darhkfox's native C++ port of the SNES collection (Linux AppImage, unpacked; true widescreen to 21:9, 2-player co-op, save states/rewind, achievements, MSU-1; runs the 1993 USA ROM CRC32 `925637c7`; `install_smas`, `docs/smas.md`), replacing the retired TanookiStudios recomp (no widescreen; its 25th-Anniversary ROM recovery script stays in `scripts/recover-smas-25th-rom.py`), and **Ratchet & Clank (PS4) via ReCasted** — a game-specific HLE loader (Orbis/GNM onto POSIX + Vulkan 1.3, native x86-64, no emulator; pinned GitLab release, GUI launcher with a 1440p Neo/IGTI preset; USA CUSA01047 v1.07 dump extracted from the owned PKG boots with the v1.09-cut patches disabled, Neo 1440p under gamescope; `install_recasted`, `docs/recasted.md`), and **Sonic Momentum (Beta Edition)** — a SAGE 2024 GameMaker fan game run under Wine + DXVK with gamescope 4K60 (`install_sonic_momentum`, `docs/sonic-momentum.md`), and **Rad Mobile (REA)** — a System 32 launcher around a bundled patched MAME with 4K widescreen, wheel/FFB and arcade settings (`install_rea_rad_mobile`, `docs/rea-rad-mobile.md`), and **GT4 SpecII Revisited** — `sxdot/GT4-SpecII-Revisited`'s native Linux x86-64 SDL3 + Vulkan engine for *Gran Turismo 4 Spec II* (`SCUS-97436`) with 4K 240 Hz, 8× MSAA, 16× AF, full hardware ray tracing, PCSX2 HD HUD & UI texture packs, and PCSX2 career save import (`install_gt4_specii`, `docs/gt4-specii-revisited.md`; replaced the retired Wine `moesuito/gt4-staticrecomp` setup).
- **Native fan games**: Mega Man X Regenesis (Godot 4, official Linux export; `install_mmx_regenesis`, see `docs/mmx-regenesis.md`), Project Reignition — Sonic and the Secret Rings remake (Godot 4.7/.NET native Linux build from the NAS-staged Gamejolt zip; `install_project_reignition`, see `docs/project-reignition.md`) and OpenBOR beat-'em-ups run on the native OpenBOR 4.0 engine (`install_openbor`, data-driven `dg_openbor_games`; Streets of Rage: Troubles in Japan; see `docs/openbor.md`). Sonic 3 A.I.R. (official native Linux build + the user's S3&K ROM; `install_sonic3air`) and Sonic SMS Remake (GameMaker exe under Wine in a 4K virtual desktop; `install_sonic_sms_remake`) — see `docs/sonic-fan-pack.md`. Sonic 2 (2013) + the Sonic 2 Mania mod on the native RSDKv4 decomp (`install_sonic2_2013`, see `docs/sonic2-2013.md`; Sonic Megamix Mania was parked — a Proton DLL code-mod needing ProtonTricks + .NET, out of scope for the headless install). Star Fox Enhanced (SNES Star Fox source port via UltraStarFox — distinct from the N64 Star Fox 64 Recompiled port; official native linux-x64 release, first launch builds assets from the user's Rev 2 ROM, optional MSU-1 music; `install_starfox_enhanced`, see `docs/starfox-enhanced.md`). JHDev2006 Godot remakes: Super Mario Bros. Remastered (SMB1, `install_smb_remastered`) and Super Mario World Remastered (SMW, `install_smw_remastered`, see `docs/smw-remastered.md`) — both need the matching original ROM.
- **Windows/Wine games** (see `docs/external-installers.md`): Colin McRae Rally 2 + DiRT, Richard Burns Rally + RallySimFans (`docs/richard-burns-rally.md`), GT5 Master Mod, Dusk, FFVII 7th Heaven, Metal Gear Master Collection fixes, and the shared `install_pc_racing` pipeline. **Colin McRae Rally 3** moved out of that pipeline to its own self-contained REA launcher (akitaonrails/rea-colin-mcrae-3 — AppImage bundling Wine + DXVK + SilentPatch widescreen + Xidi + Bekoha's HD UI, private runtime copy; the DiRT-style launcher pattern; clean owned 1.1 install staged at `ROMS_FINAL/PC/games/Colin-McRae-Rally-3`; `install_rea_colin_mcrae_3`, `docs/rea-colin-mcrae-3.md`). **OutRun 2006: Coast 2 Coast** likewise moved to its own REA launcher (akitaonrails/rea-outrun-2006 — AppImage bundling Wine + DXVK + OutRun2006Tweaks' DRM-free EXE/fixes + VC++ runtime + soundtrack patch, optional 3.2 GB HD texture pack, private runtime copy; clean owned install at `ROMS_FINAL/PC/games/OutRun-2006-Coast-2-Coast`; `install_rea_outrun_2006`, `docs/rea-outrun-2006.md`). **Sega Rally Revo** likewise moved to its own REA launcher (akitaonrails/rea-sega-rally-revo — AppImage bundling Wine + DXVK + the community stutter fix, an isolated Wine desktop and the discrete-GPU Vulkan pin that the pc-racing slug needed by hand; the pristine NAS Full-Rip `ROMS_FINAL/PC/games/SEGA-Rally-Revo_…_Full-Rip/Sega Rally` stays the owned source, no restaging; `install_rea_sega_rally_revo`, `docs/rea-sega-rally-revo.md`). **Colin McRae Rally 04** likewise moved to its own REA launcher (akitaonrails/rea-colin-mcrae-4 — AppImage bundling Wine + DXVK + dgVoodoo, the correct 16:9 Low widescreen (4:3 render stretched to 16:9), the largest-landscape-monitor pick, an Alt+F4 close hook and an analogue-pedal Xidi gamepad; clean owned install at `ROMS_FINAL/PC/games/Colin-McRae-Rally-04` with cmr4.exe un-patched; `install_rea_colin_mcrae_4`, `docs/rea-colin-mcrae-4.md`). **Colin McRae Rally 2005** was a documented "Wine dead-end" (issue #4, page fault `0x41DA27`) now **unparked** by its own REA launcher (akitaonrails/rea-colin-mcrae-2005 — AppImage bundling Wine + DXVK; the dead-end was the game loading fonts through registry values its installer never wrote under Wine, so the launcher writes `INSTALL_PATH`/`SAVEGAME_PATH` on every start and unpacks the GOG v1.1 offline installer with bundled innoextract — the installer itself hangs under Wine; window-close quit hook, private runtime copy; owned GOG source `ROMS_FINAL/PC/games/Colin-McRae-Rally-2005_Win_EN-FR-DE-IT-ES_DRM-Free`, gamepad set in-game; `install_rea_colin_mcrae_2005`, `docs/rea-colin-mcrae-2005.md`). **DiRT Rally** (2015, issue #6) was parked because the Windows-under-Proton fix needed a legit Steam copy and the game is delisted — now **unparked** by its own REA launcher (akitaonrails/rea-dirt-rally), which plays Feral's **native Linux port** (`bin/DirtRally`, NOT Wine) so the Steam-copy barrier is gone: a small AppImage bundling the old Steam-scout libraries the 2017 port needs (scoped to the game), the exec-implies-read shim for the Ryzen-5000 startup crash, gamescope fullscreen and 8BitDo hot-plug; 4K via `resolution` (quality is the game's own Options), private runtime copy; owned Feral build at `ROMS_FINAL/PC/games/DiRT.Rally.Linux-ACTiVATED/DiRT.Rally` (`bin/DirtRally` sha256 = the launcher's known-good edition), pad set in-game; `install_rea_dirt_rally`, `docs/rea-dirt-rally.md`).
- **MS-DOS games**: Screamer, Screamer 2 (GOG) + Screamer Rally (CD) via dosbox-staging (`install_screamer`, see `docs/screamer.md`).
- **Content / tooling**: DLC installers, Switch/PCSX2/DuckStation per-game configs, RetroArch extras, HD texture packs, cheat/trainer tooling, SMM2 offline levels, and reproducible IPS romhack patches (`install_rom_patches`, see `docs/rom-patches.md`), and per-game Steam launch options (`steam_launch_options`, data-driven `dg_steam_launch_options_by_appid`, see `docs/steam-launch-options.md`), and the Wine COM-MTA keepalive proxy DLL for games that crash creating COM objects from worker threads (`install_mta_shim`, see `docs/mta-shim.md`). Atari 2600/5200/7800/Lynx are **opt-in** ES-DE systems (`dg_atari_enabled`, off by default) over the `stella`, `prosystem`, `handy` and `atari800` buildbot cores `dg_retroarch_cores` already listed; the 5200 and the 8-bit line share one core, switched per launch by `bin/retroarch-atari800` writing the `atari800_system` core option (see `docs/atari.md`). Atari ST is separately opt-in via `dg_atari_st_enabled` (see `docs/atari-st.md`).

See `docs/external-installers.md` for the download inventory and `docs/rebuild-runbook.md` for a from-scratch rebuild.

`docs/sources.md` is the user-facing provenance list of every native port, recomp, decomp, fan game and ROM-hack tool. **Keep it current:** when you add or retarget such a role (a new upstream repo/page, or a changed fork), add or update its one-line row there.

Save data is backed up to / restored from the NAS by **host** commands `~/.local/bin/backup-saves` and `~/.local/bin/restore-saves`, deployed by the `backup_saves` role. The data-driven `dg_save_sets` list in `group_vars/all/backups.yml` uses paths relative to `dg_box_home` (default backup root `dg_backup_root`). **Always register saves for anything new:** when you install a new emulator or game that stores save games / memory cards / save states / NAND user-saves, add its save directory to `dg_save_sets` in the same commit. See `docs/save-backups.md`. Restore on a from-scratch remount with `ansible-playbook restore-saves.yml` (or `dg_restore_saves_on_setup=true`).

## Commands

All operations run from the `ansible/` directory:

```sh
cd ansible
ansible-playbook site.yml              # full setup from scratch
ansible-playbook reset-configs.yml      # reset emulator configs without rebuilding
ansible-playbook backup.yml             # backup before destructive testing
ansible-playbook restore.yml            # restore from backup
ansible-playbook refresh-shadps4.yml    # update shadPS4 builds
ansible-playbook install-xenia.yml      # install/update Xenia Manager (optional)
```

Tags allow running subsets:

```sh
ansible-playbook site.yml --tags check       # host validation only
ansible-playbook site.yml --tags bootstrap   # packages only
ansible-playbook site.yml --tags configure   # configs, desktop entries, ES-DE
ansible-playbook site.yml --tags verify      # post-setup assertions
ansible-playbook reset-configs.yml --tags esde     # reset only ES-DE
ansible-playbook reset-configs.yml --tags configs   # reset only emulator INIs
ansible-playbook reset-configs.yml --tags desktop   # reset only desktop entries
```

There is no unit test suite. The `verify` role is the validation step — run it after any change.

## Architecture

### Ansible (primary)

- **`ansible/site.yml`** — Full setup playbook. Roles execute in order: `check_host` → `create_box` → `bootstrap_packages` → `refresh_shadps4` → `link_storage` → `seed_configs` → `desktop_apps` → `configure_esde` → `verify`.
- **`ansible/reset-configs.yml`** — Re-applies config roles without rebuilding the box or reinstalling packages. For when you screw up emulator settings and want to restore defaults.
- **`ansible/group_vars/all/`** — All `dg_*` variables split by concern: `main.yml` (paths, box identity, UID/GID), `packages.yml` (pacman + AUR lists), `emulators.yml` (INI settings as structured data), `shadps4.yml`, `xenia.yml`, `esde.yml` (system definitions as YAML list).
- **`ansible/roles/`** — One role per phase. Each is idempotent. Key roles:
  - `seed_configs` — Subtask files per emulator (`dolphin.yml`, `pcsx2.yml`, `xbased.yml`, etc.). Uses `community.general.ini_file` for INI manipulation and `ansible.builtin.template` for seeded configs.
  - `desktop_apps` — Jinja2 `.desktop.j2` templates rendered to `config/desktop/rendered/`, symlinked to `~/.local/share/applications/`.
  - `configure_esde` — `es_systems.xml.j2` loops over `dg_esde_systems` list. Adding systems is a YAML data change.
  - `refresh_shadps4` — Fetches releases via `ansible.builtin.uri` against GitHub API, downloads/extracts AppImages, deploys wrapper scripts.
- Tasks run on `localhost` targeting the bind-mounted box home at `dg_box_home`. Commands that must execute inside the container use `shell: "{{ dg_in_box }} ..."`.
- Override defaults by creating `ansible/host_vars/localhost.yml` (see `.example`).
- UID 1026 is the default for NAS access — set `dg_host_uid`/`dg_host_gid` to override.

### macOS (`macos/`, separate stack)

`macos/` is a native macOS baseline that shares **no** code with the Linux tree
— its own `site.yml`, its own `dg_macos_*` variables, its own ES-DE template.
It configures ES-DE plus Dolphin, PCSX2 and PPSSPP installed through Homebrew
(`macos/Brewfile`), driven by `macos/bootstrap.sh {install|check|configure}`.
Windows software (Wine, Proton, CrossOver, Windows Steam games, mod managers)
is permanently out of its scope, and the Linux playbooks are never imported.
Its integration test is `python3 macos/tests/verify.py`, which runs real
Ansible in temporary directories and installs nothing. Do not fold macOS
concerns into the Linux roles, or vice versa. See `macos/README.md`.

### Helper scripts and config sources

`scripts/` holds helper scripts invoked **by the Ansible roles** — `install-host-launchers.sh` (host `.desktop` export, used by `desktop_apps` and several game roles), the `set-*.py` Steam/INI helpers (`metal_gear`, `steam_lib32_nvidia`, `steam_trainers`), `sync-emulator-cheats.py`, and a couple of download utilities. `config/` holds the live config **source trees** (emulator INIs, ES-DE, Steam vdfs, `config/desktop/` templates) that `seed_configs` and related roles copy into the box. Neither directory is a standalone interface — the roles drive them.

The original POSIX shell implementation (`bin/dg` dispatcher, `lib/paths.sh`/`lib/common.sh`, and the numbered `scripts/NN-*.sh` orchestration layer, plus its `config/{emulator-overrides,wrappers,package-lists}` and `config/distrobox-gaming.env.example`) was **removed** once Ansible fully superseded it. Recover from git history if ever needed.

## Coding Conventions

### Ansible roles

- Variables use `dg_*` lowercase names in `group_vars/all/`.
- New roles, templates, and active docs must not hardcode maintainer-local paths
  such as `/mnt/data`, `/mnt/terachad`, `/run/media/akitaonrails`, or
  `/home/akitaonrails`. Add or reuse `dg_*` variables, derive paths from roots
  like `dg_data_root`, `dg_box_home`, `dg_external_games_root`, and
  `dg_roms_final_root`, and document user overrides in
  `ansible/host_vars/localhost.yml.example`.
- Avoid duplicated Ansible logic. Extend existing roles with data, variables,
  and shared templates before creating a one-off role. For Windows games, fold
  tested Wine lessons back into reusable `dg_*` data such as installer flags,
  `winetricks` components, DLL overrides, DXVK needs, and controller quirks.
- Every game install targets the maximum graphics settings this box can hold —
  4K output, max quality tier, 16x AF, the engine's best AA, and at least a
  stable 60 FPS — set from the role, never left on the installer default. See
  *Graphics: Always Max Out (every install)* in `AGENTS.md`.
- Every game install ships working gamepad input, configured from the role
  (native pad > launcher mapping > keyboard bridge), verified in the log and
  documented in the game's doc. See *Gamepad: Always Supported (every install)*
  in `AGENTS.md`.
- Roles use `ansible.builtin.*` fully qualified module names.
- File operations use `backup: true` so user state is preserved.
- Per-emulator config is split into subtask files under `seed_configs/tasks/`.
- Static config files live in role `files/` directories; templates in `templates/`.

### Helper scripts (`scripts/`)

- These are called at runtime by roles (mostly Python `set-*.py` / `*.py` helpers plus `install-host-launchers.sh`), not a standalone CLI.
- They take their paths from the invoking role (env vars / args) and never hardcode mount paths.

## Path Configuration

For Ansible: create `ansible/host_vars/localhost.yml` and override any `dg_*` variable. Or pass `-e dg_emudeck_root=/other/path` on the command line.

## Safety

Playbooks and scripts only detect, link, and configure existing files. They must not delete ROMs, BIOS, saves, firmware, or game data. Never commit generated state, shader caches, saves, logs, firmware, or ROMs.

## Commit and PR Style

Short imperative subjects like `Manage desktop launchers from project templates`, `Simplify shadPS4 setup around QtLauncher`. One operational change per commit. PRs should state what workflow changed, which paths or env vars are affected, and the exact verification commands run. Include screenshots only when desktop entries or launcher behavior changes.
