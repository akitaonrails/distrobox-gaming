# KI Ultimate (Killer Instinct & Killer Instinct 2)

[BranchUnknown/ki-ultimate](https://github.com/BranchUnknown/ki-ultimate) (`v1.0.4-beta`) brings the original *Killer Instinct* (1994, v1.5d) and *Killer Instinct 2* (1996, v1.4) arcade boards together into a single native WebGL2 crossover game. It translates both MIPS R4600 arcade programs to JavaScript (`js/engine/gen/ki1.js` and `ki2.js`) for classic arcade ladders and pairs them with the crossover **Ultimate** engine (Ultimate Ladder, Rift Invasions, Rift Collapse, Survival, Training Dojo, Palette Studio, Replays, Local Versus/Tournament, and online matchmaking/leaderboards).

## Architecture on Linux

- **Staged upstream payload (`AUTO`)**: `KI-Ultimate-v1.0.4-beta-Linux-alpha.sh` (`SHA256: 06d651123c63378612a76c22d18248a5c7219c23a6e703da40712b62ace4f2bd`) is staged in `{{ dg_roms_final_root }}/PC/releases/` and unpacked to `{{ dg_box_home }}/tools/ki-ultimate/ki-ultimate`.
- **Owned MAME assets (`MANUAL`)**:
  - `dg_ki_ultimate_kinst_zip` (`{{ dg_roms_final_root }}/arcade/mame/kinst.zip` — Killer Instinct v1.5d; legacy MAME `u98-l15d` and modern `ki-l15d.u98` are both accepted and SHA1-verified against `607394d4ba1713f38c2cb5159303cace9cde991e`)
  - `dg_ki_ultimate_kinst2_zip` (`{{ dg_roms_final_root }}/arcade/mame/kinst2.zip` — Killer Instinct 2 v1.4)
  - `dg_ki_ultimate_kinst_chd` (`{{ dg_roms_final_root }}/mame-2003-plus-reference-set/roms/kinst/kinst.chd` — 131,076,608-byte raw image)
  - `dg_ki_ultimate_kinst2_chd` (`{{ dg_roms_final_root }}/mame-2003-plus-reference-set/roms/kinst2/kinst2.chd` — 457,673,216-byte raw image)
- **Headless arcade data build**: Inside the `gaming` distrobox, `tools/release/build-data.js` runs across all CPU threads using `chdman` (`mame-tools`), `nodejs`, `python` (`pillow` + `numpy`), and a disposable `WINEDEBUG=-all` Wine wrapper around bundled `DCSExplorer.exe` so full KI1 + KI2 DCS arcade music and sound effects are extracted into `{{ dg_box_home }}/tools/ki-ultimate/ki-arcade/`. (Upstream `build-data.js` line 125 checks `!f.includes('/data/')` against the *full* source path rather than relative path, which skips copying `tools/arcade/*` when installed under `/mnt/data/...`; the role pre-stages `ki-arcade/tools/` cleanly without modifying any packaged release files.)
- **Native host runtime (zero Wine at play time)**: `{{ dg_box_home }}/bin/ki-ultimate` starts `node tools/dev-server.js` on `127.0.0.1:18643` and opens `/usr/lib/chromium/chromium` in `--app` + `--start-fullscreen` mode against a dedicated `--user-data-dir` (`{{ dg_box_home }}/tools/ki-ultimate/browser-profile`), shutting the localhost server down automatically when the game window closes.

## Install & Revert

```sh
cd ansible
ansible-playbook install-ki-ultimate.yml

# Uninstall program & rebuilt arcade data while keeping player progress/replays:
ansible-playbook install-ki-ultimate.yml -e dg_ki_ultimate_revert=true
```

## Graphics Configuration (RTX 5090 · 4K 240 Hz)

Pre-seeded once into `browser-profile` `localStorage` (`dg_ki_ultimate_*` in `ansible/group_vars/all/ki_ultimate.yml`; subsequent in-game edits are preserved):

| Setting | Seeded value | Notes |
|---|---|---|
| **Resolution** (`kiu.renderScale`) | `2` (`2x Capped 4k`) | Pins the WebGL2 framebuffer at full `3840×2160` ceiling (`main.js` `fit()`). |
| **Smoothing Filter** (`kiu.filter`) | `3` (`Edge Smooth`) | Premultiplied pixel-footprint + bilateral sprite filter (`gl.js`). Switchable in **Options › Display › Graphics** (`Off`, `Surface Smooth`, `Soft`, `Edge Smooth`). |
| **Edge Smoothing (MSAA)** (`kiu.msaa`) | `on` | Multisampled sprite quad edges. |
| **GPU / RAM Caches** (`kiu.cache.gpu`, `kiu.cache.ram`) | `1024 MB` / `2048 MB` | Highest cache tiers so fighter costumes, stage packs, and finishers stay resident without mid-fight eviction. |
| **Rendering Cadence** (`kiu.renderFPS`) | `0` (`Display rate`) | Redraws on every monitor refresh (240 Hz) while deterministic fighting logic runs at exact 60 Hz (`GL.steps` paces menu/backdrop VFX independently of refresh rate). |
| **Widescreen (Beta)** (`kiu.widescreen`) | `1` (`On`) | Reconstructs true 16:9 side views from neighboring arcade stage camera frames during Ultimate fights without stretching or altering hitboxes/replays/netplay. |
| **Display Style** (`kiu.videoEffect`, `kiu.arcadeFrame`, `kiu.contrast`, `kiu.brightness`) | `Modern` (`off`, bezel `off`, `normal`, `100%`) | Crisp 4K unobstructed view; switch to **Arcade** (scanlines / CRT mask + cabinet bezel) anytime in **Options › Display**. |
| **Start in Fullscreen** (`kiu.startFullscreen`) | `1` (`On`) | Paired with Chromium `--start-fullscreen` (`F11` toggles anytime). |
| **Slowdown Guard** (`kiu.perfGuard`) | `off` | Prevents momentary workspace/focus switches from auto-suspending stage weather. |

## Controller Support (8BitDo Ultimate 2)

Chromium's native W3C Gamepad API enumerates the **8BitDo Ultimate 2** (`2dc8:310b`) directly on the host. Pre-seeded to the **Modern** 6-button fighting layout with `UI Buttons: Detect` (`Xbox` prompts):

| Input | Action |
|---|---|
| **Left Stick / D-Pad** | Movement |
| **X / Y / RB** | Quick (Light) / Medium / Fierce (Heavy) Punch |
| **A / B / RT** | Quick (Light) / Medium / Fierce (Heavy) Kick |
| **LT** | Easy Finisher · Ultra |
| **LB** | Easy Finisher · Ultimate |
| **Right Stick Up / Right / Down / Left** | Easy Finisher · Humiliation / No Mercy 1 / 2 / 3 |
| **Menu (`Start`)** | Pause / Menu |
| **View (`Select`) / R3** | Select / Arcade Start / Taunt |
| **L3** | Combo Assist (when Simplified Combat is enabled) |

Additional presets (**SNES Style**, **Guided Setup**, **Easy Reach**, **Easy Reach 2**, and 2-player **Controller Assignment**) are available in-game under **Options › Controls**.

## Save Data & Backups

All player progression (`kiu.arcade.v1`, `kiu.meta.v1`, `kiu.vaultUnlocks`, Rift Shards, controller mappings, display preferences) and IndexedDB databases (saved/starred match **Replays** and custom **Themes**/audio) live in the isolated Chromium profile and are registered under `ki-ultimate` in `ansible/group_vars/all/backups.yml`:

- `tools/ki-ultimate/browser-profile/Default/Local Storage`
- `tools/ki-ultimate/browser-profile/Default/IndexedDB`

Browser HTTP/GPU shader caches and the ~2+ GB rebuildable `ki-arcade/` extraction tree are excluded from backups.
