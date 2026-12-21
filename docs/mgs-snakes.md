# Metal Gear Solid: The Twin Snakes — Recomp (`gminustwo/mgs-snakes`)

[gminustwo/mgs-snakes](https://github.com/gminustwo/mgs-snakes) is a native PC
static recompilation of **Metal Gear Solid: The Twin Snakes** (GameCube, USA
`GGSEA4` rev 0, Disc 1 + Disc 2) running on Aurora/Vulkan + SDL3.

## Install

```sh
cd ansible && ansible-playbook install-mgs-snakes.yml
```

| Item | Path / Value |
| --- | --- |
| Release | `v1.1.4` (`TwinSnakesRecomp-v1.1.4-linux-x86_64.AppImage`, SHA256-pinned in `ansible/group_vars/all/mgs_snakes.yml`, staged in `ROMS_FINAL/PC/releases/`) |
| Owned discs | `ROMS_FINAL/gamecube/Metal Gear Solid - The Twin Snakes (USA) (Disc 1).iso` & `(Disc 2).iso` (`GGSEA4`, rev 0 — verified by the role; disc swap is automatic) |
| Install root | `{{ dg_box_home }}/tools/mgs-snakes/TwinSnakesRecomp.AppImage` |
| User data / saves | `~/.local/share/Twin Snakes Recomp/` — memory card, save states, `settings.ini`, and `input.json` backed up by `backup-saves` under `mgs-snakes` |
| Launcher | `{{ dg_box_home }}/bin/mgs-snakes` (host-side native Linux AppImage with `APPIMAGE_EXTRACT_AND_RUN=1` fallback inside the box) |
| Desktop entry | **Metal Gear Solid: The Twin Snakes (Recomp)** (`mgs-snakes.desktop`) |

## Graphics & Performance (RTX 5090 4K)

Seeded once on first install in `~/.local/share/Twin Snakes Recomp/settings.ini`
(later in-game edits via **F1** or **Back + Start** survive reruns):

- **Display**: `fullscreen=1`, `resolution=4` (4K internal EFB), `aspect=1` (true widened 16:9), `hud_edges=1`, `no_letterbox=1`
- **Quality**: `msaa=4` (4× MSAA), `anisotropy=16` (16× AF), `precompile_shaders=1`
- **Frame rate**: `fps=60` (engine ceiling — game logic is tied to 60 FPS)
- **Launcher**: `launcher=0` (boots straight to title screen; pass `--launcher` or press **F1** / **Back + Start** to open the menu)

Dolphin HD texture packs (`GGSEA4`) can be dropped into `~/.local/share/Twin Snakes Recomp/textures/GGSEA4/` or imported from the in-game menu.

## Gamepad Policy

Native SDL3 gamepad support works out of the box with the 8BitDo Ultimate 2
(Xbox button prompts via `button_prompts=auto`). Defaults to `button_layout=mgs2`
(Metal Gear Solid 2 Master Collection layout); switch to `gamecube` or rebind
any control in-game via **F1** / **Back + Start** (which also provides Psycho
Mantis port switching and memory-card options).

## Revert

```sh
cd ansible && ansible-playbook install-mgs-snakes.yml -e dg_mgs_snakes_revert=true
```

Removes the AppImage, launcher, and desktop entry while preserving discs and saves.
