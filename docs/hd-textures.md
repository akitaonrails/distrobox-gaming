# HD texture packs (Dolphin + Azahar)

Optional Ansible flow that takes the HD texture zips you keep on the
NAS, extracts just the texture subtree (skipping the bundled
Windows-portable-emulator install each pack ships with), and symlinks
the per-game-ID dirs into the emulators' user data trees inside the
gaming distrobox.

Twilight Princess is handled separately by `install-dusk.yml` — the
Henriko ZTP "PC Edition" pack targets the Dusk PC port, not Dolphin.

> ⚠️ **The Azahar (3DS) packs are currently DISABLED** — they do not load
> on this box's Azahar build (texture-hash-scheme mismatch, re-verified on
> Azahar 2126.0; see the "Known issue" section below). Only the **Dolphin**
> packs are active. The Azahar entries are kept commented in
> `hd_textures.yml` and listed below for reference / future re-enable.

```sh
ansible-playbook install-hd-textures.yml
```

## Source: Henriko Magnifico's Public Portal (AUTO)

All Henriko Magnifico 4K packs managed here are downloaded and SHA256-verified
automatically from his public download portal:

  https://portal.henrikomagnifico.dev/  (`https://download.henrikomagnifico.dev`)

(Early-access releases remain locked on
[Patreon](https://www.patreon.com/cw/henrikomagnifico) until their public unlock
date; `python3 scripts/check-henriko-textures.py` notes early-access versions
informationally and flags `OUTDATED` or `NEW_PACK` as soon as a public release
lands.)

Canonical archives are staged in `{{ dg_roms_final_root }}/PC/mods/Henrico Magnifico/`
(`dg_henriko_mods_dir`) and symlinked into `{{ dg_hd_dolphin_archive_root }}` /
`{{ dg_hd_azahar_archive_root }}`. Most archives bundle a Windows-portable
emulator wrapper around `(User/)?Load/Textures/<id>/`; the role's
`unzip_pattern` extracts only the texture subtree into
`extracted/<slug>/` with a versioned `.dg-extracted-<version>` marker.

## Storage model

```
NAS (canonical):
  {{ dg_roms_final_root }}/PC/mods/Henrico Magnifico/
    *.zip                                  ← SHA256-verified portal archives (AUTO)
  {{ dg_external_games_root }}/HD-textures/dolphin-textures/
    *.zip                                  ← symlinks to canonical archives above
    extracted/<pack-slug>/                 ← unpacked texture tree (NAS-resident)
      .dg-extracted-<version>
      <wrapper-dir>/(User/)?Load/Textures/<GAMEID>/...
  {{ dg_external_games_root }}/HD-textures/citra-textures/
    *.zip                                  ← symlinks to canonical 3DS archives

Box (inside the distrobox):
  ~/.local/share/dolphin-emu/Load/Textures/<GAMEID>  → symlink to NAS
  ~/.local/share/azahar-emu/load/textures/<TITLEID>  → symlink to NAS (currently disabled)
```

Symlinks (rather than copies) keep multi-GB texture data off the
NVMe; the kernel page cache absorbs the NFS read latency after the
first time each texture is touched.

## Per-pack catalog

| Pack | Version | Target | Game IDs |
|---|---|---|---|
| Luigi's Mansion 4K | `v1.1.0b` | Dolphin | `GLM` |
| Super Mario Sunshine 4K | `v2.0c` | Dolphin | `GMS` |
| Skyward Sword 4K (Dolphin Version) | `v1.1.0` | Dolphin | `SOU` |
| Wind Waker 4K | `v1.0.0d` | Dolphin | `GZL` |
| Twilight Princess 4K (Dolphin Edition) | `v4.0d` | Dolphin | `GZ2` |
| Pikmin 4K | `v2.0a` | Dolphin | `GPI` |
| Pikmin 2 4K | `v1.5.0a` | Dolphin | `GPV` |
| Wii Sports 4K | `v1.0.1b` | Dolphin | `RSP` |
| Twilight Princess 4K (Dusklight PC Edition) | `v4.0d` | Dusklight (`install-dusk.yml`) | `GZ2` |
| Ocarina of Time 3D 4K | `v6.0d` | Staged on NAS (Azahar disabled; `pack.json` still `use_new_hash: false`) | `0004000000033400`, `033500`, `033600` |
| Majora's Mask 3D 4K | `v3.0b` | Staged on NAS (Azahar disabled) | `00040000000D6E00`, `0004000000125500`, `125600` |
| A Link Between Worlds 4K | `v2.0b` | Staged on NAS (Azahar disabled) | `00040000000EC200`, `EC300`, `EC400` |
| Super Mario 3D Land 4K | `v1.2.0b` | Staged on NAS (Azahar disabled) | `0004000000053F00`, `054000` |
| Skyward Sword 4K (Switch SS HD) | `v1.1.0c` | Staged on NAS (Ryujinx `tex2d_` fork format) | `01002DA013484000` |
| Super Mario Eclipse HD v5.0.0 † | `v5.0.0` | Dolphin (manual NAS extract) | `GMSE04` |

† Not from Henriko's Patreon — this one is the community
`iZePlayzYT/SuperMarioEclipse-TexturePacks` v5.0.0 (9.2 GB Dropbox download),
for the Super Mario Eclipse romhack ISO built in `docs/nkit-to-redump.md`. Same
NAS-extracted + symlinked layout as the rest; `GMSE04` is Eclipse's disc ID.

Dolphin's 3-char IDs are "match-any-region" — Dolphin matches the
prefix against the full 6-char `<GameID><Region><Maker>` form of the
running disc. Azahar uses Citra's full 16-hex TitleID, but Henriko's
packs only populate one region's dir (the other region dirs in the
zip are 0-file placeholders, see below).

## "Populated dir" symlink strategy (Azahar)

Each Henriko Azahar pack only ships actual textures for **one region**
(typically the maintainer's primary build); the other region dirs in
the zip are empty placeholders. Which region is populated is
inconsistent across packs:

| Pack | Populated region |
|---|---|
| OoT3D | `0004000000033500` |
| MM3D  | `0004000000125500` |
| ALBW  | `00040000000EC300` |
| SM3DL | `0004000000054000` |

The role detects the most-populated dir per pack (by file count) and
points **every** region TitleID's symlink at that single dir. Texture
lookup inside Citra/Azahar is hash-keyed on the runtime texture
contents — not on TitleID matching — so once the emulator opens its
`load/textures/<your-runtime-TitleID>/` dir, the hashes match
regardless of which region the pack was authored for.

Without this collapse, dumps that didn't happen to match the
maintainer's region would silently fail to load (the symlink resolved
to an empty placeholder dir).

## Per-emulator enable knobs

- **Dolphin** — `~/.config/dolphin-emu/GFX.ini` already has
  `HiresTextures = True` + `CacheHiresTextures = True`. Nothing for
  the role to flip.

- **Azahar** — texture toggles live in `[Utility]` in
  `~/.config/azahar-emu/qt-config.ini` (Citra/Azahar convention) —
  **not** `[Renderer]`. The role:

  - Writes to `[Utility]`:
    - `custom_textures = true` — enable replacement
    - `preload_textures = false` — see below
    - `async_custom_loading = true` — non-blocking load on first
      texture encounter
  - Scrubs any stale duplicates these keys may have left in
    `[Renderer]` (earlier role versions wrote there by mistake, and
    Azahar reads them from `[Utility]`).

  These flips only happen when at least one Azahar pack symlink
  actually landed under `dg_hd_azahar_textures_dir`; re-runs without
  packs leave the config untouched.

## Why `preload_textures = false`

The 4K Zelda packs are 3+ GB each (3.6 GB for OoT3D, 3.4 GB for MM3D).
With `preload_textures = true`, Azahar tries to load every PNG into
memory at game start; on the 4K packs this either takes minutes or
deadlocks Azahar at a black screen after the progress bar finishes
(VRAM/RAM ceiling, depending on driver and pack).

`preload_textures = false` + `async_custom_loading = true` makes
Azahar stream textures on-demand — small one-time stutter the first
time the game touches each texture, then cached for the session. This
is the trade-off that actually works for these pack sizes.

The Super Mario 3D Land pack is small enough (161 MB) that
preload would work fine for it, but the role uses one global setting
across all Azahar packs.

## Idempotency & Update Checks

- Extraction is skipped per-pack when `<pack-extract-dir>/.dg-extracted-<version>`
  exists. Bumping `version` in `hd_textures.yml` wipes the old `<pack-extract-dir>`
  and re-extracts the new archive cleanly.
- Symlinks use `state: link, force: true` — Ansible only marks them
  changed when the target actually differs.
- Azahar's `ini_file` calls use `no_extra_spaces: true` so re-runs
  don't churn the file fighting against Qt's no-spaces format.
- Run `python3 scripts/check-henriko-textures.py` during routine box updates to
  detect newly published versions or packs on `portal.henrikomagnifico.dev`.

## Known issue — Henriko's Azahar packs don't load (DISABLED)

The four Azahar packs (OoT3D 5.0a, MM3D 3.0b, ALBW 2.0b, SM3DL 1.2.0b)
do **not** replace textures on this box, so they remain in
`dg_henriko_staged_only_packs` in `group_vars/all/hd_textures.yml` (staged on
the NAS and monitored by `check-henriko-textures.py`, but not linked into
Azahar). The live symlinks were removed and
`custom_textures` was set back to `false` on 2026-08-12 (and `pack.json` in
`OOT3D 4K 5.0a` still ships `"use_new_hash": false`).

**Re-verified 2026-08-12 on Azahar 2125.1.3** (user launched OoT3D EUR
and MM3D EUR — screenshot showed vanilla, low-res rendering). The log
is unambiguous: everything is wired correctly but the hashes don't
match.

- The `load/textures/<TitleID>/` symlink was present and populated
  (MM3D EUR `0004000000125500`: 1624 PNGs) and `custom_textures=true`.
- Azahar's custom-texture manager IS active and computing runtime
  hashes; it just can't resolve them:
  `custom_tex_manager.cpp:GetMaterial: Unable to find replacement for
  surface with hash 2C5190F3C3A8FB43` (every surface, same story).
- **0** of the logged runtime hashes exist in *any* pack filename.

**Root cause — texture-hash-scheme mismatch.** The packs ship
`pack.json` with `"use_new_hash": false` — their filenames encode the
**legacy** Citra hash. Azahar 2125.1.3 computes a different runtime
hash and does not resolve the old-hash files. This matches the earlier
(May 2026) finding that 0 of N runtime-dumped hashes appear in the
pack, across multiple ROM revisions.

**Not fixable on this box.** There is no user-facing Azahar setting to
switch the hash scheme, and re-hashing 8000+ upscaled textures is
infeasible. The only workarounds would be downgrading to an old Citra
build (would break the working 3DS setup) or Henriko shipping
`use_new_hash: true` packs. The commented entries in `hd_textures.yml`
preserve the TitleIDs/versions so re-enabling is trivial if that ever
happens.

**What works for these games today**: the Ansible setup still gives
you the games running at 4× internal resolution via Azahar's
`resolution_factor`, anisotropic filtering, and the anime4k texture
filter. That alone gives a substantial sharpness boost over native
400×240, just without the hand-painted Henriko textures.

## Caveats

- The `unzip_pattern: "*/Load/Textures/*"` (or `*/load/textures/*` for
  Azahar) filter pulls only the texture subtree — about 1/3 of the
  archive size on average.
- If a pack's Wii/GameCube ID is `RVZ`/`WBFS`-only on your disc dump
  (e.g. Dolphin recognises the dump but its game ID enumeration
  differs), the symlink target won't load. Verify by launching the
  game in Dolphin and checking `~/.local/share/dolphin-emu/Logs/`
  for "loaded N hires textures" messages.
- Storage cost on NVMe is zero (all symlinks); NAS cost is the
  unpacked footprint of the texture subtrees (~12–16 GB total
  across all 8 packs).
- If you switch the SDL controller GUID for Azahar's bindings (or use
  a different pad), the `dg_azahar_controller_guid` in
  `group_vars/all/azahar.yml` is the override knob — that's an Azahar
  concern, not a textures concern, but they share the same qt-config.
