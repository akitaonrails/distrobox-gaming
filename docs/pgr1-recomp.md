# Project Gotham Racing Recomp (`hk21x/pgr1-recomp`)

[hk21x/pgr1-recomp](https://github.com/hk21x/pgr1-recomp) (`v1.8`) statically
recompiles the original Xbox release of **Project Gotham Racing** into a Windows
Direct3D 11/12 program using XboxXBERecomp (the same SDK family as our
[PGR2](pgr2-recomp.md) and [NightFire](nightfire-recomp.md) roles). Starting in
`v1.4`–`v1.8`, upstream ships a self-contained ~70 MB package
(`PGR1-USA-package.zip`: `PGR1.exe` plus `compiler/` with `clang`, `lld-link`,
`xbe_recomp`, the Xbox XDK, and `PGR1.lib`) that recompiles the owned disc's
`default.xbe` into `PGR1.dll` locally in ~12 seconds — no game code is
downloaded, and no interactive GUI build or 1.4 GB source toolchain is required.

```sh
cd ansible && ansible-playbook install-pgr1-recomp.yml
```

| Item | Path / Value |
| --- | --- |
| Release | `v1.8` — `PGR1-USA-package.zip` and `PGR1Launcher.exe`, SHA256-pinned in `ansible/group_vars/all/pgr1_recomp.yml` and staged in `ROMS_FINAL/PC/releases/` |
| Owned disc | `ROMS_FINAL/xbox-iso/Project Gotham Racing (USA).iso` (SHA-256 `7798dd31…`, Title ID `4D530003`, `default.xbe` SHA-1 `0d55fff2…` = USA 1.0) |
| Install & runtime | `Games/pgr1/PGR1/play/` — `PGR1.exe`, `compiler/`, extracted `assets/` (via `scripts/xiso-extract.py`), locally compiled `PGR1.dll`, `hdd/`, `pgr1.toml`, `achievements.toml` |
| Wine prefix | `wineprefixes/pgr1` (DXVK `v3.1.1` `d3d11`/`dxgi`, Microsoft `d3dcompiler_47.dll` x64+x86, SDL-backed WineBus) |
| Launcher | `bin/pgr1-recomp` (`pgr1-recomp status` checks readiness; `pgr1-recomp --build` forces a local `PGR1.dll` recompile) |

## Why `play/assets` is extracted directly (fixing the broken Wine junction)

The old `v1.3` GUI launcher created a Windows NTFS directory junction under Wine
(`mklink /J`) pointing at a temporary `tools/pgr1-recomp/disc` folder, which left
an empty literal `'assets?'` directory in `PGR1/play/` and triggered:

> `Put the game in the assets folder: its disc image (.iso), or default.xbe with its folders beside it.`

`install_pgr1_recomp` removes `'assets?'` and the retired 2.2 GB `v1.3` build
tree, extracts `dg_pgr1_iso` directly into `Games/pgr1/PGR1/play/assets/` with
`scripts/xiso-extract.py`, verifies `default.xbe`'s SHA-1, unpacks
`PGR1-USA-package-v1.8.zip`, and headlessly compiles `PGR1.dll` while keeping
all existing saves in `hdd/`, `achievements.toml`, and `pgr1.toml`.

## Graphics & Frame-Rate Ceiling (`pgr1.toml`)

Seeded once (`force: false`; in-game **Options → RECOMP**, pause-menu **recomp**,
or **F1** edits win thereafter):

- **Resolution & Aspect:** `renderer = "d3d11"` (DXVK Vulkan on the RTX 5090),
  `display_mode = "fullscreen"` inside 3840×2160 gamescope on `DP-1`,
  `aspect = "16:9"`, `hud_width = 1` (16:9 HUD placement), `render_percent = 100`
  (~4.5× supersampled from 640×480).
- **Anti-Aliasing & Filtering:** `msaa = "msaa8"` (8× MSAA),
  `alpha_coverage = true` (smooth cut-out edges with MSAA), `anisotropic_filtering = 16`,
  `sharp_2d = true`, `sharpen = 50`. `world_textures` is deliberately kept
  `false` (upstream notes it causes hitches).
- **Frame Rate (`v1.5`–`v1.8` two-thread renderer):** `frame_rate = 120` and
  `fps_cap = 120` (`vsync = true`), running true 120 Hz simulation and rendering
  (evenly dividing `DP-1`'s 240 Hz refresh). Upstream notes replays above 60 FPS
  have not been fully checked; drop `frame_rate` to `60` in **F1 → Game** if you
  notice a replay quirk.
- **Intro video:** `skip_intro = true` (bypasses `FMV\Intro.bik`, whose video
  freezes on Wine while audio continues).

## Gamepad & Wheel Support

Native XInput via Wine's SDL-backed WineBus (`DisableHidraw=1`, `DisableInput=1`,
`Enable SDL=1`, `Map Controllers=1`). The **8BitDo Ultimate 2** (`2dc8:310b`) is
enumerated automatically as an Xbox controller with hot-plug and rumble; `v1.8`
also supports steering wheels with force feedback and H-pattern shifters (**F1 →
Wheel**).

## Save Data

Registered in `dg_save_sets` (`ansible/group_vars/all/backups.yml`) under
`pgr1-recomp`:

- `Games/pgr1/PGR1/play/hdd/E/UDATA/4d530003` — Xbox profile and career saves
- `file:Games/pgr1/PGR1/play/hdd/display.bin`
- `file:Games/pgr1/PGR1/play/achievements.toml`
- `file:Games/pgr1/PGR1/play/pgr1.toml`

Excluded: `play/assets/` (disc extract), `play/compiler/`, `play/hdd/Z/` (disc
cache), `shadercache.bin`, and logs.
