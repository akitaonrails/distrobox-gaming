# Gran Turismo 5 (Recomp) — Native Linux Vulkan Static Recompilation

[MormonFTP-hub/gt5-recomp](https://github.com/MormonFTP-hub/gt5-recomp)
(`v0.1.268`) runs **Gran Turismo 5** natively on Linux as an x86-64 AVX2
statically recompiled binary (`ps3recomp` + Vulkan + SDL2) inside the restricted
`gaming` container — no RPCS3 PPU/SPU interpreter or Wine/Proton layer required.
Managed by `install_gt5_recomp` / `install-gt5-recomp.yml`.

```sh
cd ansible
ansible-playbook install-gt5-recomp.yml
"$DG_BOX_HOME/bin/gt5-recomp" status
```

## Game Data & Update / Master Mod Seeding

| Item | Variable / Location |
| --- | --- |
| Release archive | `gt5-recomp-v0.1.268.tar.gz` (`sha256: 5fe5fd8e9d3cb7d45e0648ae4bcd174261cccd2624693d5e8598f213d9bb33dd`), staged in `{{ dg_roms_final_root }}/PC/releases/` (includes fixes for 456 clamped pixel shaders / dark walls, foliage sky-corner artifacts, shadow flicker, and SPU scheduling) |
| `ps3recomp` base | `sp00nznet/ps3recomp` commit `4e8f3ca87a3e1d87bb83b8b7e9348fe2685cd514` + `GT5/patches/ps3recomp.patch` |
| Owned retail disc | `dg_gt5_recomp_disc_dir` (North America `BCUS98114` v02.00 `PS3_GAME`, linked read-only at `GT5/vfs/PS3_GAME`) |
| Isolated `hdd0` seed | `dg_gt5_recomp_hdd0_seed` (`{{ dg_rpcs3_dev_hdd0_game }}/BCUS98114` — update `02.11` + **GT5 Master Mod 1.9.2**, Btrfs-reflink-copied once into `GT5/hdd0/game/BCUS98114` and automatically reflink-migrated across versioned `gt5-recomp-<ver>` upgrades along with `gamedata`, `save_backups`, `shadercache`, `input`, and `settings.bat`) |
| Lifted executable | `GT5/input/EBOOT.elf` (unlocked via upstream `ps3_unlock.py`, SHA-1 `266ee27115b2aac6318ad0122dae56ede94b797f`) -> `GT5/build-linux/gt5` (`avx2` Release build) |
| Launcher / Desktop | `{{ dg_box_home }}/bin/gt5-recomp` (`gaming-gt5-recomp.desktop`) |

## Graphics & Performance Baseline (RTX 5090 / 4K)

`GT5/settings.sh` configures the Vulkan register-file draw engine at its 4K
ceiling while preserving any later overrides saved from the in-game overlay menu
(**Select + Start** held, or **F10**, persisted in `GT5/settings.bat`):

- **Native 4K `2×2`-Grid 3D Render Target & 4K Wayland Swapchain:**
  `PS3_VIDEO_MODE=720` paired with `LD_RES_TARGET=2160` (`3.000×` user scale)
  and **`LD_RES_AA=0`** (`dg_gt5_recomp_res_aa: false`). Why `720` + `LD_RES_AA=0`
  is the sweet spot on Linux Vulkan (where DLSS, FSR 3, and built-in SMAA are
  DirectX 12–only and unavailable):
  - GT5's PS3 `1080p` mode renders 3D anamorphically at `1280×1080` (`2×1` grid,
    `sy=1`), dropping horizontal 3D resolution by 33% and disabling Vulkan's
    4-sample Alpha-to-Coverage (`RSX_FP_ALPHA_A2C`) on catch fences and foliage.
  - In `720p` mode, GT5 uses a square-pixel **`2×2` MSAA grid** (`2560×1440`
    daytime, `2560×2880` double-height on night tracks), keeping 4-sample fence
    A2C active. With `LD_RES_AA=0`, `1×1` HUD/post targets scale by `x3.000` to
    **`3840×2160`**, and `2×2` 3D targets scale by `x1.500` to **`3840×2160`**
    (`3840×4320` = `16.6M` texels on night tracks, safely under the `33.2M`
    `ENG_RS_MAX_TEXELS` ceiling). Do **not** set `LD_RES_AA=1`: at night,
    `2560×2880 × 3` (`66.4M` texels) overflows `ENG_RS_MAX_TEXELS` and clamps
    the night colour surface to non-integer `x2.121` (`5431×6109`) against an
    `x3.000` (`7680×8640`) depth entry, making streetlamp/headlight bloom
    pulsate.
  - The role also sets `user_profile/option/temporal_aa = 0` in `GT5.0` to turn
    off GT5's PS3 sub-pixel camera jitter, and patches `rsx_vulkan_backend.c`
    (`SDL_WINDOW_ALLOW_HIGHDPI` + Wayland drawable-resize swapchain recreation)
    so Linux Wayland presents at native **3840×2160** instead of `1280×720`.
- **Linux Vulkan Engine Optimizations (`#ifdef _WIN32` Parity):** Upstream
  enables four Vulkan optimizations by default only on Windows (`#ifdef _WIN32`);
  `settings.sh` explicitly enables all four on Linux:
  - `VK_RB_ASYNC=1` — serves GT5's triple-buffered `16×8` auto-exposure and
    `63×31 → 3×1` night glare/brightness readback pyramid asynchronously from a
    ring buffer instead of stalling the CPU command thread ~10 times per frame
    until the GPU queue drains idle (which otherwise drops Tokyo R246 Night to
    `18–22 FPS` and destabilizes bloom adaptation).
  - `VK_IMAGE_POOL=1` (`VK_IMAGE_POOL_MB=512`) — pools and reuses released
    Vulkan images/memory up to 512 MB instead of doing ~1,300–2,300
    `vkCreateImage`/`vkAllocateMemory`/`vkFreeMemory` calls per second.
  - `VK_CONST_DIRECT=1` — copies the 8 KB vertex constant file once per draw
    instead of three times.
  - `VK_PIPELINE_PREBUILD=1` — records seen Vulkan pipelines in
    `GT5/shadercache/vk_pipelines.lst` and prebuilds them on background threads
    at startup, alongside `PAD_TRACE=0` to silence per-poll `[pad]` log writes.
- **Display & Window:** `PS3RECOMP_VK_FULLSCREEN=1` (borderless fullscreen on
  `dg_gt5_recomp_main_output`, default `DP-1`), `PS3_WINDOW_SIZE=3840x2160`,
  and screen-fill enabled (`LD_FILL=""`, cropping PS3's 90% overscan border).
- **Shadows, Filtering & Shaders:** `LD_SHADOWS=ultra` (4× soft-edge sun shadow
  maps), 16× anisotropic filtering (`[aniso] textures: 16x anisotropic
  filtering`), 8-thread background HLSL→SPIR-V compilation
  (`PS3RECOMP_VK_ASYNC_SHADERS=1`, cached in `GT5/shadercache`), and
  `SPURS_EXTRA_SPUS=4`.
- **Frame Pacing:** GT5's simulation ticks at **60 Hz** (`GT5_SPEED=""`, VSync
  FIFO). Never enable `mods/unlock-fps` for normal play: GT5's physics clock
  counts frames, so >60 FPS accelerates race time. Verified on RTX 5090 at 4K:
  `60.0` vblanks/s (`p50=16.7 ms`, `p99=16.9 ms`).

## Gamepad Support

SDL2 controller input runs natively inside `gaming` with
`PAD_BACKGROUND=1`, `GT5_BUTTON_SYMBOLS=xbox` (paints Xbox button glyphs over
GT5's HUD/menu textures for the **8BitDo Ultimate 2**), and
`PAD_TRIGGERS=drive` (maps analog `LT`/`RT` to throttle/brake and `LB`/`RB` to
gear shifts while driving, while keeping standard `L2`/`R2` menu navigation).
Hold **Select + Start** on the controller (or press **F10**) to open the live
in-game settings menu.

## Money & Economy Cheats

Enabled by default (`dg_gt5_recomp_money_cheat: true`; set `false` and re-run
`install-gt5-recomp.yml` to revert the mod):

1. **`economy-boost` runtime mod (`GT5/mods/economy-boost/mod.json`):** Uses
   `v0.1.242`'s North America `2.11` car/event hooks (`GT5_MOD_ECONOMY_BOOST=1`)
   to multiply all race prize money by **10×** (`"events": {"*": {"prize": "x10"}}`)
   and cut all dealer car prices by **90%** (`"cars": {"*": {"price": "x0.1"}}`).
2. **Save credits top-up (`99,999,999 Cr`):** Tops up `user_profile/cash` (and
   `config/cash_limit` on Master Mod installs) in
   `GT5/gamedata/dev_hdd0/home/00000001/savedata/*-GAME/GT5.0` (and `-BKUP`) to
   **`99,999,999 Cr`** (or `20,000,000 Cr` on vanilla non-Master-Mod EBOOTs),
   snapshotting a zip backup in `GT5/save_backups/` first.
3. **GT5 Master Mod 1.9.2 shortcuts:** When seeded from the Master Mod install,
   pressing **START** in the Used Car Dealership or **TRIANGLE** on a colour in
   the New Car Dealership claims cars for free, and holding **R1** grants debug
   tickets.

## Save Data

Registered in `dg_save_sets` (`ansible/group_vars/all/backups.yml`) under
`gt5-recomp`, covering both halves of GT5's save state while excluding the
`9.3 GB` `PDIPFS` update data and SPIR-V `shadercache`:

- `tools/gt5-recomp/current/GT5/gamedata/dev_hdd0/home/00000001/savedata`
- `tools/gt5-recomp/current/GT5/save_backups`
- `tools/gt5-recomp/current/GT5/hdd0/game/BCUS98114/USRDIR/{db,car,replay,pace,grim2}`
- `file:tools/gt5-recomp/current/GT5/settings.bat`
