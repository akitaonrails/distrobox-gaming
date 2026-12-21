# Ship of Harkinian

This installs the official HarbourMasters Shipwright Linux AppImage for
Ship of Harkinian, rather than building from source or using AUR packages.

## Pins

- Release: `9.3.3` / `Dewey Delta`
- Repository: <https://github.com/HarbourMasters/Shipwright.git>
- Asset: `SoH-Dewey-Delta.appimage`
- Asset SHA256: `31f2acdb490b4655c7de48238bd968ed5c45ec8bb998fce15355b606d37b1eb2`
- HD pack: `oot-reloaded-v11.0.0-soh-o2r-hd.7z`
- HD pack SHA256: `a6a551e880739de7f5313888f6cf4eea2eb9d2f04274697fe8ad524ea3c30161`

## Install

Run from `ansible/`:

```sh
ansible-playbook install-ship-of-harkinian.yml
```

The role is also available from the full site playbook as an opt-in tag:

```sh
ansible-playbook site.yml --tags ship_of_harkinian
```

## ROM and hash notes

The default ROM source is:

```text
{{ dg_rom_mid_root }}/n64/originals/Legend of Zelda, The - Ocarina of Time (USA) (Rev B).n64
```

The role accepts standard N64 byte orders, converts the local `.n64` source to a
canonical big-endian z64 copy, and verifies the Ocarina of Time USA Rev B (v1.2)
SHA1 before launching:

```text
41b3bdc48d98c48529219919015a1af22f5057c2
```

## Installed layout

- Cache: `{{ dg_ship_of_harkinian_cache_dir }}`
- Install directory: `{{ dg_ship_of_harkinian_install_dir }}`
- AppImage: `{{ dg_ship_of_harkinian_install_dir }}/soh.appimage`
- Verified ROM copy: `{{ dg_ship_of_harkinian_install_dir }}/{{ dg_ship_of_harkinian_rom_name }}`
- HD mod: `{{ dg_ship_of_harkinian_install_dir }}/mods/OoT_Reloaded_v11.0.0_HD.o2r`
- Wrapper: `{{ dg_ship_of_harkinian_bin }}`

OoT Reloaded uses alternate assets. Enable **Use Alternate Assets** from the SoH
menu, or press `Tab`, if the HD textures are not visible after launch.
