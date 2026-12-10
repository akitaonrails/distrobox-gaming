# Gran Turismo 7 — KytyPS5-GT7 (parked)

[usa-ratt/KytyPS5-GT7](https://github.com/usa-ratt/KytyPS5-GT7) (the
`gt7-eqaa` branch of KytyPS5) is a PS5 **emulator** with a native Linux x86_64
build tuned for **Gran Turismo 7** (`PPSA01317`, version **01.710**).

**Status on this box: parked (2026-12-10), uninstalled.** The emulator boots
`PPSA01317` v01.710 at 4K on the RTX 5090, but upstream paused active
development on **2026-10-30**
([Issue #41](https://github.com/usa-ratt/KytyPS5-GT7/issues/41)) with race frame
rates still around **27–28 FPS** (22–40 FPS range against 11 AI cars in
performance mode). Mainline [KytyPS5/KytyPS5](https://github.com/KytyPS5/KytyPS5)
has not merged the `gt7-eqaa` performance stack (~10–15 FPS in time trials as of
December 2026), and Windows-only forks such as `Tohi-GT7` only layer external
Windows Graphics Capture (Magpie) 2× frame interpolation over the same ~25–30
FPS base simulation rate. The runtime, caches, launcher, desktop/OGM entry, and
staged release archive were removed; the owned FPKG and existing `PPSA01317`
save data remain intact for when a PS5 emulator reaches 60 FPS.

## Preserved assets & save data

- **Canonical owned FPKG:**
  `{{ dg_roms_final_root }}/ps5/Gran.Turismo.7.PS5-PPSA01317[FPKG]/UP9000-PPSA01317_00-GRANTURISMO70000.pkg`
  (`126 GiB`, FIH-format backport FPKG, magic `\x7FFIH`, unencrypted filesystem,
  `01.710.000`), plus the extracted `gt7-kyty/` folder beside it.
- **Preserved save data:**
  `{{ dg_box_home }}/tools/kytyps5/user/_SaveData` (`PPSA01317/sce_sdmemory/1000`),
  kept by `revert_guard` and still registered under `kytyps5-savedata` in
  `ansible/group_vars/all/backups.yml`.

## Reference notes for future revival

Last tested build and profile before parking:

- **Release:**
  [`KytyPS5-2026-10-28-f908636`](https://github.com/usa-ratt/KytyPS5-GT7/releases/tag/KytyPS5-2026-10-28-f908636)
  (`KytyPS5-2026-10-28-f908636-Linux-x86_64.tar.gz`,
  `sha256: 6f99b5050204371244ba1561aba7d6eadc51d91033a925fa4f15df1fbacd86a3`).
- **One-time FPKG extraction (if re-extracting from `.pkg`):**
  KytyPS5 loads a **game folder** (`eboot.bin`, `sce_module`, …) or ZArchive,
  not an FPKG. Extract with
  [pkg-to-anyps5](https://github.com/awake-devel/pkg-to-anyps5) v0.2.5
  (`~/tools/pkg-to-anyps5` in the box):

  ```sh
  pkg-to-anyps5 <pkg> <out> --jobs 16 --verbose   # ~30-60 min for 95,387 files
  ```

  Assemble `gt7-kyty/` from the two output halves (plain ELF `eboot.bin` and
  `sce_module/*.prx` from `extracted/source/`, remaining assets from
  `extracted/app0/`).
- **Tested 4K CLI profile (inside the `gaming` box):**

  ```sh
  kyty_emulator \
    --present-mode Mailbox \
    --vblank-frequency 60 \
    --screen-width 3840 \
    --screen-height 2160 \
    --fullscreen \
    --tessellation \
    --bindless \
    --shader-optimization-type Performance \
    --reflections-every 2 \
    --game "<ROMS_FINAL>/ps5/Gran.Turismo.7.PS5-PPSA01317[FPKG]/gt7-kyty"
  ```

  Tessellation is required (car bodies render broken without it); use in-game
  **performance (frame rate)** mode rather than RT mode; link `_SaveData` to
  `tools/kytyps5/user/_SaveData` so existing saves load immediately.
