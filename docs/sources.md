# Sources & downloads

Upstream sources for the **native ports, recompilations, decomps, fan games and
ROM-hack tooling** this repo installs — one place to check what each thing is and
where it comes from, if you want to grab a build yourself.

The playbooks fetch these automatically (some are pinned by version/sha and
NAS-staged); this page is just the provenance. **No ROMs, BIOS, keys or game
data are provided or linked here** — recomps and hacks need your own legal dump.
`[doc]` links the detailed write-up we keep for each.

## Experimental emulators

| Project | What it is | Source |
|---|---|---|
| xbased | Original Xbox HLE + Vulkan NV2A emulator (replaces xemu across ES-DE and OGM; no BIOS/MCPX/qcow2 needed, 160+ built-in widescreen/60fps patches, 500+ trainers, one-button xemu save importer) | [crazyriddler/xbased](https://github.com/crazyriddler/xbased) · [doc](xbased.md) |
| Ymir | Sega Saturn AVX2 + Vulkan emulator (replaces RetroArch Beetle Saturn across ES-DE and OGM; 480i weave deinterlacing, smooth VDP1 mesh transparency, multi-threaded VDP1/VDP2/SCSP, automatic DRAM/ROM/Backup-RAM carts, per-game internal backup RAM) | [ymir-emu/Ymir](https://github.com/ymir-emu/Ymir) · [doc](ymir.md) |
| ReCasted | HLE loader that runs Ratchet & Clank (PS4) natively on Vulkan 1.3 (needs the CUSA01073/01047 v1.09 dump) | [AndyALRLabs/ReCasted](https://gitlab.com/AndyALRLabs/ReCasted) · [doc](recasted.md) |
| Fritchii (Lichii fork) | OoT-specialised Switch 2 runtime — Frizti's prebuilt Lichii fork (bundled Qt6 AppDir, own shaders, NVIDIA DLSS); isolated profile | [Frizti/Fritchii](https://github.com/Frizti/Fritchii) · [zortos293/Lichii](https://github.com/zortos293/Lichii) · [doc](lichii.md) |

## Recompilations / decomps / native source ports

| Project | What it is | Source |
|---|---|---|
| Tekken Tag Tournament 2 PC | Xbox 360 static recompilation, Windows build through GE-Proton | [shihabal3amri/tekken-tag-tournament-2-pc](https://github.com/shihabal3amri/tekken-tag-tournament-2-pc) · [doc](ttt2-pc.md) |
| Ship of Harkinian | Zelda: Ocarina of Time PC port | [HarbourMasters/Shipwright](https://github.com/HarbourMasters/Shipwright) · [doc](ship-of-harkinian.md) |
| 2 Ship 2 Harkinian | Majora's Mask PC port | [HarbourMasters/2ship2harkinian](https://github.com/HarbourMasters/2ship2harkinian) · [doc](2ship2harkinian.md) |
| DekUI | Single-screen Majora's Mask 3D via a custom Azahar build | [tgacquin/mm3d-dekui](https://github.com/tgacquin/mm3d-dekui) · [doc](dekui-mm3d.md) |
| Kid Icarus: Uprising Recompiled | Native Linux x86_64 AOT + Vulkan 1.3 recompilation of the USA 3DS game (16:9 single-screen, 16× supersampling, native 60 FPS + 240 FPS TwinTape interpolation, twin-stick + Z-target + gyro) | [Angle-Brackets/UprisingRecompiled](https://github.com/Angle-Brackets/UprisingRecompiled) · [doc](uprising-recomp.md) |
| Super Mario Bros. 35 — AI (`bros35-ai`) | Offline 34-bot AI opponent fork of `gminustwo/bros35` (Switch static AArch64-to-C recompilation + Vulkan 1.3, ~2.5s local lobby, all 32 courses unlocked) | [akitaonrails/bros35-ai](https://github.com/akitaonrails/bros35-ai) · [doc](bros35-ai.md) |
| Nebula | Super Mario Galaxy Wii recompilation (Windows-only runtime; Linux blocked at NAND preflight) | [keepvaibin/nebula](https://github.com/keepvaibin/nebula) · [doc](nebula-galaxy.md) |
| Super Mario Galaxy 2 · FaceShip | Native Linux Rust + Vulkan 1.3 static recompilation of Wii *Super Mario Galaxy 2* (`SB4E01`/`SB4P01`/`SB4J01`/`SB4W01`, formerly `Starship`): 4K 8× MSAA, 16× AF, 240 FPS interpolation, true widescreen, NVIDIA Reflex, AMD FSR, GameBanana mods, right-stick Wii Pointer, optional 4× AI HD pack & material-aware path tracing | [tangerineturtle1/Faceship](https://github.com/tangerineturtle1/Faceship) · [doc](smg2-starship.md) |
| Super Mario 3D Land · 3DNewLand | Native Linux x86_64 AppImage static ARM11-to-C++ recompilation of *Super Mario 3D Land* (3DS): single-screen 16:9/ultrawide, 4K (`9×` 2160p) Vulkan PICA200 renderer, 16× AF, FSR 1 + FXAA, 144 FPS frame interpolation, Henriko Magnifico 4K texture pack, Mario & Luigi 2P local/online co-op, rumble | [gminustwo/3DNewLand](https://github.com/gminustwo/3DNewLand) · [doc](3dnewland.md) |
| Metroid: Samus Returns · msr2ds | Native Linux x86_64 AppImage static ARM11-to-C++ recompilation of *Metroid: Samus Returns* (3DS): *Metroid Dread*-style single-screen 16:9/ultrawide HUD & controls, 4K (`9×` 2160p) Vulkan PICA200 renderer + `libshaderc` vertex shaders, 16× AF, FSR 1 + FXAA, sharp 4K UI, even-paced 120 FPS on 240 Hz, Hard/Fusion/amiibo unlocks, 2P local & online co-op | [gminustwo/msr2ds](https://github.com/gminustwo/msr2ds) · [doc](msr2ds.md) |
| Killer Instinct · KI Ultimate | Browser/WebGL2 crossover recompilation & native engine uniting arcade *Killer Instinct* (v1.5d) and *Killer Instinct 2* (v1.4) from owned MAME ROMs + CHDs: MIPS-to-JS classic boards + Ultimate crossover ladders, Rift Invasions, 4K (`2×` 2160p) WebGL2 + MSAA + Edge Smooth filter, 16:9 reconstructed stage widescreen, full DCS arcade audio, online matchmaking & replays | [BranchUnknown/ki-ultimate](https://github.com/BranchUnknown/ki-ultimate) · [doc](ki-ultimate.md) |
| Mortal Kombat · Recomp | Native Linux x86_64 static TMS34010-to-C++ recompilation of Midway's arcade *Mortal Kombat* (1992 rev 5.0), *Mortal Kombat II* (1993 rev L3.1 + DCS 2K), *Mortal Kombat 3* (1995 rev 2.1 + DCS 8K), and *Ultimate Mortal Kombat 3* (1995 rev 1.2 + DCS 8K): ahead-of-time `recomp/{mk,mk2,mk3,umk3}.so` modules, 4K OpenGL Sharp/CRT shaders, 4:3/16:9/21:9 UI, CMOS character unlocks (Smoke, Mileena, Ermac, Classic Sub-Zero), and online netplay | [PocketLucho/MORTALKOMBAT-RECOMP](https://github.com/PocketLucho/MORTALKOMBAT-RECOMP) · [doc](mk-recomp.md) |
| Final Fantasy XIII Trilogy · ArmyOfOne | Headless Python patcher & overhaul for Steam *FF XIII* (`292120`), *FF XIII-2* (`292140`), and *Lightning Returns* (`345350`) under Proton: `NovaFix 1.0.2` (4K, 120 FPS high-FPS timing fixes, dynamic controller prompts & rumble), 4GB LAA + XIII CEG `dinput8.dll` shim, XIII `Save Anywhere`, XIII-2 `Audio Fix`, LR `Engine Fixes` + `4096` shadows + HBAO, `Fabula-Lous` ReShade 6.8 presets, and 4K `HD Fonts & GUI` + LR `Outerworld Addons` | [KarpTheMagikarp/ArmyOfOne](https://github.com/KarpTheMagikarp/ArmyOfOne) · [Kartin8/FF13NovaFix](https://github.com/Kartin8/FF13NovaFix) · [doc](ff13-armyofone.md) |
| Daytona USA 2 PC | Windows PC Model 3 game port under Wine, using owned `dayto2pe`, `daytona2`, and `scuda` ROMs | [wanszai/DaytonaUSA2](https://github.com/wanszai/DaytonaUSA2) · [doc](daytona2.md) |
| Daytona USA (Recomp) | Xbox 360 / XBLA (2011) static recompilation (ReXGlue + native Vulkan plume renderer, 4K internal scale, 16× AF, SDL gamepad) | [springah/daytona_recomp](https://github.com/springah/daytona_recomp) · [doc](daytona-recomp.md) |
| Sega Rally 2 Native | Model 3 arcade static recompilation, Vulkan renderer with ray tracing, true widescreen; Windows build cross-compiled with MinGW and run under Wine | [snicolast/SegaRally2Native](https://github.com/snicolast/SegaRally2Native) · [doc](sega-rally-2-native.md) |
| Sega Rally Championship & Plus (Saturn Recompiled) | Native Linux x86-64 Sega Saturn static recompilation (`pdt-recompile-builder`) of *Sega Rally Championship Plus* (`MK-81215`, Online Versus) and 1995 *Sega Rally Championship* (`MK-81207`): 4K OpenGL 3.3, true 16:9/21:9 widescreen, 60 FPS VDP1+RBG0 interpolation, analog pad & wheel FFB | [yabasanshiro.com/rally-recompile](https://www.yabasanshiro.com/rally-recompile) · [doc](sega-rally-recomp.md) |
| RalliSport Challenge 2 Recompiled | Original Xbox native Linux recompilation | [Mortify7612/RallisportChallenge2-decomp](https://github.com/Mortify7612/RallisportChallenge2-decomp) · [doc](rsc2.md) |
| Gran Turismo 4 · Spec II Revisited | Native Linux x86_64 SDL3 + Vulkan clean-room engine for *Gran Turismo 4 Spec II* (`SCUS-97436`): 4K 240 Hz, 8× MSAA, 16× AF, full hardware Vulkan ray tracing, unlimited draw distance, PCSX2 HD HUD & UI texture packs, and automatic PCSX2 save import (replaced `moesuito/gt4-staticrecomp`) | [sxdot/GT4-SpecII-Revisited](https://github.com/sxdot/GT4-SpecII-Revisited) · [doc](gt4-specii-revisited.md) |
| Gran Turismo 6 (Recomp) | PS3 European disc (`BCES01893` 1.22) static recompilation (`ps3recomp` + D3D12), Windows build through GE-Proton | [PrimeTimerer/Project-Grand-Tourer-Advanced](https://github.com/PrimeTimerer/Project-Grand-Tourer-Advanced) · [doc](gt6-recomp.md) |
| OpenCMR2 | Native Colin McRae Rally 2.0 port | [pablocpas/OpenCMR2](https://github.com/pablocpas/OpenCMR2) · [doc](opencmr2.md) |
| Screamer Trilogy · REA | Screamer / Screamer 2 / Screamer Rally with 3dfx Glide, FSR and analog pads | [akitaonrails/rea-screamer-trilogy](https://github.com/akitaonrails/rea-screamer-trilogy) · [doc](screamer.md) |
| REA Colin McRae Rally 3 | Self-contained launcher for the 2003 PC game (own Wine + DXVK, SilentPatch widescreen, HD UI, Xidi, private runtime copy) | [akitaonrails/rea-colin-mcrae-3](https://github.com/akitaonrails/rea-colin-mcrae-3) · [doc](rea-colin-mcrae-3.md) |
| REA OutRun 2006 | Self-contained launcher for the 2006 PC game (own Wine + DXVK, OutRun2006Tweaks DRM-free EXE + fixes, VC++ runtime, soundtrack patch, optional HD texture pack, private runtime copy) | [akitaonrails/rea-outrun-2006](https://github.com/akitaonrails/rea-outrun-2006) · [doc](rea-outrun-2006.md) |
| REA Sega Rally Revo | Self-contained launcher for the 2007 PC game (own Wine + DXVK, community stutter fix, isolated Wine desktop, NVIDIA Vulkan pin, WineBus controller bridge, 21:9/32:9 aspect patch, private runtime copy) | [akitaonrails/rea-sega-rally-revo](https://github.com/akitaonrails/rea-sega-rally-revo) · [doc](rea-sega-rally-revo.md) |
| REA Colin McRae Rally 04 | Self-contained launcher for the 2004 PC game (own Wine + DXVK + dgVoodoo, correct 16:9 Low widescreen via 4:3-render-then-stretch, largest-landscape-monitor pick, Alt+F4 close hook, analogue-pedal Xidi gamepad, private runtime copy) | [akitaonrails/rea-colin-mcrae-4](https://github.com/akitaonrails/rea-colin-mcrae-4) · [doc](rea-colin-mcrae-4.md) |
| REA Colin McRae Rally 2005 | Self-contained launcher for the 2004 PC game (own Wine + DXVK, the `0x41DA27` "Wine dead-end" registry fix, innoextract unpacking of the GOG v1.1 installer, window-close quit hook, private runtime copy) | [akitaonrails/rea-colin-mcrae-2005](https://github.com/akitaonrails/rea-colin-mcrae-2005) · [doc](rea-colin-mcrae-2005.md) |
| REA Colin McRae: DiRT | Self-contained launcher for the 2007 PC game (own Wine + DXVK, private runtime copy) | [akitaonrails/rea-dirt](https://github.com/akitaonrails/rea-dirt) · [doc](rea-dirt.md) |
| REA DiRT Rally | Self-contained launcher for Feral's **native Linux** port of the 2015 game (bundled scout libraries + Ryzen-5000 crash shim, gamescope, pad hot-plug, private runtime copy — no Wine) | [akitaonrails/rea-dirt-rally](https://github.com/akitaonrails/rea-dirt-rally) · [doc](rea-dirt-rally.md) |
| REA Colin McRae Rally | Modern launcher for the original 1998 PC game under Wine | [akitaonrails/rea-colin-mcrae](https://github.com/akitaonrails/rea-colin-mcrae) · [doc](colin-mcrae-rally-1.md) |
| Colin McRae Rally Modern (Recomp) | Native Rust/SDL3/wgpu clean-room reconstruction of the 1998 EU PC game (4K widescreen, 144 FPS sub-tick interpolation, MSAA 4×, AF 16×, optional HD art pack, native SDL3 gamepad) | [akitaonrails/rea-colin-mcrae-recomp](https://github.com/akitaonrails/rea-colin-mcrae-recomp) · [doc](rea-colin-mcrae-recomp.md) |
| God of War III Remastered (GOW3rehooked) | PS4 native PC port | [cuesta4/GOW3rehooked](https://github.com/cuesta4/GOW3rehooked) · [doc](gow3-rehooked.md) |
| Gran Turismo Sport through RyGT | PS4 recompilation under Wine (PS4 Pro Full 4K, 1.3× LOD, 60 FPS replays, bindless Vulkan renderer) | [RyGT-Team/RyGT](https://github.com/RyGT-Team/RyGT) · [doc](rygt-gt-sport.md) |
| Resident Evil Code: Veronica X HD Recomp | PS3 PSN static recompilation, Windows build through GE-Proton | [kastieloficial/RE-Code-Veronica-PS3-HD-Recomp-PC](https://github.com/kastieloficial/RE-Code-Veronica-PS3-HD-Recomp-PC) · [doc](code-veronica-recomp.md) |
| DriveClub Recomp | PS4 static recompilation, Windows build under Proton | [OverkillLabs3/driveclub-recomp](https://github.com/OverkillLabs3/driveclub-recomp) · [doc](driveclub-recomp.md) |
| I Could Have Given You The World | 007: The World Is Not Enough N64 native Linux recompilation | [riseio/TWIPE_00Sheven](https://github.com/riseio/TWIPE_00Sheven) · [doc](twine-007.md) |
| Fukami | Ridge Racer V static recompilation (archived locally; upstream repo offline) | [danisandoval/fukami](https://github.com/danisandoval/fukami) · [doc](fukami-rrv.md) |
| R4: Ridge Racer Type 4 (Remix) | PS1 `SLUS-00797` PC port with D3D12 path tracing, DLSS 4.5 + Ray Reconstruction, NVIDIA Reflex, and unlocked FPS through GE-Proton | [i5han/R4-remix](https://github.com/i5han/R4-remix) · [doc](r4-remix.md) |
| Dusk (Twilight Princess) | GameCube Twilight Princess native port | [TwilitRealm/dusklight](https://github.com/TwilitRealm/dusklight) · [doc](dusk-twilight-princess.md) |
| Project Midas | GoldenEye 007 native PC port from the N64 decompilation (replaced the cblock85 recomp 2026-10-18) | [murkantor/Project-Midas](https://github.com/murkantor/Project-Midas) · [doc](project-midas.md) |
| FM4 PC Port | Forza Motorsport 4 (Xbox 360) native port via ReXGlue, USA Rev 1 (superseded fm4-recomp 2026-10-27) | [0herculabs/hl360-forza4](https://github.com/0herculabs/hl360-forza4) · [doc](fm4-hl360.md) |
| Forza Motorsport 3 (ReGPU) | Forza Motorsport 3 Ultimate Collection (USA) static recompilation (ReXenon + ReGPU Vulkan 1.3, 4K 4× MSAA, Disc 1 + all 8 Disc 2 packs) through GE-Proton | [braaap-stututu/FM3-ReGPU](https://github.com/braaap-stututu/FM3-ReGPU) · [doc](fm3-regpu.md) |
| Forza Motorsport 4 (Static Recomp) | Xbox 360 static recompilation (ShiftGlue + Vulkan, up to 4×/240 FPS, DLSS/DLAA/FSR 2–4, in-game PC OPTIONS) through GE-Proton | [i2kiselev/fm4-static-recomp](https://github.com/i2kiselev/fm4-static-recomp) · [doc](fm4-static-recomp.md) |
| OutRunners PC Port | Native Linux port of Sega's arcade racer, console and arcade modes | [cheviman/outrunners-port](https://github.com/cheviman/outrunners-port) · [doc](outrunners.md) |
| Burnout Revenge · Xerenge | Xbox 360 Burnout Revenge static recompilation (ReXGlue + plume), native Linux | [shipa-2/Xerenge](https://github.com/shipa-2/Xerenge) · [doc](xerenge.md) |
| Burnout 3 · Takedawn | Original Xbox Burnout 3: Takedown static recompilation, native Linux (needs the NTSC-U retail disc) | [xenophobentx/takedawn](https://github.com/xenophobentx/takedawn) · [doc](takedawn.md) |
| F-ZERO GX · GLINUX | GameCube F-ZERO GX on a Dolphin-derived runtime (ModernGekko), native widescreen | [Mabec-games/F-ZERO-GLINUX](https://github.com/Mabec-games/F-ZERO-GLINUX) · [doc](fzero-glinux.md) |
| Gravity Rush PC | Gravity Rush Remastered (PS4) native port (shadPS4 video core) | [LucaPazienza/gravityrush_pc](https://github.com/LucaPazienza/gravityrush_pc) · [doc](gravity-rush.md) |
| Gravity Rush 2 (GR2port) | Gravity Rush 2 (PS4 `CUSA04943` v1.11) native Linux x86_64 PC port (handwritten Vulkan GLSL renderer, 4K 120 FPS, `Max` 400% detail & 4096/8192 shadow preset, DLSS/DLAA + NVIDIA Reflex, all 4 DLCs + Raven's Choice, trophy viewer, automatic shadPS4 save import) | [junminlee2004/GR2port](https://github.com/junminlee2004/GR2port) · [doc](gr2port.md) |
| KytyPS5-GT7 | PS5 emulator branch tuned for Gran Turismo 7 (native Linux build) — **not installed (parked 2026-12-10)**: upstream paused at ~27–28 FPS; owned PPSA01317 v01.710 dump & save kept | [usa-ratt/KytyPS5-GT7](https://github.com/usa-ratt/KytyPS5-GT7) · [doc](kyty-gt7.md) |
| DOA2U PC Port (Moonalesca fork) | Dead or Alive 2 Ultimate (Xbox) native recompilation: KO replay, DOA4 hit voices, HUD/life-bar options | [Moonalesca/doa2u-re](https://github.com/Moonalesca/doa2u-re) · [doc](doa2u-re.md) |
| GT3 PC Enhanced | Gran Turismo 3 A-Spec decompilation ported to PC (D3D11, 32-bit) under Wine + DXVK; hash-keyed HD texture replacement | [Silentwarior112/GT3-PC-ENHANCED](https://github.com/Silentwarior112/GT3-PC-ENHANCED) · [doc](gt3-pc-enhanced.md) |
| GT2 PC Port | Gran Turismo 2 native Linux decompilation port + mod kit (`UGT2R` AppImage, Vulkan `wgpu`, 4K 16:9, built-in 4×/8× HD upscaled textures, dense meshes, 4× MSAA + SMAA; archived locally, upstream repo offline) | [CurtisSlone/GT2-PC-Port-Mod-Kit](https://github.com/CurtisSlone/GT2-PC-Port-Mod-Kit) · [doc](gt2-pc-port.md) |
| Gran Turismo Enhanced | Gran Turismo (PS1 `SCUS-94194` Rev 1) static recompilation (`akitaonrails/GT-Enhanced` 1997 vector UI fork, MinGW-w64 cross-build via GE-Proton, 4K 16:9, PGXP, full-track draw distance, HD skies, 3D cockpit view) | [akitaonrails/GT-Enhanced](https://github.com/akitaonrails/GT-Enhanced) · [doc](gt-enhanced.md) |
| SOTC PC Port | Shadow of the Colossus (PS4 remake) native port (win-x64 via Proton) | [AjncSystem/ShadowOfTheColossus-PC](https://github.com/AjncSystem/ShadowOfTheColossus-PC) · [doc](sotc-pc.md) |
| Star Fox 64 Recompiled | Star Fox 64 N64Recomp + RT64 recomp (native Linux, Vulkan, widescreen); supersedes Starship | [sonicdcer/Starfox64Recomp](https://github.com/sonicdcer/Starfox64Recomp) · [doc](starfox64-recomp.md) |
| SpaghettiKart | Mario Kart 64 PC port | [HarbourMasters/SpaghettiKart](https://github.com/HarbourMasters/SpaghettiKart) · [doc](spaghettikart.md) |
| Render96ex | Super Mario 64 (HD, DynOS) | [Render96/Render96ex](https://github.com/Render96/Render96ex) · [doc](render96ex.md) |
| DK64 Recompiled | Donkey Kong 64 native recomp | [Rainchus/Donkey-Kong-64-Recompiled](https://github.com/Rainchus/Donkey-Kong-64-Recompiled) · [doc](dk64-recomp.md) |
| Banjo-Kazooie (Lighthouse) | libultraship PC port (HarbourMasters) | [HarbourMasters/Lighthouse](https://github.com/HarbourMasters/Lighthouse) · [doc](lighthouse.md) |
| Metroid Prime Hunters Recompiled | NDS recomp (last Linux build) | [mstan/MetroidPrimeHuntersRecomp](https://github.com/mstan/MetroidPrimeHuntersRecomp) · [doc](mph-recomp.md) |
| Wave Race 64 Recompiled | RT64 recomp (Windows build/Wine) | [elliotttate/wave-race-64-recomp](https://github.com/elliotttate/wave-race-64-recomp) · [doc](waverace-recomp.md) |
| Doom 64 RT | Path-traced Doom 64: Retribution (gzdoom-rt + RTGL1), native Linux AppImage | [acolomba/doom64-rt](https://github.com/acolomba/doom64-rt) · [upstream](https://github.com/jlrouzies-fr/doom64-rt) · [doc](doom64-rt.md) |
| Pilotwings 64: Recompiled | N64Recomp + RT64 native Linux build | [danielgomesvieira2000/pilotwings-64-recomp](https://github.com/danielgomesvieira2000/pilotwings-64-recomp) · [doc](pilotwings-recomp.md) |
| Conker's Bad Fur Day: Recompiled | N64Recomp + RT64 native Linux build | [sciaschi/CBFD-Recompiled](https://github.com/sciaschi/CBFD-Recompiled) · [doc](cbfd-recomp.md) |
| DKR-R (Diddy Kong Racing Recompiled) | N64Recomp + RT64 native Linux AppImage | [ThatGuyMcd/DKR-R](https://github.com/ThatGuyMcd/DKR-R) · [doc](dkr-r.md) |
| Banjo-Tooie Recompiled | N64Recomp + RT64 (Windows alpha under Wine) | [some-scurvy-dog/banjo-tooie-scurvy-dog-port](https://github.com/some-scurvy-dog/banjo-tooie-scurvy-dog-port) · [doc](banjotooie-recomp.md) |
| Beetle Adventure Racing! Recompiled | N64Recomp + RT64 (Windows build under Wine) | [danielgomesvieira2000/beetle-adventure-racing-recomp](https://github.com/danielgomesvieira2000/beetle-adventure-racing-recomp) · [doc](beetle-recomp.md) |
| Road Rash 64 Recompiled | N64 recompilation (native Linux AppImage) | [linkssy2/RoadRash64Recompiled](https://github.com/linkssy2/RoadRash64Recompiled) · [doc](roadrash64.md) |
| Perfect Dark | N64 decomp PC port | [DabDavis/perfect-dark-dabs-mod](https://github.com/DabDavis/perfect-dark-dabs-mod) · [doc](perfect-dark.md) |
| Jet Set Radio Future (Jet2) | Native source port from a byte-matching Xbox decomp (SoH family, native Vulkan) | [2Jet2Set/Jet2](https://github.com/2Jet2Set/Jet2) · [doc](jet2.md) |
| Import Tuner Challenge | Native Xbox 360 PC port (ReXGlue static recomp → hand C++, native Vulkan; needs your USA disc) | [Spooky098529/ITC-Recomp](https://github.com/Spooky098529/ITC-Recomp) · [doc](itc-recomp.md) |
| Metroid Prime Trilogy (Zebes) | Native Wii static recomp (PowerPC → C++, native Vulkan; source-built on-box + recompiled from your USA disc — no upstream Linux build) | [Azrapha3l/zebes](https://github.com/Azrapha3l/zebes) · [doc](zebes.md) |
| DKC 1 / 2 / 3 Recompiled | SNES recomp trilogy (source-built) | [elliotttate/DKC1Recomp](https://github.com/elliotttate/DKC1Recomp) · [2](https://github.com/elliotttate/DKC2Recomp) · [3](https://github.com/elliotttate/DKC3Recomp) · [doc](dkc-recomp.md) |
| Sega arcade racing (REA) | OutRun 2 SP SDX & Special Tours, Crazy Taxi High Roller, SEGA Rally 3, SEGA Racing Classic, Daytona USA, F355 — open loaders (`lindbergh-loader`, `windowsarcadeloader`, `xbased`, Flycast), wheels/pads, FSR | [akitaonrails/rea-teknoparrot-sega-series](https://github.com/akitaonrails/rea-teknoparrot-sega-series) · [doc](rea-sega.md) |
| Nintendo arcade (REA) | F-Zero AX, Mario Kart Arcade GP 2/DX, Luigi's Mansion — Dolphin + windowsarcadeloader, pad/wheel | [akitaonrails/rea-teknoparrot-nintendo-series](https://github.com/akitaonrails/rea-teknoparrot-nintendo-series) · [doc](rea-nintendo.md) |
| Marvel vs. Capcom 2 (NAOMI/Dreamcast) | Decompilation port: arcade NAOMI + Dreamcast, SDL_GPU/Vulkan under Wine, 4K/4x AA | [gibletto/mvc2-naomi-dc](https://github.com/gibletto/mvc2-naomi-dc) · [doc](mvc2-naomi-dc.md) |
| Wangan Midnight arcade series (REA) | One hub for Maximum Tune 3–6RR: OpenParrot/OpenParrot_WMMT/WanganArcadeLoader, 4K, pad/wheel | [akitaonrails/rea-teknoparrot-wangan-series](https://github.com/akitaonrails/rea-teknoparrot-wangan-series) · [doc](rea-wangan.md) |
| Initial D arcade series (REA) | One hub for Ver. 1–THE ARCADE Season 5: Flycast NAOMI 2, lindbergh-loader, windowsarcadeloader; pad/wheel, 4K | [akitaonrails/rea-teknoparrot-initial-d-series](https://github.com/akitaonrails/rea-teknoparrot-initial-d-series) · [doc](rea-initiald.md) |
| Rondo of Blood Recomp | PC Engine Super CD-ROM² native recompilation: rewind, save states, English/Japanese discs, 4:3 at 4K | [gminustwo/RondoRecomp](https://github.com/gminustwo/RondoRecomp) · [doc](rondo-recomp.md) |
| Metal Gear Solid: The Twin Snakes (Recomp) | GameCube native Linux static recompilation: 4K EFB, true 16:9 widescreen, 4× MSAA, 16× AF, automatic disc 1/2 swap, MGS2 Master Collection controls | [gminustwo/mgs-snakes](https://github.com/gminustwo/mgs-snakes) · [doc](mgs-snakes.md) |
| Metroid: Other M · Recompiled | Wii (`R3OE01`) native Linux x86_64 static PowerPC-to-C++ recompilation (Aurora/Vulkan + SDL3): 4K (`4.5×` 2160p), Hor+ Fill widescreen, 120–240 FPS interpolation, SMAA, Dawn SQLite shader cache + hybrid ubershaders, save states, RetroAchievements, Riivolution / Other M Redux & HD cutscene support | [gminustwo/otherm-recomp](https://github.com/gminustwo/otherm-recomp) · [doc](otherm-recomp.md) |
| New Super Mario Bros. Wii · NSMBWiicompiled | Wii (`SMNE01`/`SMNP01` rev 1) static PowerPC-to-C++ recompilation (Aurora/Vulkan + SDL3, official Windows x64 AVX2 build via GE-Proton): 4K (up to 6K), 16:9 / experimental 21:9, 240 Hz Match Display interpolation, 4-player co-op & P1 character select, native in-game `F10` Options menu, Riivolution mods, Dolphin HD texture packs, automatic Dolphin save import | [ral1009/NSMBWiicompiled](https://github.com/ral1009/NSMBWiicompiled) · [doc](nsmbw-recomp.md) |
| New Super Mario Bros. DS · Vanilla Deluxe | Nintendo DS (`A2DE` USA) native C++ decomp core + Godot 4.8 Forward+ Vulkan frontend (official Windows x64 DLSS5 build via GE-Proton): 4K 240 Hz borderless, Ultra Deluxe 3D & optional *New Super Mario Bros. U* Wii U models/scenery/menus/sounds, 5 live `F8` styles, Vanilla & Deluxe power-up modes (Ice Flower, Propeller, Super Acorn), local/online co-op | [seiiimy/VanillaDeluxeGodot](https://github.com/seiiimy/VanillaDeluxeGodot) · [doc](vanilla-deluxe.md) |
| Super Hang-On Ultimate | Arcade Super Hang-On native recomp (source build) with Mega Drive Original Mode, 16:9 | [chaotix359/Super-Hang-On-Ultimate](https://github.com/chaotix359/Super-Hang-On-Ultimate) · [doc](super-hang-on-ultimate.md) |
| F-Zero Forever | SNES recomp (native Linux source build): 85 courses, HD Mode 7, 240 FPS, 2-4 player local VS, netplay | [RetroPortingToolKit/FZeroSNESRecomp](https://github.com/RetroPortingToolKit/FZeroSNESRecomp) · [doc](fzero-recomp.md) |
| Virtua Fighter Recompiled | SEGA Model 1 Virtua Fighter static recomp (native Linux, Vulkan); needs your MAME `vf` set | [mr-finster/vf1-recomp](https://github.com/mr-finster/vf1-recomp) · [doc](vf1-recomp.md) |
| Alex Kidd in Miracle World: 40 Year Edition | Sega Master System static Z80 recompilation & 16-bit remaster (native Linux SDL3 + Vulkan, true widescreen up to 32:9, 240 Hz smooth motion, YM2413 FM music, rewind, Miracle Run, 4-player Arena); needs your Rev 1 `.sms`/`.zip` ROM | [mr-finster/akmw40](https://github.com/mr-finster/akmw40) · [akmw40.pages.dev](https://akmw40.pages.dev/) · [doc](akmw40.md) |
| Virtua Fighter 3 Recomp | SEGA Model 3 native Linux recomp; needs the MAME Revision D `vf3` set | [mr-finster/vf3-recomp](https://github.com/mr-finster/vf3-recomp) · [doc](vf3-recomp.md) |
| VF4 Recomp | SEGA NAOMI 2 Virtua Fighter 4 native recompilation — all five arcade versions (VF4 cart/GD-ROM, Evolution cart/GD-ROM, Final Tuned), prebuilt Linux x86-64 "deck" build, Vulkan 3D, widescreen, up to 6x scale; bring your own MAME sets + `naomi2.zip` BIOS | [mr-finster/vf4-recomp](https://github.com/mr-finster/vf4-recomp) · [doc](vf4-recomp.md) |
| Super Mario All-Stars · PC Port | Native C++ port of the SNES collection: true widescreen (to 21:9), 2-player co-op, rewind, achievements, MSU-1; runs the 1993 USA ROM (replaces the retired recomp) | [Darhkfox/SuperMarioAllStars](https://github.com/Darhkfox/SuperMarioAllStars) · [doc](smas.md) |
| Super Mario 64 DS PC port | SM64 DS decompilation PC port (Windows build via Proton; needs your .nds) | [tangosdev/sm64ds-decomp](https://github.com/tangosdev/sm64ds-decomp) · [doc](sm64ds-port.md) |
| Unleashed Recomp | Sonic Unleashed recompilation | [hedge-dev/UnleashedRecomp](https://github.com/hedge-dev/UnleashedRecomp) · [doc](unleashed-recomp.md) |
| Wind Waker HD Recompiled | Zelda WWHD (Wii U) static recomp, native Linux (Vulkan); builds from your dump | [ZeldaWWHDRecomp/ZeldaWWHDRecomp](https://github.com/ZeldaWWHDRecomp/ZeldaWWHDRecomp) · [doc](wwhd-recomp.md) |
| Metroid Prime 4 Beyond Recompiled | Switch MP4 Beyond static recomp (SwitchRecomp), native Linux (OpenGL); builds from your base dump + the v1.1.0/RS15 update | [linuxopt/mp4-recomp](https://github.com/linuxopt/mp4-recomp) · [doc](mp4-recomp.md) |
| UltraTears | Zelda: Tears of the Kingdom (Switch) static recomp, native Linux (SDL3 + Vulkan); builds from your pre-extracted 1.4.3 exefs/romfs dump | [kuraeow/ultratears](https://github.com/kuraeow/ultratears) · [doc](ultratears.md) |
| Soulcalibur II Recomp | Soulcalibur II (original Xbox) static recomp, native Linux (SDL3 + Vulkan); reads your own USA/EU retail disc image; Spawn/Link/Heihachi guests | [tmcleroy/soulcalibur2-recomp](https://github.com/tmcleroy/soulcalibur2-recomp) · [doc](soulcalibur2.md) |
| TriAevum | Zelda OoT 3D recomp (Wine) | [coccofresco/TriAevum](https://github.com/coccofresco/TriAevum) · [doc](triaevum.md) |
| PrBoom-Plus RT | Ray-traced Doom / Doom II | [tomboylover93/prboom-plus-rt](https://github.com/tomboylover93/prboom-plus-rt) · [doc](doom2-ray-traced.md) |
| DUDE | Doom 3 (dhewm3 fork, GL3/Vulkan) | [Inkub0/dude](https://github.com/Inkub0/dude) · [doc](dude.md) |
| ProjectR | SF Rush: The Rock + SF Rush 2049 arcade native port (Vulkan) | [t3hd0gg.com/project-r](https://t3hd0gg.com/project-r/) · [doc](project-r.md) |
| Sonic Project '06 | Sonic 2006 fan remake (Wine) | [Project 06 (ChaosX)](https://lutris.net/games/project-06/) · [doc](sonic-p06.md) |
| Midnight Club: Los Angeles | Xbox 360 native recompilation (rex; needs your USA disc) | [CrownParkComputing/Xbox360-Native-Ports](https://github.com/CrownParkComputing/Xbox360-Native-Ports) · [doc](midnightclub-la.md) |

## Native fan games & remakes

| Project | What it is | Source |
|---|---|---|
| Sonic Momentum (Beta Edition) | SAGE 2024 GameMaker fan game — Sonic Frontiers-style cyberspace with momentum movement | [Sonic Fan Games HQ](https://sonicfangameshq.com/forums/showcase/sonic-momentum-beta-edition.2324/) · [doc](sonic-momentum.md) |
| Sonic 3 A.I.R. | Sonic 3 & Knuckles remaster | [Eukaryot/sonic3air](https://github.com/Eukaryot/sonic3air) · [doc](sonic-fan-pack.md) |
| Sonic 2 (2013) | RSDKv4 decomp + Sonic 2 Mania | [RSDKModding/RSDKv4-Decompilation](https://github.com/RSDKModding/RSDKv4-Decompilation) · [doc](sonic2-2013.md) |
| Sonic SMS Remake | Master System Sonic remake (Wine) | [The Creative Araya](https://sonic-sms-remake.blogspot.com/) · [doc](sonic-fan-pack.md) |
| Mickey & Donald Collection | Castle of Illusion, QuackShot and World of Illusion Windows port | [Darhkfox/MickeyAndDonaldCollection](https://github.com/Darhkfox/MickeyAndDonaldCollection) · [doc](mickey-donald-collection.md) |
| Sonic and the Fallen Star | Classic-Sonic fan game, Clickteam Fusion (Wine) | [Stardrop](https://stardropsmh.github.io/sonic-and-the-fallen-star/) · [doc](sonic-fan-pack.md) |
| Sonic Classic (Rev 03.5) | Classic-Sonic fan game, Clickteam MMF2 (Wine) | fan game (no official page) · [doc](sonic-fan-pack.md) |
| Project Reignition | Secret Rings fan remake (Godot) | [GameJolt](https://gamejolt.com/games/project_reignition/1082591) · [doc](project-reignition.md) |
| Mega Man X Regenesis | Godot 4 fan game | [itch.io](https://mmxregenesis.itch.io/mega-man-x-regenesis) · [doc](mmx-regenesis.md) |
| Star Fox Enhanced | SNES Star Fox port (UltraStarFox) | [kandowontu2/starfox-enhanced](https://github.com/kandowontu2/starfox-enhanced) · [doc](starfox-enhanced.md) |
| SMB Remastered | Super Mario Bros. remake (Godot) | [JHDev2006/…-Remastered-Public](https://github.com/JHDev2006/Super-Mario-Bros.-Remastered-Public) · [doc](smb-remastered.md) |
| SMW Remastered | Super Mario World remake (Godot) | [JHDev2006/…-Remastered-Public](https://github.com/JHDev2006/Super-Mario-World-Remastered-Public) · [doc](smw-remastered.md) |
| Super Metroid: Rebirth | Super Metroid rebuilt new in Godot (decomp-derived) | [MrJackSpade/SuperMetroidDecomp](https://github.com/MrJackSpade/SuperMetroidDecomp) · [doc](supermetroid-rebirth.md) |
| OpenBOR | Beat-'em-up engine (SoR: TiJ) | [DCurrent/openbor](https://github.com/DCurrent/openbor) · [doc](openbor.md) |
| Streets of Rage Remake | Bombergames SoRR v5.2 | [archive.org](https://archive.org/details/sorrv-52-rev-550_202401) · [doc](streets-of-rage-remake.md) |
| Donkey Kong Land Remake | kasquez fan remake (Wine) | NAS-staged · [doc](dklr.md) |

## Arcade PC ports, engines & launchers

| Project | What it is | Source |
|---|---|---|
| Rad Mobile (REA) | System 32 arcade racer: bundled patched MAME, 4K widescreen, Arcade/Trinitron CRT filters with curvature, cabinet bezel, wheel + FFB, remappable controls, arcade settings | [akitaonrails/rea-rad-mobile](https://github.com/akitaonrails/rea-rad-mobile) · [doc](rea-rad-mobile.md) |
| CannonBall-DX | OutRun engine | [Endprodukt/cannonball-dx](https://github.com/Endprodukt/cannonball-dx) · [doc](cannonball.md) |
| MidV Recomp (Cruis'n USA / World / Exotica / Off Road Challenge) | Midway V-Unit arcade racers statically recompiled (both board CPUs → C++ in `modules/*.dll`); Windows build run under Wine (OpenGL 4.5, no DXVK), 4K/widescreen/8× supersampling; needs owned MAME sets `crusnusa`/`crusnwld`/`crusnexo`/`offroadc` (`calspeed` optional) | [Endprodukt/midv-recomp](https://github.com/Endprodukt/midv-recomp) · [doc](midv-recomp.md) |
| Country-Box (DKC Returns HD / Tropical Freeze) | Native Linux static recompilation of the two Switch DKC titles (Metroid Prime 4 Recomp core); the game is lifted to C and compiled on the box from the user's own extracted copy, Vulkan on the RTX, no emulator/Wine. Distinct from the SNES DKC trilogy above; needs owned Switch dumps (US v1.0.0) | [zWalt01/Country-Box](https://github.com/zWalt01/Country-Box) · [doc](country-box.md) |
| Sega Model 1 (Wanszai) | Virtua Racing / Virtua Fighter | [Virtua-Racing](https://github.com/wanszai/Virtua-Racing---XBOXONE-Windows) · [Virtua-Fighter](https://github.com/wanszai/Virtua-Fighter---XboxOne-Windows) · [doc](sega-arcade.md) |
| Sega Rally Championship 1995 (Wanszai) | Native Model 2 decomp port run under Wine — up to 8K, replays, Time Attack ghosts, split-screen, online; needs owned `srallyc.zip` md5 `453f85c5…` | [wanszai/Sega-Rally-Championship-1995](https://github.com/wanszai/Sega-Rally-Championship-1995) · [doc](sega-arcade.md) |
| Sega Rally 2 (original PC) | 1999 European PC game, installed from original discs with a Wine-compatible patcher | [pairomaniac/sr2-patcher](https://github.com/pairomaniac/sr2-patcher) · [doc](sega-rally-2.md) |
| Scud Race PC | Windows PC Model 3 game port under Wine, using owned arcade ROMs | [wanszai/Scud-Race](https://github.com/wanszai/Scud-Race) · [doc](scud-race.md) |
| 007 NightFire Recomp | Windows PC recompilation of the original Xbox release, built from an owned USA XISO | [hk21x/nightfire-recomp](https://github.com/hk21x/nightfire-recomp) · [doc](nightfire-recomp.md) |
| SoulCalibur · Voldorium | Dreamcast SoulCalibur static recompilation, native Linux build, 16:9 + rollback netplay | [enrique363/voldorium](https://github.com/enrique363/voldorium) · [doc](voldorium.md) |
| Virtua Racing Deluxe Enhanced | Sega 32X Virtua Racing Deluxe on a PicoDrive HLE core that draws the 3D on the GPU (4K, MSAA, 16:9, analog pad, 60 fps) | [PokaMilkTea/VirtuaRacingDeluxeEnhanced](https://github.com/PokaMilkTea/VirtuaRacingDeluxeEnhanced) · [doc](vrdeluxe.md) |
| Star Wars Trilogy Native | Sega Model 3 arcade port (Vulkan, RT shadows) — **not installed**: Windows/MSVC-only build, the ROM set is present and verified | [snicolast/StarWarsTrilogyNative](https://github.com/snicolast/StarWarsTrilogyNative) · [doc](starwars-trilogy-native.md) |
| Redline Recompiled | PC recompilation of Forza Motorsport (Xbox, 2005): Linux-Zig build from the Rev 1 disc, played through GE-Proton | [DivxPlays/redline-recompiled](https://github.com/DivxPlays/redline-recompiled) · [doc](redline-recompiled.md) |
| Project Gotham Racing 2 Recomp | PC recompilation of the original Xbox release (XboxXBERecomp SDK, same family as PGR1/NightFire) | [hk21x/pgr2-recomp](https://github.com/hk21x/pgr2-recomp) · [doc](pgr2-recomp.md) |
| Project Gotham Racing 4 (Recomp) | Xbox 360 TU2 static recompilation (`ReXGlue` + `pgr4-native` D3D12, 4K, XeGTAO, DLSS/FSR, optional HD texture pack) through GE-Proton | [tazzkiller/PGR4_2026](https://github.com/tazzkiller/PGR4_2026) · [doc](pgr4-recomp.md) |
| Forza Motorsport 2 (Recomp) | Xbox 360 static recompilation (`ReXGlue` + `Xenos` Direct3D 12, cross-built on Linux from your retail `4D5307EA` ISO + optional STFS car packs, 4K fullscreen, 16× AF, 2× MSAA, 60 FPS paced) through GE-Proton | [Alexbeav/forza-motorsport-2-recompilation](https://github.com/Alexbeav/forza-motorsport-2-recompilation) · [doc](fm2-recomp.md) |
| Gran Turismo 5 (Recomp) | PlayStation 3 static recompilation (`ps3recomp` native Linux AVX2 + Vulkan + SDL2, built from your owned `BCUS98114` disc + optional `2.11 + GT5 Master Mod 1.9.2`, 4K `LD_RES_TARGET=2160`, ultra shadows, 16× AF, 60 FPS paced, 10× prize / 90%-off economy mod) | [MormonFTP-hub/gt5-recomp](https://github.com/MormonFTP-hub/gt5-recomp) · [doc](gt5-recomp.md) |
| Perfect Dark Zero (PDZ Restored) | Xbox 360 TU3 static recompilation (`ReXGlue` + `XenosRecomp` native D3D12, 4K, 120 FPS, SMAA, 16× AF, 80 m sun shadows, Restored gameplay/AI/sound layer) through GE-Proton | [PDZRestored/PerfectDarkZeroRestored](https://github.com/PDZRestored/PerfectDarkZeroRestored) · [doc](pdz-restored.md) |
| Project Gotham Racing Recomp | PC recompilation of the original Xbox release (`v1.8` self-contained USA package + compiler, 4K 120 FPS two-thread renderer, 8× MSAA, 16× AF); runs under Wine + DXVK via gamescope | [hk21x/pgr1-recomp](https://github.com/hk21x/pgr1-recomp) · [doc](pgr1-recomp.md) |
| Model 2 Emulator | ElSemi's Model 2 (closed-source) | [SEGA Retro](https://segaretro.org/Model_2_Emulator) · [doc](sega-arcade.md) |
| Ridge Racer Collection (Wanszai) | System 22 ports | [wanszai/Ridge-Racer-Collection](https://github.com/wanszai/Ridge-Racer-Collection) · [doc](ridge-racer.md) |
| WipEout Phantom Edition | WipEout (PSX) source port | [wipeout-phantom-edition](https://github.com/wipeout-phantom-edition/wipeout-phantom-edition) · [doc](wipeout-pe.md) |
| Parallel Launcher | Standalone N64 (heavy Kaze hacks) | [GitLab](https://gitlab.com/parallel-launcher/parallel-launcher) (AUR) · [doc](parallel-launcher.md) |

## ROM hacks & patches

The `install_rom_patches` role applies IPS/BPS/xdelta patches over your own
dumps; the SNES/Genesis/GBC hacks in the library are patched ROMs you supply.
Patch files are **not** committed — grab them from the sites below.

| What | Where to get patches |
|---|---|
| Data-driven IPS/BPS patcher (role) | [doc: rom-patches.md](rom-patches.md) · [how-to: rom-hack-patching.md](rom-hack-patching.md) |
| N64 Kaze hacks (e.g. Return to Yoshi's Island) | [RomHacking.com Discord / RHDC](https://www.romhacking.com/) |
| SNES hacks (SMW, Zelda, Metroid, …) | [SMW Central](https://www.smwcentral.net/) · [RHDN](https://www.romhacking.net/) |
| F-Zero Community Grand Prix P1/P2/P3 (SNES, MSU-1) | [RomHack Plaza](https://romhackplaza.org/romhacks/f-zero-community-grand-prix-cgp-super-nintendo-romhack) (guest-accessible via the Download modal's signed URLs; zips archived at `ROMS_FINAL/snes/romhack-patches/`) |
| DKC GBA colour restoration (marc_max) | [RHDN](https://www.romhacking.net/) |
| Sonic the Hedgehog Vol.2 v1.7b (NES, Somari hack, Terwilf) | [RHDN](https://www.romhacking.net/hacks/5026/) · [CDRomance mirror](https://cdromance.org/nes-roms/sonic-the-hedgehog-vol-2-hack/) (zip archived at `ROMS_FINAL/nes/romhack-patches/`) |
| Fantasia Gameplay Hack v0.1 (Genesis / Mega Drive, tryphon) | [RHDN #8579](https://www.romhacking.net/hacks/8579/) (IPS committed in `roles/install_rom_patches/files/`; zip archived at `ROMS_FINAL/PC/mods/romhacks/fantasia-0.1.zip` and `ROMS_FINAL/genesis/romhack-patches/`) |
| Master System Sonic Genesis Mod, Hang-On Enhanced, and Lunar Skirmish | [Sonic](https://www.smspower.org/Hacks/SonicTheHedgehog-SMS-Genesis-Mod) · [Hang-On](https://www.smspower.org/Hacks/HangOn-SMS-Enhanced-Mod) · [Lunar Skirmish](https://www.smspower.org/Homebrew/LunarSkirmish-SMS) · [install notes](sms-master-system-hacks.md) |
| Daytona USA Ultimate (Saturn) | Circuit Edition (Japan) rebuilt with Daytona USA's handling, cars, road physics, sounds, title and attract | [AJBats/daytona-cce95](https://github.com/AJBats/daytona-cce95) · [doc](daytona-ultimate.md) |
| Gran Turismo PSP Career v1.2 (PSP, `UCUS98632`) | Full 289-event GT4-style career mode, 46 added cars, 5 restored cut tracks, 8-car grids, and 5-tab tuning shop (`Gran-Turismo-PSP-Career-v1.2.xdelta` staged in `ROMS_FINAL/psp/romhack-patches/` and built to `roms_mid/psp/Gran Turismo.cso`) | [Memetrix/gran-turismo-psp-career](https://github.com/Memetrix/gran-turismo-psp-career) · [installer](https://memetrix.github.io/gran-turismo-psp-career/) · [doc](rom-patches.md) |
| Donkey Kong DX v1.0 (GBC, kensuyjin33 / Jorge2D / toruzz / marc_max) | Full Game Boy Color remaster of 1994 Game Boy *Donkey Kong* across all 100 levels with slowdowns removed and RetroAchievements support (BPS committed in `roles/install_rom_patches/files/`; zip archived in `ROMS_FINAL/PC/mods/romhacks/donkey_kong_dx_v1.zip` and `ROMS_FINAL/gbc/romhack-patches/`) | [marcrobledo.com/game-boy/donkey-kong-dx](https://www.marcrobledo.com/game-boy/donkey-kong-dx/) · [doc](rom-patches.md) |
| Naming hacks cleanly in ES-DE | [doc: esde-romhack-names.md](esde-romhack-names.md) |

---

**See also** (commercial games / emulators, out of scope for this page):
[NexusMods mod sets](nexusmods.md) · [PC racing games](pc-racing.md) ·
[Windows/Wine installers](external-installers.md) · [Xenia (Xbox 360)](xenia-manager.md) ·
[GT money cheats (GT1–GT6)](gt-money-cheats.md).
