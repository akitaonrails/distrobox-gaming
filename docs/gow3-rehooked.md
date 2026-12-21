# God of War III Remastered — GOW3rehooked

The `install_gow3_rehooked` role installs [cuesta4/GOW3rehooked](https://github.com/cuesta4/GOW3rehooked),
a native Linux x86_64 Vulkan port of God of War III Remastered. It replaces the
retired FelipePrado0/SpartanPort role (`install_gow3_pc`), keeping any existing
SpartanPort saves so GOW3rehooked's in-game importer can pick them up.

The Linux release is pinned by SHA-256 in `group_vars/all/gow3_rehooked.yml`
(`GOW3rehooked-Linux-x86_64.zip`). Update `dg_gow3r_version` and
`dg_gow3r_asset_sha256` together when upgrading; the role prunes superseded
release directories and the old staged archive automatically.

## Requirements

GOW3rehooked requires the game **updated to version 1.02** (it refuses to boot
otherwise with "YOUR GAME IS NOT VERSION 1.02"). Supported dumps are the
American `CUSA01623` and European `CUSA01715` releases.

- `dg_gow3r_base_dir` — owned base dump folder containing `eboot.bin`,
  `sce_module/` and `sce_sys/`. Default: `ROMS_FINAL/ps4/CUSA01623/CUSA01623`.
  Read-only; never modified.
- If the base dump is still v01.00, the role also needs the official **v1.02
  patch FPKG** (`dg_gow3r_patch_pkg`, SHA-256 pinned) and `shadpkg` built inside
  the box (`dg_gow3r_shadpkg_bin`). It extracts the patched `eboot.bin`,
  `sce_discmap*.plt`, `sce_sys/about/right.sprx` and `param.sfo` into a private
  overlay. If `dg_gow3r_base_dir` already holds the v1.02 `eboot.bin` (matching
  `dg_gow3r_eboot_v102_sha256`), the patch PKG is not needed.

The role never writes to the NAS dump: it assembles a read-only symlink tree of
the base game in `tools/gow3-rehooked/game/` and lays only the patched files on
top, so the owned base + patch stay pristine.

## Install

From `ansible/`:

```sh
ansible-playbook install-gow3-rehooked.yml          # install / update
ansible-playbook site.yml --tags gow3_rehooked      # same via site.yml
ansible-playbook install-gow3-rehooked.yml -e dg_gow3r_revert=true   # retire
```

Override `dg_gow3r_base_dir` in `host_vars/localhost.yml` when the dump lives
elsewhere. The role stages the pinned ZIP in `ROMS_FINAL/PC/releases/`, unpacks
the AppImage once into `appdir/` (no FUSE needed, clean in-game display
restarts), seeds a maxed 4K config once, renders the launcher and desktop entry,
and verifies the v1.02 modules and runtime linkage with the launcher's
`status` (`--inspect`) probe.

## Graphics and launcher

The launcher (`~/bin/gow3-rehooked` in the box, `gaming-gow3-rehooked.desktop`
on the host) focuses DP-1, re-enters the box and runs
`appdir/AppRun.game --game-dir <game>` over XWayland (NVIDIA ICD pinned,
`__NV_PRIME_RENDER_OFFLOAD`) so Hyprland's `force_zero_scaling` gives a 1:1
3840x2160 Vulkan swapchain.

A maxed baseline is seeded **once** into `_rehooked_/settings/config.cfg`
(guarded by `.dg-gow3r-settings-v1`), so later in-game **Rehooked → Graphics**
tweaks survive reruns: 3840x2160 borderless, 120 FPS, FIFO vsync, 4x MSAA, 16x
AF, SMAA + Fast Adaptive AA, FSR 1 scaling, AOT shaders (lazy, async). Starting
in **`v0.4.0-beta`**–**`v0.4.1-beta`**, upstream also bundles native Linux **NVIDIA DLSS / DLAA**
(`_rehooked_/dlls/libnvidia-ngx-dlss.so.310.9.16`, with DLAA/DLSS crash fixes, faster DLAA, lower VSync input lag via `VK_KHR_present_wait2`, half-res particle shading, and cutscene audio sync fixes in `v0.4.1-beta`) and **AMD FSR 3.1.4**
upscaling + custom UI button textures (`_rehooked_/textures/`), which the role
syncs into `game/_rehooked_/` on upgrade alongside the refreshed AOT shader
recipes (`recipes-hash2-aes.bin`) so DLSS/DLAA can be toggled live in
**Rehooked → Graphics** on the RTX 5090.

## Saves

GOW3rehooked stores saves, settings and diagnostics under
`tools/gow3-rehooked/game/_rehooked_/` (`saves/`, `settings/`, `shader_cache/`),
registered for backup as `gow3-rehooked` in `dg_save_sets`.

Retired SpartanPort saves at `.local/share/gow3/user/savedata` are **preserved**
(still registered as `gow3-pc` in `dg_save_sets`, so `revert_guard` never
deletes them). On first launch GOW3rehooked offers to import existing shadPS4 or
SpartanPort saves, or do it later via **Options → Tools → Import saves**.
