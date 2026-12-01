# Super Mario Bros. 35 — AI Edition (`bros35-ai`)

[akitaonrails/bros35-ai](https://github.com/akitaonrails/bros35-ai) (`v1.0.3` @
commit `f2abf619`) is an offline, 34-bot AI opponent fork of
[gminustwo/bros35](https://github.com/gminustwo/bros35) that brings *Super Mario
Bros. 35* (Nintendo Switch, 2020) back as a self-contained single-player
experience via AArch64-to-C static recompilation and Vulkan 1.3. All online
sign-in and external server code is replaced by an in-process `127.0.0.1`
loopback NEX/Eagle relay and 34 closed-loop real-time AI opponents (~2.5s lobby
start, all 32 courses unlocked in Course Practice, local Coin Ranking).

Launch from the menu's **Super Mario Bros. 35 (AI)** entry or run `bros35-ai`
from the host (`--play` boots straight into the game; press `F1` or `L3+R3` /
`Back+Start` / `Guide` for the overlay menu).

## Required Switch dump & keys

The role unpacks your owned *Super Mario Bros. 35* Switch base NSP (`v0` /
`v1.0.0`, Title ID `0100277011F1A000`) once into `tools/bros35-ai/data/extracted/`
(`exefs/` + `romfs/`) using `hactool` inside the `gaming` box:

- `dg_bros35_nsp`:
  `{{ dg_roms_final_root }}/switch/Super-Mario-Bros-35-Switch-NSP-Base-Game/Super Mario Bros. 35 [0100277011F1A000][v0].nsp`
  (SHA-256 `186f5b9e7d26ed236d365b8b4d104767701d0362c85d24bc64b5acdf5cf87671`)
- `dg_bros35_prod_keys`: `{{ dg_eden_data_dir }}/keys/prod.keys` (the titlekey
  is read directly from the NSP's embedded `.tik` ticket).

## Build, Rebuild & Revert

```sh
cd ansible
ansible-playbook install-bros35-ai.yml
# Revert (preserves saves, ranking.txt, and bros35.ini via revert_guard):
ansible-playbook install-bros35-ai.yml -e dg_bros35_revert=true
```

Because `akitaonrails/bros35-ai` has no prebuilt GitHub release artifacts yet,
the role stages the SHA256-pinned commit archive in
`ROMS_FINAL/PC/ports/bros35-ai/`, builds `bros35` + `bros35game.so` inside the
`gaming` distrobox (`make gen && make -j$(nproc)`), and runs the full upstream
`make check` suite (`test_condvar`, `test_local_match`, `test_ai_bots`,
`test_recomplauncher.py`) before installing into `tools/bros35-ai/app/`.

## Graphics, Frame-Rate & AI Baseline (RTX 5090 + 4K)

First install seeds `tools/bros35-ai/data/bros35.ini` (`force: false` so `F1`
menu changes survive reruns):

- **Display & Quality:** `fullscreen = 1` (focused onto `DP-1`),
  `resolution = 2160p` (native 3840×2160 internal render), `antialias = smaa`,
  `aniso = 16`, `upscaler = fsr1`, `preload_shaders = 1`, `aspect = unlocked`.
- **Frame Rate:** `frame_rate = 60`, `vsync = 1`. *Super Mario Bros. 35* and the
  60 Hz 34-bot sensor/input bridge run at the game's native 60 FPS rate (the
  upstream `Video` menu omits higher FPS options for SMB35 on purpose).
- **AI Opponents (`F1 → Gameplay → AI opponents`):** Defaults to
  `ai_difficulty = amateur` (`Amateur mix`); switchable live in-game between
  `Amateur mix`, `Casual`, `Challenging`, and `Chaotic`. Startup update checks
  are disabled (`check_updates = 0`) so upstream `bros35` checks do not prompt
  over this fork.

## Gamepad Policy

Native **SDL3** controller input inside the `gaming` distrobox:

- Plug-and-play support for the **8BitDo Ultimate 2** (`2dc8:310b`), Xbox,
  DualSense/DS4, and Switch Pro controllers with `rumble = 1` and
  `hd_rumble = 1` (`deadzone_left = 0.05`, `deadzone_right = 0.05`).
- `face_buttons = labels` makes `A` confirm in menus on Xbox-labeled pads while
  preserving positional Mario jump/run controls in gameplay; `button_icons = auto`
  matches on-screen prompts to the active controller. Open the overlay anytime
  with `L3 + R3`, `Back + Start`, `Guide`, or `F1`. Live in-match pad feel still
  needs a hands-on check.

## Save Data

Registered in `dg_save_sets` (`backups.yml`) under `bros35-ai`:

- `tools/bros35-ai/data/save` — Switch save data (level, unlocked icons, stats)
- `file:tools/bros35-ai/data/ranking.txt` — offline Coin Ranking & name card
- `file:tools/bros35-ai/data/bros35.ini` — display, AI difficulty, and bindings

Excluded from backups: `data/extracted/` (re-extracted from the NSP on rebuild),
`data/cache/` (Vulkan shader/pipeline cache), and `.cache/bros35-ai-build/`.

## 2026-12-01 update (`f2abf619`)

- Starts **35-Player Battle** on the local player's chosen course (`course_order[0]`) ahead of a shuffled bot vote rotation.
- Fixes guest `CMario` Y-origin ground alignment (`on_ground=1`), lowers live `RPC_INPUT` bot pacing to 15 ms / 3-frame demand packets, and tracks real-time enemy velocities and sliding shells.
- Upgrades RomFS tile/ceiling/pit extraction, full running high-jump sustain over 64 px pipes, 70-frame pipe unstick recovery, and persona lookahead/reaction tiers with lethal-rollout vetoes. Existing saves, `ranking.txt`, and `bros35.ini` carry over unchanged.
