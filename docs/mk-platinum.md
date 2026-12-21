# Mortal Kombat Platinum

[VistaLargaGames/Mortal-Kombat-Platinum](https://github.com/VistaLargaGames/Mortal-Kombat-Platinum) (`v2026.12.20.4`) pairs the original 1992 Midway T-Unit *Mortal Kombat* (revision 5.0) combat engine (`libdiamond_linux.so`) with HD fighters (all seven original fighters plus playable **Reptile**), rebuilt 16:9 / 21:9 / 32:9 widescreen & ultrawide arenas in **Godot 4.7.2**, two finishers per fighter + stage fatalities (*The Pit*, *Pit Bottom*, *Warrior Shrine*, *Goro's Lair*), *Test Your Might*, practice mode, switchable Arcade / Genesis Rev A beta soundtracks, 2-gamepad Local VS, and Epic Online Services cross-platform Online VS (`Random Battle`, `Host Room`, `Join Room`).

## Architecture & Assets

- **Staged upstream Linux tarball (`AUTO`)**: `Mortal-Kombat-Platinum-v2026.12.20.4-Linux-x86_64.tar.gz` (`SHA256: 34b9592422f99a40a216ed0074c64215788d336ec277cdc17c6e17b213356ab5`) staged in `{{ dg_roms_final_root }}/PC/releases/` and unpacked to `{{ dg_box_home }}/tools/mk-platinum/app/`.
- **Owned MAME ROM set (`MANUAL`)**: `dg_mk_platinum_rom` (`{{ dg_roms_final_root }}/mame-2003-plus-reference-set/roms/mk.zip`). All 17 Midway T-Unit revision 5.0 chips (`mks-u3.rom`, `mks-u12.rom`, `mks-u13.rom`, `mkt-ug12..22.bin`, `mkt-uj12..22.bin`) are verified by exact chip size at install time and symlinked to both `app/roms/mk.zip` and `user://mk.zip`. (Note: split/artwork zips such as `arcade/mame/mk.zip` containing only `mk.lay`/`mk.png` are rejected by the 17-chip preflight.)
- **Native host execution (zero Wine)**: `{{ dg_box_home }}/bin/mk-platinum` runs `Platinum.x86_64` directly on the host GPU with `XDG_DATA_HOME={{ dg_box_home }}/tools/mk-platinum/userdata`, giving direct RTX 5090 OpenGL 3.3 rendering, direct host evdev/udev gamepad hot-plug & rumble, and un-NATed Epic Online Services P2P matchmaking.

## Install & Revert

```sh
cd ansible
ansible-playbook install-mk-platinum.yml

# Uninstall program files while preserving user settings (lazarus.cfg):
ansible-playbook install-mk-platinum.yml -e dg_mk_platinum_revert=true
```

## Graphics Configuration (RTX 5090 · 4K 240 Hz)

Configured via `{{ dg_box_home }}/tools/mk-platinum/app/override.cfg` (`dg_mk_platinum_*` in `ansible/group_vars/all/mk_platinum.yml`):

| Setting | Value | Notes |
|---|---|---|
| **Window Mode** (`window/size/mode`) | `3` (`Fullscreen`) | Borderless fullscreen at native `3840×2160` 4K (`F11` toggles fullscreen/windowed anytime). Godot `stretch/mode` stays `disabled` so HD fighter sheets and rebuilt arenas (`diamond.gdshader`, `learned.gdshader`, `resolve.gdshader`, `wide/arena.gdshader`) render at native pixel resolution and extend seamlessly to 16:9 / 21:9 / 32:9. |
| **Frame Pacing** (`max_fps` + `vsync_mode`) | `60 FPS` + `VSync Enabled` | Preserves the Midway T-Unit arcade board's deterministic 60 Hz combat & online rollback cadence with tear-free presentation on 240 Hz. |
| **Anti-Aliasing** (`msaa_2d`, `msaa_3d`) | `3` (`8× MSAA`) | Highest Godot 4 MSAA tier across 2D fighter/arena layers and 3D rim/arena meshes. |
| **Anisotropic Filtering** (`anisotropic_filtering_level`) | `4` (`16× AF`) | Highest texture anisotropy tier on perspective arena floors & walls. |
| **In-Game Options** (**Options**) | `Dynamic Zoom: On`, `Select/Game Voices: New`, `Border Effects: On`, `Music: Arcade` | Switchable in-game (`Options → Music` toggles between original **Arcade** and the 16-track **Genesis** Rev A beta soundtrack). |

## Controller Support (8BitDo Ultimate 2)

Godot 4.7.2 + `Lazarus` (`lazarus.gd`) natively recognizes `8bitdo` / `xinput` controllers on Linux with vibration and automatic 2-gamepad Local VS slot assignment (disconnecting a pad pauses the match until reconnected):

| Input | Action |
|---|---|
| **Left Stick / D-Pad** | Move, jump, crouch |
| **X (West) / Y (North)** | High Punch / High Kick |
| **A (South) / B (East)** | Low Punch / Low Kick |
| **LB / RB / LT / RT** | Block |
| **Menu (`Start`)** | Start |
| **View (`Back / Select`)** | Pause / Options |

## Save Data & Backups

User settings and audio/music preferences (`lazarus.cfg`) live under `{{ dg_box_home }}/tools/mk-platinum/userdata/godot/app_userdata/Mortal Kombat Platinum/` and are registered in `ansible/group_vars/all/backups.yml` (`file:tools/mk-platinum/userdata/godot/app_userdata/Mortal Kombat Platinum/lazarus.cfg`), excluding logs, `eosg-cache/`, and the symlinked `mk.zip`.
