# Gran Turismo Sport through RyGT

The pinned [rygt-2026-12-23 prerelease](https://github.com/RyGT-Team/RyGT/releases/tag/rygt-2026-12-23) from [RyGT-Team/RyGT](https://github.com/RyGT-Team/RyGT) (where upstream relocated after `mlgprorektm8/RyGT` was deleted in October 2026) ships the unified GT Sport / GT7 launcher (`RyGTLauncher.exe`), the bindless Vulkan draw path (`PERF-GTS-533..535`), the packed/zstd-compressed shader store (`PERF-SGT-441/443/444`), lock-free Wine deferred unmapping (`PERF-RT-159`), and PS4 Pro 4K / 1.3× LOD / 60 FPS replay patches (`NEO-GTS-506`, `NEO-GTS-532`). Its versioned release directory (`tools/rygt/releases/rygt-2026-12-23`) preserves the prior `gt-sport-2026-10-22` install for rollback while migrating existing `user/` profile data, `user/savedata/CUSA03220/` (`_sd` and `download0`, `GAME-005`), custom decals, and the 5 offline livery/decal scripts (`patches/scripts/*.ADC`, which upstream stopped generating from game archives in `gt-sport-2026-11-16` but still loads when present).

Run `ansible-playbook install-rygt.yml` from `ansible/` for this optional install. It uses the decrypted `CUSA03220` game with update 1.69, the PS4 firmware modules already used by shadPS4, and the owned firmware fonts. Override `dg_rygt_game_dir`, `dg_ps4_firmware_modules`, or `dg_rygt_font2_source` in `host_vars/localhost.yml` for another layout. The role populates its cache from the SHA256-verified archive staged in `ROMS_FINAL/PC/releases/` (`dg_rygt_staged_zip`), maps `Courier New` / `Consolas` → `Noto Sans Mono` in Wine's `FontSubstitutes` (`dg_rygt_font_substitutes`, preventing Wine-Mono's `FontFamily.GenericMonospace` GDI+ crash during headless conversion), and runs `RyGTLauncher.exe --setup --game gts` headlessly to produce `Gran Turismo Sport.exe` and `app0/CUSA03220/sce_module/*.guest.prx`.

Keeping `dg_rygt_release_dir` on writable local storage under `dg_box_home` is required under the hardened `gaming` runtime (`migrate_box`): RyGT writes `shaders/`, `user/savedata/CUSA03220/` (PS4 save data and `/download0`), `temp0/CUSA03220/`, and `logs/CUSA03220/` directly inside its release folder, while `CUSA03220.RyGT.ini` (`FEAT-GTS-259` / `FEAT-GTS-291`) layers `/app0` directly from `app0/CUSA03220` → `update-1.69-backport` → the read-only ~95 GB NAS game dump without duplicating or linking `gt*.vol` archives. Saves, `/download0`, user profiles, per-game configs, decals, and carried-over offline livery scripts (`rygt-gt-sport`) are registered in `dg_save_sets` (`ansible/group_vars/all/backups.yml`).

The local 1.69 backport's `sce_sys/param.sfo` reports `APP_VER=01.00`, has no title name, and strips `DOWNLOAD_DATA_SIZE`. The role supplies a small 1.69 update overlay (`update-1.69-backport`) for RyGT's setup check and writes `param.json` (in both `update-1.69-backport/sce_sys/` and `app0/CUSA03220/sce_sys/`) with `"downloadDataSize": 1024` (1024 MiB, Sony's PS4 `DOWNLOAD_DATA_SIZE` quota for `/download0` — omitting it leaves `libkernel`'s `g_downloadDataSizeMiB` at `0`, causing `sceAppContentDownloadDataGetAvailableSpaceKb` to throw `"the title declares no download data"` and triggering GT Sport's `NOT_ENOUGH_SPACE_DB` warning). It does not change the original game dump.

## Graphics & Frame Pacing (`dg_rygt_gpu_shader_config` / `dg_rygt_pro_mode`)

On the RTX 5090 + 4K display baseline, `install_rygt` configures `user/custom_configs/CUSA03220.json` and `bin/rygt-gt-sport` at RyGT's highest documented-safe ceiling:

- **Output & presentation:** Borderless fullscreen `3840×2160` (`full_screen: true`, `full_screen_mode: "Borderless"`, `window_width: 3840`, `window_height: 2160`), 4K native UI (`ui_hires: true`), Fast Flips frame pacing (`fast_flips: true`), wet-road reflections (`wet_reflections: true`), and the 32 GB+ memory profile (`system_ram_gb: 32`, `image_recycle_mb: 512`).
- **PS4 Pro Full preset (`dg_rygt_pro_mode: full`):** Exports `RYGT_NEO=1`, `SHADGT_NEO=1`, `SHADGT_PS4_PRO=2160`, and `SHADGT_NEO_EXTRAS=blur,replays60,lod` / `RYGT_NEO_EXTRAS=blur,replays60,lod`, enabling GT Sport's official PS4 Pro 3200×1800 → 4K reconstruction and 4K HUD together with **1.3× level-of-detail draw distance**, **60 FPS replays and photo mode** (`NEO-GTS-506`), and `NEO-GTS-532` (preventing the in-game quality toggle from dropping replays back to 30 FPS). Game simulation remains locked to GT Sport's native 60 FPS cap.
- **Deliberately left off / default:** Vulkan shader objects (`SHADGT_SHADER_OBJECT=0`, disabled upstream since `FIX-GTS-366` due to Nürburgring VRAM overflow), frame generation (`dlssg_enabled: false`, `framegen_enabled: false` — adds latency when native 60 FPS is already held on the RTX 5090), and `SHADGT_MANIFEST_RECORD=0` (`FIX-SGT-364` — avoids re-running the shader frontend on the command thread during play).
- **In-game only settings & shortcuts:**
  - `GT Menu > Options > Screen Settings`: brightness/exposure calibration is per-display in-game; the PS4 Pro quality/frame-rate selector can stay at default because `NEO-GTS-532` keeps both 4K output and 60 FPS replays active simultaneously.
  - `F4` during gameplay opens RyGT's Camera Manager (per-view FOV, height, distance, right-stick chase orbit); `F8` reloads `user/input_config/default.ini`; `F3` (or holding `Share + Options` / `View + Menu` on the pad) re-assigns active controller ports; `F11` toggles borderless fullscreen.

## Controller Policy (8BitDo Ultimate 2)

RyGT's `libScePad.prx` / `libSceVideoOut.prx` read controllers via SDL2/XInput (`user/input_config/default.ini`, `F8` reloads inputs; `F4` opens the in-game camera/FOV manager). Inside the hardened `gaming` container, Wine 11's default `winebus.sys` uses `hidraw` only, which fails whenever the wireless 8BitDo Ultimate 2 sleeps and reconnects on a new host `/dev/hidrawN` node. `install_rygt` applies `dg_rygt_winebus_registry` (`DisableHidraw=1`, `DisableInput=1`, `Enable SDL=1`, `Map Controllers=1`) to `wineprefixes/rygt` and exports `WINEDLLOVERRIDES=windows.gaming.input=d` in `bin/rygt-gt-sport`, routing WineBus through Linux SDL2 (`/dev/input/event*`).

## DLC Status

The local `ROMS_FINAL/ps4` collection has the `CUSA03220` base PKG and 1.69 patch PKG, with no separate GT Sport DLC PKG. RyGT's `sceAppContentAddcontMount` remains unimplemented in `rygt-2026-12-23` and `sceAppContentGetAddcontInfoList` returns zero, so separate add-on PKGs cannot be mounted yet.

Upstream: [RyGT-Team/RyGT](https://github.com/RyGT-Team/RyGT), [GT Sport setup/status](https://github.com/RyGT-Team/RyGT/blob/main/docs/gt-sport/README.md), [Linux notes](https://github.com/RyGT-Team/RyGT/blob/main/docs/user/LINUX.md), [controller mapping](https://github.com/RyGT-Team/RyGT/blob/main/docs/user/INPUT_MAPPING.md).

## Launcher, Shader Store & Parallel Compilation

`bin/rygt-gt-sport` is re-entrant: started on the host it re-execs inside the `gaming` distrobox; started inside the box it runs Wine directly (`scripts/check-launcher-wrappers.sh` guards against double-wrapping).

Note that `rygt-2026-12-23` introduces the new bindless renderer (`SHADGT_BINDLESS=1` by default), so **the first play on each track/car translates shaders once into the new packed/zstd store** (`shaders/CUSA03220-direct-sets/pack.idx` and `shaders/CUSA03220-pipelines-*/pack.idx`), after which subsequent launches prewarm in seconds (`9.51 s` measured cold-launch-to-menu in headless `gamescope`). Comparing our local optimizations with upstream `rygt-2026-12-23`:

- **Adopted upstream in `2026-12-23`:** Packed zstd shader store (`pack.idx`, `PERF-SGT-441/443/444`), in-memory shader filename indexing (`SHADGT_STORE_NAME_INDEX=1`, avoiding per-file `ENOENT` probes under Wine), 8-thread async store readers (`SHADGT_STORE_READERS=1`), and `"compile_mode": 2` (`"Keep going (objects pop in)"`) as the new packaged default.
- **Kept / added by `install_rygt` (still needed on Linux / Wine / X3D / RTX 5090):**
  - Dedicated uncapped NVIDIA `GLCache` (`dg_rygt_shader_cache_dir`, `__GL_SHADER_DISK_CACHE_SKIP_CLEANUP=1`) so the 1 GiB driver cap never evicts compiled pipelines;
  - `SHADGT_PRECOMPILE_KEEP=-1` and `SHADGT_PRECOMPILE_COMPUTE=1` so all precompiled graphics and compute `VkPipeline` handles stay resident in RAM/VRAM on this 32 GB VRAM machine instead of evicting above the 2,048-pipeline default;
  - `SHADGT_COMPILE_CORES=0`, `SHADGT_FAST_CORES=0`, and `SHADGT_BUILD_ON_SLOW_CORES=0` so shadGT's hybrid P/E-core heuristic does not restrict shader builds to half of the Ryzen 9 7950X3D's 32 threads;
  - 64/32-bit `librygt_fast_shaders.so` (`FS_CASEFOLD_FL` `LD_PRELOAD` shim for `.../shaders`) as zero-cost protection for any loose shader directory lookups on non-casefolded `btrfs`.

## Built-in 1.69 Debug Menu (`dg_rygt_debug_menu`)

Enabled by default (`dg_rygt_debug_menu: true` in `ansible/group_vars/all/rygt.yml`): the role reversibly patches Polyphony Digital's build-mode literal `"product\0"` to `"debug\0\0\0"` (preserving `*.orig.bak` backups, verifying 16-byte NUL guards, and refreshing `Gran Turismo Sport.exe.sha256` for `RyGTLauncher`'s integrity check) in `Gran Turismo Sport.exe` and `convert/CUSA03220/eboot.elf`, unlocking GT Sport 1.69's native Debug Menu options to add credits, cars, and unlocks offline. Set `dg_rygt_debug_menu: false` and re-run `install-rygt.yml` to restore the original binaries.
