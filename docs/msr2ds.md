# Metroid: Samus Returns — msr2ds Static Recompilation

[gminustwo/msr2ds](https://github.com/gminustwo/msr2ds) (`v2.6.0`) is a native
Linux `x86_64` static recompilation of **Metroid: Samus Returns** (Nintendo
3DS). It translates the game's ARM11 `code.bin` ahead of time into C++
(`user/msr/recomp/libmsr_aot.so`) and runs it on a native Vulkan 1.3 PICA200
renderer (with runtime `libshaderc` vertex-shader translation) and SDL3 input,
presenting the entire game on a single *Metroid Dread*-style 16:9 / ultrawide
screen with Hard Mode, Fusion Mode, and amiibo galleries unlocked from the
start, suit color customization, and 2-player local and online co-op.

## Install, Run, and Revert

```sh
cd ansible
ansible-playbook install-msr2ds.yml
# Revert (preserves saves, save states & settings via revert_guard):
ansible-playbook install-msr2ds.yml -e dg_msr2ds_revert=true
```

| Item | Path / Value |
|---|---|
| Release | `v2.6.0` (`msr2ds-2.6.0-x86_64.AppImage`, SHA256-pinned in `ansible/group_vars/all/msr2ds.yml`, staged in `ROMS_FINAL/PC/releases/`) |
| Owned 3DS dump | `EmuDeck/roms_heavy/n3ds/Metroid - Samus Returns (USA) (EnFrEs)/Metroid - Samus Returns (USA) (En,Fr,Es).cci` (`00040000001BB200`, decrypted; Europe `00040000001BFB00` and Japan `00040000001BFC00` are also supported via `dg_msr2ds_rom`) |
| Install layout | `{{ dg_box_home }}/tools/msr2ds/` — `msr2ds.AppImage`, `user/msr/recomp/libmsr_aot.so` (built headlessly offline at install time via bundled `build_module.py` + `clang++`), `user/msr/game-path.txt`, `user/msr/settings.ini`, `user/mods/{textures,game}/` |
| Launcher & menu | `{{ dg_box_home }}/bin/msr2ds` → **Metroid: Samus Returns · msr2ds** (`gaming-msr2ds.desktop`) |

### Launcher Subcommands

- `msr2ds` *(default / desktop entry)*: Focuses `DP-1`, pins the NVIDIA Vulkan
  ICD, and boots straight into *Metroid: Samus Returns* (`--direct`).
- `msr2ds launcher`: Opens the graphical `msr2ds` launcher (`--launcher`) for
  online co-op room hosting/joining, Citra/Azahar/Checkpoint save import, suit
  colors, or texture-pack management.

## Graphics & Frame-Rate Baseline (RTX 5090 / 4K 240 Hz `DP-1`)

`user/msr/settings.ini` is seeded once (`force: false`, so in-game **F1** /
**Select** menu edits survive reruns):

- **Display & Aspect**: `[native] fullscreen=true` (borderless fullscreen),
  `renderer=vulkan` (`libshaderc_shared.so.1` present on both host and box for
  native vertex-shader translation), `[General] widescreen=true`,
  `ultrawide=true`, `fill_16_10=true`, `wide_culling=true` (draws the full
  widened frustum beyond the original 3DS 5:3 viewport).
- **Resolution, AA & Sharp UI**: `[native] resolution=9` (**9× = 2160p native
  4K** internal render), `aniso=16` (**16× AF**), `filter=fsr` (AMD FidelityFX
  FSR 1 EASU + RCAS), `texture_detail=1` (full custom-texture resolution),
  `[General] fxaa=true`, `smooth_packs=true`, `sharp_ui=true` (crisp HUD,
  menus, and text at 4K). Custom Azahar-format HD texture packs can be dropped
  into `tools/msr2ds/user/mods/textures/`.
- **Frame Rate & Display-Refresh Cadence**: `[General] frame_rate=120`,
  `[native] vsync=true`, `power_saving=false`. **120 FPS** is selected
  specifically for our **240 Hz** `DP-1` display so every game frame lands on an
  exact 2:1 display refresh (upstream release note `#108` documents that
  `msr2ds` paces frames to Vulkan display present-wait and `144 FPS` cannot
  divide a `240 Hz` display evenly).
- **Built-in Unlocks**: `unlock_galleries=true`, `unlock_fusion_mode=true`, and
  `unlock_hard_mode=true` (all three amiibo/post-game modes unlocked in memory
  from the start without modifying save files).

## Gamepad Policy (8BitDo Ultimate 2)

Native **SDL3** controller support with *Metroid Dread*-inspired single-screen
ergonomics (button prompts follow the active controller automatically):

- **Left Stick**: Move Samus
- **A**: Jump *(also confirm in menus; **B** backs out in menus)*
- **X**: Shoot · **Y**: Melee Counter · **B**: Activate Aeion ability
- **LB (hold)**: Free Aim · **RB (hold)**: Missiles
- **LT**: Instant Morph Ball toggle (like *Metroid Dread*)
- **RT**: Cycle Beams (Normal / Ice / Grapple); **hold RB + RT** toggles Super Missiles
- **D-Pad**: Select Aeion ability *(can be swapped onto **Right Stick** in **Select → Controls**)*
- **Start**: Pause menu & full-width map (D-Pad navigates map toolbar & pins)
- **Select (`Back`)** *(or **F1**)*: Open/close the in-game `msr2ds` Settings, Suit Colors, Cheats & Co-op overlay (**F5 / F8** or the Game tab for quick-save / quick-load).

## Save Data (`dg_save_sets`)

Registered in `ansible/group_vars/all/backups.yml` under `msr2ds`:

- `tools/msr2ds/user/native-save` — `savedata/profile0`–`profile2` (`samus.bmssv`, `common.bmssv`, `pkprfl.bmssv`)
- `tools/msr2ds/user/msr/save-backups` — automatic pre-import / pre-loadstate save backups
- `tools/msr2ds/user/states` — `native-quick.state` (carries matching game saves)
- `file:tools/msr2ds/user/msr/settings.ini` — display, graphics, suit colors, and controller bindings

Excluded from backups: `user/msr/recomp` (rebuilt AOT library),
`user/mods/{textures,game}`, and `user/logs`.
