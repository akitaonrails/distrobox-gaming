# Ymir — Sega Saturn Emulator

`Ymir` ([ymir-emu/Ymir](https://github.com/ymir-emu/Ymir)) is our standalone
Sega Saturn emulator, replacing RetroArch's software `Beetle Saturn`
(`mednafen_saturn_libretro.so`) across both **ES-DE** (`saturn` system) and the
desktop application menu / `omarchy-games-menu` (`gaming-ymir.desktop`).

Ymir ships a prebuilt 64-bit Linux `AVX2` executable (`ymir-sdl3`) that
statically links SDL3 and dynamically loads **Vulkan**, delivering over 96%
commercial compatibility, multi-threaded VDP1 / VDP2 / deinterlacer / SCSP DSP
execution, 480i weave deinterlacing, smooth VDP1 checkerboard-mesh alpha
transparency, automatic per-game DRAM/ROM/Backup-RAM cartridge insertion,
per-game internal backup RAM, and compressed rewind.

## Installation & Updates

`Ymir` runs on the default `site.yml` path (`--tags ymir`) and has a focused
playbook:

```sh
cd ansible
ansible-playbook install-ymir.yml
```

Version, URL, SHA-256, and defaults live in `ansible/group_vars/all/ymir.yml`
(`dg_ymir_*`). Routine update sweeps check for newer upstream Linux `AVX2`
tarballs via:

```sh
./scripts/check-emulator-updates.sh
```

`install_ymir` stages `ymir-linux-x86_64-AVX2-v<version>.tar.xz` in
`{{ dg_roms_final_root }}/PC/releases/`, unpacks it into
`{{ dg_box_home }}/tools/ymir/releases/<version>` (`current` symlink), installs
the 256×256 `ymir.png` host icon, retires `mednafen_saturn_libretro.so` via
`revert_guard` (keeping existing `.config/retroarch/saves/Beetle Saturn` saves
intact), and invokes `seed_configs` (`tasks/ymir.yml`).

## BIOS & Cartridge ROM Links

Ymir uses a dedicated profile directory at `{{ dg_box_home }}/.local/share/ymir`
(`-p {{ dg_ymir_profile_dir }}`), with read-only symlinks into
`{{ dg_bios_root }}` so no BIOS files are copied or modified:

- **IPL BIOS (`roms/ipl/`)**: `mpr-17933.bin` (North America / Europe),
  `sega_101.bin` (Japan), and `saturn_bios.bin` — Ymir hashes and selects the
  IPL matching each disc's region automatically (`AutoDetectRegion = true`,
  preferred order `NorthAmerica → Japan → EuropePAL → AsiaNTSC`).
- **Game ROM Cartridges (`roms/cart/`)**: `mpr-18811-mx.ic1` (*The King of
  Fighters '95*) and `mpr-19367-mx.ic1` (*Ultraman: Hikari no Kyojin Densetsu*),
  inserted automatically when `AutoLoadGameCarts = true` matches either disc.
  1 MB (`8Mbit`) and 4 MB (`32Mbit`) DRAM expansion carts for Capcom/SNK
  fighters and 4 MB (`32Mbit`) external Backup RAM carts are emulated natively
  without extra ROM files.

## Graphics & Audio Baseline (RTX 5090 / 4K 240 Hz `DP-1`)

`seed_configs` (`ansible/roles/seed_configs/tasks/ymir.yml`) seeds
`~/.local/share/ymir/Ymir.toml` (`ConfigVersion = 5`) once on first install
(`force: false`, so any later tweaks in Ymir's **F10** / **Guide** Settings UI
survive playbook reruns; only `CheckForUpdates = false` is re-asserted, and
`state/updates/.onboarded` is pre-created so controller launches from ES-DE
never hit a first-run modal dialog):

| Setting | Section / Key | Value | Why |
|---|---|---|---|
| Graphics backend | `[Video] GraphicsBackend` | `"Vulkan"` | Native Vulkan presentation pinned to the discrete RTX 5090 (`VK_ICD_FILENAMES`). (Note: in Ymir `0.4.x`, GPU-compute VDP hardware acceleration is D3D12-only; Linux Vulkan presents the multi-threaded software VDP output natively at 4K.) |
| Fullscreen | `[Video] FullScreen` / `[Video.FullScreenMode] Borderless` | `true` / `true` | Opens 3840×2160 borderless HiDPI fullscreen (`SDL_PROP_WINDOW_CREATE_HIGH_PIXEL_DENSITY_BOOLEAN`); Hyprland routes `ymir` to `DP-1`. |
| Aspect ratio | `[Video] ForceAspectRatio` / `ForcedAspect` / `ForceIntegerScaling` | `true` / `"4:3"` / `false` | Authentic 4:3 Saturn aspect scaled cleanly to full 2160p height (`2880×2160`); switch to `16:9` in **F10 → Video** for games with native anamorphic widescreen (*NiGHTS*, *Panzer Dragoon Zwei*). |
| 480i Deinterlacing | `[Video.Enhancements] Deinterlace` | `true` | Eliminates interlaced comb/flicker artifacts in high-res 704×480 Saturn titles (*Virtua Fighter 2*, *Fighting Vipers*, *Dead or Alive*, *Die Hard Arcade*). |
| Mesh transparency | `[Video.Enhancements] TransparentMeshes` | `true` | Converts Saturn VDP1 checkerboard mesh stippling into smooth alpha blending. |
| Multi-threaded VDP & SCSP | `[Video.SoftwareRenderer] ThreadedVDP1/VDP2/ThreadedDeinterlacer`, `[Audio] ThreadedSCSP` | `true` | Offloads VDP1, VDP2, deinterlacing, and SCSP sound processor emulation to worker threads, with `"Linear"` SCSP sample interpolation. |
| Frame pacing & latency | `[Video] SyncInFullscreenMode` / `ReduceLatency` | `true` / `true` | Paces strictly to authentic NTSC (~59.94 Hz) / PAL (50 Hz) Saturn refresh with low-latency presentation. |
| Rewind & screenshots | `[General] EnableRewindBuffer` / `ScreenshotScale` | `true` / `4` | Enables compressed live gameplay rewind (`Backspace`) and 4× screenshot capture (`F12`). |

## ES-DE Integration

`ansible/group_vars/all/esde.yml` wires the `saturn` system directly to
`Ymir (Standalone)`:

- **Command**: `{{ dg_box_home }}/bin/ymir -f %ROM%`
- **Extensions**: `.cue .CUE .chd .CHD .iso .ISO .ccd .CCD .mds .MDS .m3u .M3U`
  (Ymir loads MAME `.chd`, `.cue`+`.bin`, `.iso`, `.ccd`+`.img`, and
  `.mds`+`.mdf` natively; `bin/ymir` also resolves `.m3u` playlists to their
  first disc path and resolves relative paths before switching to Ymir's
  directory).

## Controller Support (8BitDo Ultimate 2)

Ymir uses **SDL3 Gamepad** (`gamecontrollerdb.txt` is bundled and linked into
the profile, with `SDL_JOYSTICK_ALLOW_BACKGROUND_EVENTS=1`):

- **Default Port 1 (`ControlPad`)**: Both **D-Pad** and **Left Stick** steer/move,
  **X / A / B** → Saturn **A / B / C**, **LB / Y / RB** → Saturn **X / Y / Z**,
  **LT / RT** → Saturn **L / R**, **Start** → **Start**. Switch Port 1 to **3D
  Control Pad** (`AnalogPad`, **L3** toggles Analog/Digital mode), **Arcade
  Racer**, **Mission Stick**, **Virtua Gun**, or **Shuttle Mouse** anytime in
  **Settings → Input**.
- **Couch hotkeys**:
  - **Guide** (`F10` on keyboard): Opens Ymir's Settings overlay (bound directly
    in `Ymir.toml`).
  - **Select + R1** (`F2`): Quick Save State (via `bin/ymir`'s no-grab `evsieve`
    bridge).
  - **Select + L1** (`F3`): Quick Load State.
  - **Select + Start** (`Ctrl+Q`): Quit Ymir cleanly back to ES-DE.

## Save Data & Backups (`dg_save_sets`)

With `InternalBackupRAMPerGame = true`, each Saturn title gets its own dedicated
32 KiB internal backup RAM image under `~/.local/share/ymir/backup/games/`
(`bup-int-<Title> [<Serial>].bin`) — plus an automatic 4 MiB external Backup RAM
cartridge (`bup-ext-32M-<Title> [<Serial>].bin`) when the game uses one — so
Saturn's 511-block internal NVRAM limit is never exhausted.

`ansible/group_vars/all/backups.yml` backs up the `ymir` save set (excluding
BIOS/cartridge symlinks, `dumps/`, and `screenshots/`):

- `.local/share/ymir/backup` (per-game internal & 32 Mbit external Backup RAM images + exported saves)
- `.local/share/ymir/savestates` (save states)
- `.local/share/ymir/state` (shared `bup-int.bin`, regional `smpc-*.bin` NVRAM, UI state)
- `file:.local/share/ymir/Ymir.toml`

Existing RetroArch Beetle Saturn saves in `.config/retroarch/saves/Beetle Saturn`
remain untouched and covered by the `retroarch-saves` backup set; Ymir's
built-in **System → Backup Memory Manager** (`F10`) can import raw Saturn backup
RAM files if needed.
