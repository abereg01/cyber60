# Keyboard: Cyber60 + Prospector dongle

A white **4pplet Cyber60** running [ZMK](https://zmk.dev), with GMK Shoko caps. The keymap, the screen
and ZMK Studio run on the **Prospector dongle** (a XIAO nRF52840 with a 1.69" screen): the keyboard is
its split peripheral and only sends key positions.

```
Computer ←USB── Prospector dongle (keymap, Shoko screen, Studio)
                    └──BLE── Cyber60 (keys, battery, buzzer)
```

The knob's dock is being redrawn as the **hub**: the dongle's XIAO moves into it, and the knob and the
light bar join as extra ZMK halves ([`../knob/README.md`](../knob/README.md)).

Paths below are relative to this folder, `keyboard/`.

## Layers

| # | Layer | How | Screen colour |
|---|-------|-----|---------------|
| 0 | BASE | default. Letters, digits and symbols **auto-shift** (hold 175 ms) | white |
| 1 | SCROLL | press the encoder (toggle): it scrolls instead of changing volume. Idle while a Del switch sits in the encoder's spot (since 2026-11-06) | purple |
| 2 | GAMING | double-tap the bottom-right corner key (toggle): plain keys, no combos | red |
| 3 | FN | hold Space: F-keys, arrows on HJKL, ^Z/^X/^C/^V, Home/End | green |
| 4 | SYSTEM | hold SYS: media, desktops, Win+Tab, passwords, bootloader, Studio unlock | blue |

**Combos** (BASE and SCROLL): A+S = Ctrl+A, S+D = Ctrl+S, X+C = copy, C+V = paste, X+V = cut, both
Shifts = Caps Word. On SYSTEM: D+F = put the **dongle** in bootloader mode, to flash it in place.

**Sounds** (the PCB has a buzzer but no LEDs): a rising "da-ding" when the keyboard reaches the dongle
(after power-on, waking from sleep, or a lost link), falling when the link has been gone for 3 s, two
beeps at 20 % battery and four at 10 %. `src/buzzer.c`; volume and thresholds in `config/cyber60.conf`.

The keymap is `config/cyber60.keymap` (the layer order matters: see the comment at its top). The
dongle's `prospector_dongle.keymap` just includes it. `tools/draw.sh` redraws `keymap.png` from it, with
[keymap-drawer](https://github.com/caksoylar/keymap-drawer) in Docker. The base layer copies the Rama
M60-A, so muscle memory carries over.

<img src="keymap.png" alt="The keymap: BASE, GAMING, FN and SYSTEM" width="560">

## The screen

**Shoko**: the three Pantones on GMK Shoko's kit sheet (656 C pale, 5425 C slate, 2975 C aqua). BASE is
white; every other layer's scene has its own colour (FN green, SYSTEM blue, GAMING red), with a huge pale
katakana word behind it, and a keycap-row wipe runs between layers. A mini keyboard echoes your presses,
and modifiers show as keycaps. The code is in `boards/shields/prospector_screen/src/layouts/shoko/`;
`tools/shoko/preview.sh` previews it without flashing.

## Building and flashing

GitHub Actions (`build.yaml`, run by `../.github/workflows/build.yml`) builds the keyboard, the dongle
and two settings-reset images on every push, **without** the password macros. Builds with passwords are
made locally on the OMV box, in ZMK's own Docker image:

```bash
keyboard/tools/build.sh              # keyboard + dongle + settings_reset → keyboard/firmware/
keyboard/tools/build.sh dongle       # just the dongle
keyboard/tools/build.sh update       # refresh ZMK/Zephyr (pinned to ZMK main in config/west.yml)
```

| File | Flash to |
|------|----------|
| `firmware/cyber60.uf2` | the keyboard: SYSTEM + Flash (the Ctrl/Bsp key), or double-tap reset, then drag the file onto the drive |
| `firmware/dongle.uf2` | the Prospector: SYSTEM + D + F on the keyboard (or double-tap the XIAO's reset), drag the file |
| `firmware/reset-*.uf2` | either, to wipe Bluetooth bonds; then flash the normal file |

To pair from scratch: flash both resets, let each boot once, flash the normal files, plug the dongle in
first, then switch the keyboard on.

**ZMK Studio** runs on the dongle: plug it in, open <https://zmk.studio>, press SYSTEM + Left Shift to
unlock, and remap without reflashing. (VIA and Vial are QMK things and don't work with ZMK.) Studio costs
about 15 KB of the XIAO's RAM; if the dongle ever acts up, try `CONFIG_ZMK_STUDIO=n` first.

**How the repo is a ZMK config.** ZMK's GitHub workflow wants the config folder at the top of the repo
and loads the repo as a module from `zephyr/module.yml` at its root. So `config` at the root is a link
to `keyboard/config`, and the root `zephyr/module.yml` points into `keyboard/` (board, shields, sources,
Kconfig). Keep both when moving things.

## Secrets

This repository is public, and so are its GitHub Actions artifacts, which anyone with a GitHub account
can download. So no secret goes into git or CI.

**Password macros:** `config/secrets/` is gitignored. `python3 keyboard/tools/make-passwords.py` asks for
each password at a hidden prompt and writes `passwords.dtsi` (mode 600); build it with
`keyboard/tools/build.sh dongle`, never in CI. A macro sends key positions, so each one is made for the
keyboard layout the computer uses (`--pw1`/`--pw2`). `firmware/` is gitignored and private (700):
`dongle.uf2` holds the passwords in plain bytes.

## To do

- Keymap odds and ends: the `&none` keys marked TODO in the keymap, and whether the M60-A's `~/.` macro
  comes along. (Del got its home on 2026-11-06: a switch where the encoder was.)

## Where things come from

- `boards/4pplet/cyber60/`, `dts/bindings/buzzer/`: the Cyber60 board from
  [4pplet/zmk-config-4pplet](https://github.com/4pplet/zmk-config-4pplet) (MIT), with two marked local
  changes: `CMakeLists.txt` builds neither the LED code (no LEDs on this PCB) nor 4pplet's buzzer code
  (`src/buzzer.c` replaces it), and `Kconfig.defconfig` only defaults USB HID on when the board is the
  central. Re-apply both if you update from 4pplet.
- `boards/shields/prospector_screen/`, `drivers/`, `include/`, `src/events`, `src/split`,
  `src/behaviors/behavior_caps_word.c`: the screen code from the KLOR repo, itself based on
  [carrefinho/prospector-zmk-module](https://github.com/carrefinho/prospector-zmk-module) (MIT). Kconfig
  options keep their `CONFIG_PROSPECTOR_*` names, and the dongle shields are called `prospector_*` on
  purpose: ZMK also tries a shield's name with suffixes stripped, so `cyber60_dongle` would load the
  keyboard's own `cyber60.conf`.
- Fonts: Dela Gothic One and M PLUS Rounded 1c (SIL Open Font License).
