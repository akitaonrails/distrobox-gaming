# ES-DE Startup & NAS Scan Optimization

ES-DE rescans every configured ROM directory on launch (`ParseGamelistOnly=false`
by default in `ansible/group_vars/all/main.yml`) so newly dropped ROMs appear
automatically without manual steps.

Over an NFSv4-mounted library, recursively walking extracted non-ROM folders can
turn a few-second startup into a two-minute stall (for example, the 306,916-file
`UltraTears-TOTK-1.4.3-dump` folder under `switch/`, 59,600+ asset files under
unpacked Xbox 360 titles, and 37,400+ asset files under unpacked PS4 `CUSA*`
titles previously added ~123 seconds of NFS `stat()` traffic and indexed
internal `.lua.bin` / `$SystemUpdate/*.xex` files as fake games).

## 1. Automatic `noload.txt` Directory Pruning (`configure_esde`, default on)

`ansible/roles/configure_esde/tasks/optimize-scan.yml` runs
`esde-optimize-scan.py` automatically whenever `configure_esde` runs
(`site.yml --tags esde` or `reset-configs.yml --tags esde`):

- **Extracted recomp dumps (`dg_esde_noload_dirs` in `group_vars/all/esde.yml`)**:
  Places `noload.txt` inside non-emulator recomp dumps stored under an ES-DE ROM
  tree (such as `{{ dg_ut_dump_dir }}`, also written by `install_ultratears`).
  ES-DE skips any folder containing `noload.txt` immediately during
  `SystemData::populateFolder()`.
- **Unpacked multi-file game directories (`dg_esde_unpacked_title_markers`)**:
  For `xbox360/<Title>/` folders containing `default.xex` and `ps4/<CUSA>/`
  folders containing `eboot.bin`, places `noload.txt` in every immediate asset
  subdirectory (`Media/`, `_post_boot_*/`, `dvdroot_ps4/`, `data/`, `scripts/`,
  etc.). The top-level `default.xex` / `eboot.bin` stays discoverable and
  playable while tens of thousands of asset files — and bogus internal
  `$SystemUpdate/*.xex` or `*.lua.bin` entries — are skipped.
- **Scraper art & NAS thumbnail folders (`dg_esde_noload_nonrom_subdirs`)**:
  Places `noload.txt` in `<system>/{media,images,@eaDir}` (and nested
  `<GameDir>/@eaDir`), while `media-symlinks.yml` continues bridging artwork
  into `ES-DE/downloaded_media/`.
- **Hidden-file skipping & orphan gamelist pruning**:
  When ES-DE is closed, `configure_esde` enforces `ShowHiddenFiles=false`
  (`dg_esde_show_hidden_files: false`) and prunes missing or newly
  `noload.txt`-excluded entries from `ES-DE/gamelists/<system>/gamelist.xml`
  (preserving `<alternativeEmulator>`, play counts, timestamps, favorites, and
  scraped metadata, with a rolling backup in `ES-DE/gamelists/.backups/`).

Together, this cuts the live startup scan by ~99% (`~415k -> ~4.3k` entries)
while keeping `ParseGamelistOnly=false` so newly added ROMs still show up
automatically.

## 2. Optional Gamelist-Cache-Only Mode (`dg_esde_parse_gamelist_only: true`)

If you want ES-DE to skip filesystem scanning completely and load solely from
cached `gamelist.xml` files:

1. Close ES-DE (it rewrites `es_settings.xml` on exit).
2. Set `dg_esde_parse_gamelist_only: true` in `host_vars/localhost.yml`.
3. Apply:
   ```sh
   cd ansible
   ansible-playbook reset-configs.yml --tags esde
   ```

Trade-off: with `ParseGamelistOnly` enabled, **newly added ROMs will not appear**
until you run `esde-rescan` inside the `gaming` box (or via
`distrobox-enter -n gaming -- esde-rescan`), which temporarily enables scanning
for one session and restores `ParseGamelistOnly=true` when you exit ES-DE.
