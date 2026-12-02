# Dusk — Twilight Princess reimplementation

Release sweep 2026-10-23: the latest Linux AppImage is [v2.0.3](https://github.com/TwilitRealm/dusklight/releases/tag/v2.0.3), SHA256 `87ec251963c984ad2b3ac075281431d2221db2297dc19f2ab5daad92e969fc06`. The role keeps the owned Twilight Princess image and user files while refreshing the executable.

[Dusk](https://github.com/TwilitRealm/dusklight) (formerly `dusk`) is an open-source
reverse-engineered reimplementation of *The Legend of Zelda:
Twilight Princess* (GameCube). Runs natively on Linux as a single
AppImage, uses Vulkan (RTX 5090 + NVIDIA proprietary driver works
fine), and supports higher resolutions / framerates than the
original GameCube target. You provide your own legally-dumped disc
image.

This entry is **optional** — not in `site.yml`. Run it explicitly:

```sh
cd ansible
ansible-playbook install-dusk.yml
```

After its first launch creates `config.json`, run
`ansible-playbook configure-pc-ports.yml` once for fullscreen on the 4K display.
The existing Auto internal resolution, unlimited frame interpolation, 240 FPS
cap and native controller settings are preserved.

## What the playbook does

1. Hits GitHub's latest-release API for `TwilitRealm/dusklight`, picks
   the Linux x86_64 AppImage asset.
2. Downloads it to `tools/dusk/Dusk.AppImage` inside the box home.
3. Deploys a `dusk` wrapper at `~/bin/dusk` (the box's `~/bin` is
   on PATH for interactive zsh).
4. Walks the configured ROM search paths
   (`dg_rom_heavy_root/gc`, `dg_roms_final_root/gc` by default) for
   any Twilight Princess disc image (`.iso .gcm .gcz .ciso .rvz`).
5. For raw `.iso`/`.gcm` matches, computes SHA-1 and reports whether
   it matches Dusk's accepted GameCube USA / EUR hashes.
6. For compressed `.rvz`/`.gcz` matches, prints a ready-to-run
   `dolphin-tool convert` command for the conversion to raw ISO.

## Supported game dumps (raw ISO SHA-1)

| Region | SHA-1 |
|---|---|
| GameCube USA (NTSC-U) | `75edd3ddff41f125d1b4ce1a40378f1b565519e7` |
| GameCube EUR (PAL) | `2601822a488eeb86fb89db16ca8f29c2c953e1ca` |

Wii versions of Twilight Princess are **not** supported by Dusk yet.

## Disc image format

Dusk wants **raw GameCube ISO** (`.iso` / `.gcm`). If your dump is in
Dolphin's compressed `.rvz` or `.gcz` container, the playbook prints
the exact `dolphin-tool convert` command to produce a raw ISO
alongside it (no re-dump from disc needed; the conversion is
lossless and the resulting ISO will match the official SHA-1).

Example (the playbook prints the matching one for your specific
discovered file):

```sh
distrobox enter gaming -- dolphin-tool convert \
  -i "/path/to/Twilight Princess (USA).rvz" \
  -o "/path/to/Twilight Princess (USA).iso" \
  -f iso
```

`dolphin-tool` ships with the `dolphin-emu` package which is already
installed in the gaming distrobox.

## Launch

```sh
distrobox enter gaming -- dusk
# or, from an interactive box shell:
distrobox enter gaming
dusk
```

Dusk opens its launcher window. First time:

1. **Select Disc Image** → point at the raw `.iso` you converted
   (or had originally).
2. **Play**.

Dusk caches the choice; subsequent launches skip straight to game.

## HD texture pack (optional)

Dusk reuses Dolphin's HiResTexture format
(`tex1_WxH_<hash>_<format>.dds`) and scans `texture_replacements/GZ2/`
**recursively** (subfolders are fine), `GZ2` being Twilight Princess's
GameCube game ID. The active pack is **Henriko Magnifico's ZTP 4K
`4.0d` "PC Edition"** — a re-master covering all 9 provinces plus
Characters/Bosses/Link/UI/Universal (1,381 surfaces; ~1,300 overlap the
old 3.0c, +81 new, mip chains dropped for the GPU to regenerate).

`dg_dusk_textures_archive` (in `ansible/group_vars/all/dusk.yml`) is
automatically downloaded and SHA256-verified from
[portal.henrikomagnifico.dev](https://portal.henrikomagnifico.dev/) into
`ROMS_FINAL/PC/mods/Henrico Magnifico/` (alongside the optional `ZTP 4K XBOX +
PS UI Buttons Addon (PC, v1.0b).zip`), and `dg_dusk_textures_version` (`v4.0d`)
is checked during routine sweeps by `python3 scripts/check-henriko-textures.py`.
Running:

```
ansible-playbook install-dusk.yml
```

unpacks it into (inside the gaming distrobox):

```
~/.local/share/TwilitRealm/Dusklight/texture_replacements/GZ2/
```

**Layout normalisation + version bumps.** Releases ship different
layouts — 4.x "PC Edition" wraps its area folders in one top dir
(`HenrikosTP4K_<ver>_4K/`), while 3.0c shipped `GZ2/` at the top. The
role relocates whatever it finds into `GZ2/`. Idempotency is a
**version-stamped marker** (`texture_replacements/.dg-ztp-<version>`):
re-runs skip the multi-GB unzip, but **bumping
`dg_dusk_textures_version`** makes the role wipe the old `GZ2/` and
re-extract the new pack cleanly. Dusk auto-loads it at launch; no
in-game toggle required.

The role surfaces a missing-archive notice instead of failing when no
zip is staged, so this entire branch is opt-in.

## Caveats

- The conversion step is one-time per disc image; keep the raw ISO
  beside the original `.rvz` and Dolphin will still pick up the
  `.rvz` for normal GameCube emulation (Dolphin handles both).
- Dusk is active development; the binary's UI / settings layout can
  shift between releases. The role pins to "latest" so re-running
  picks up the newest build.
- Some Steam-Proton-class apps shell out to `open <url>` for
  hyperlinks; if Dusk does so (release-note popups, update checks),
  the `open` shim already deployed by `seed_configs` routes it
  through the host's browser via `org.freedesktop.portal.OpenURI`.
- No anti-cheat to worry about — Dusk is single-player only.
