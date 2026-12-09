# Gran Turismo 5 (Recomp) — Native Linux Vulkan Static Recompilation

[MormonFTP-hub/gt5-recomp](https://github.com/MormonFTP-hub/gt5-recomp)
(`v0.1.213`) runs **Gran Turismo 5** natively on Linux as an x86-64 AVX2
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
| Release archive | `gt5-recomp-v0.1.213.tar.gz` (`sha256: 3f6fabe2dbe6cad1e254564b9ea6537893b68e7d0f4a0e60b04f2691602a58d4`), staged in `{{ dg_roms_final_root }}/PC/releases/` |
| `ps3recomp` base | `sp00nznet/ps3recomp` commit `4e8f3ca87a3e1d87bb83b8b7e9348fe2685cd514` + `GT5/patches/ps3recomp.patch` |
| Owned retail disc | `dg_gt5_recomp_disc_dir` (North America `BCUS98114` v02.00 `PS3_GAME`, linked read-only at `GT5/vfs/PS3_GAME`) |
| Isolated `hdd0` seed | `dg_gt5_recomp_hdd0_seed` (`{{ dg_rpcs3_dev_hdd0_game }}/BCUS98114` — update `02.11` + **GT5 Master Mod 1.9.2**, Btrfs-reflink-copied once into `GT5/hdd0/game/BCUS98114` so `gt5-recomp` and RPCS3 never stomp each other's garage DB) |
| Lifted executable | `GT5/input/EBOOT.elf` (unlocked via upstream `ps3_unlock.py`, SHA-1 `266ee27115b2aac6318ad0122dae56ede94b797f`) -> `GT5/build-linux/gt5` (`avx2` Release build) |
| Launcher / Desktop | `{{ dg_box_home }}/bin/gt5-recomp` (`gaming-gt5-recomp.desktop`) |

## Graphics & Performance Baseline (RTX 5090 / 4K)

`GT5/settings.sh` configures the Vulkan register-file draw engine at its 4K
ceiling while preserving any later overrides saved from the in-game overlay menu
(**Select + Start** held, or **F10**, persisted in `GT5/settings.bat`):

- **8K→4K `2×2` Supersampled 3D Render Target & 4K Wayland Swapchain:**
  `PS3_VIDEO_MODE=720` paired with `LD_RES_TARGET=2160` (exact **`3.000×`**
  integer scale) and **`LD_RES_AA=1`** (`dg_gt5_recomp_res_aa: true`). Why `720`
  beats `1080` for 3D racing on Linux Vulkan: GT5's PS3 `1080p` mode renders 3D
  anamorphically at `1280×1080` with a `2×1` horizontal-only grid (`sy=1`),
  which drops horizontal 3D resolution by 33% and disables Vulkan's 4-sample
  Alpha-to-Coverage (`RSX_FP_ALPHA_A2C`) on catch fences and trees. In `720p`
  mode, GT5 renders square-pixel 16:9 with a **`2×2` MSAA grid** (enabling
  4-sample fence/foliage A2C), and `LD_RES_AA=1` scales that `2×2` grid by
  `3.000×` to **`7680×4320` (true 8K)** before GT5's `2×2` resolve averages each
  block cleanly into the **`3840×2160` Vulkan swapchain**. The role also sets
  `user_profile/option/temporal_aa = 0` in `GT5.0` to turn off GT5's PS3
  alternating-frame sub-pixel camera jitter, and patches `rsx_vulkan_backend.c`
  (`SDL_WINDOW_ALLOW_HIGHDPI` + Wayland drawable-resize swapchain recreation) so
  Linux Wayland presents at native **3840×2160** instead of `1280×720`.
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
   `v0.1.213`'s North America `2.11` car/event hooks (`GT5_MOD_ECONOMY_BOOST=1`)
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
