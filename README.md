# fl-studio-smk37

**[Türkçe](README.tr.md)**

An FL Studio controller script for the **M-VAVE SMK-37 Pro** on its stock firmware.

| SMK-37 | FL Studio |
|---|---|
| faders 1–4 | mixer tracks 1–4 · FADER BANK: 5–8, 9–12, 13–16 |
| K1, K2 | the selected channel's volume and pan |
| K3–K8 | the selected channel's plugin: parameters 1–6 (the name and value in the hint bar) |
| `<` `>` | the previous / next channel |
| PLAY · REC · SEQ | play/pause · record · stop |
| keys, pads | notes to the selected channel (select an FPC to play drums on the pads) |
| wheels | pitch bend and mod, as they come |

> **Status: waiting for the measurement.** What each control sends is measured on a keyboard with
> [smk37-midi-map](https://github.com/anilalperoner/smk37-midi-map) and written into the script by
> `tools/make_map.py`. Until that measurement is in, the script maps nothing and passes every message to FL Studio
> as it comes (installing it changes nothing yet). The script itself is tested with a made-up measurement.

## Install

FL Studio 20.8.4 or later, Windows or macOS.

1. Make a folder `SMK-37 Pro` in FL Studio's hardware scripts folder and put `device_SMK37.py` in it:
   - Windows: `Documents\Image-Line\FL Studio\Settings\Hardware\SMK-37 Pro\device_SMK37.py`
   - macOS: `Documents/Image-Line/FL Studio/Settings/Hardware/SMK-37 Pro/device_SMK37.py`
2. FL Studio: **Options → MIDI settings**, select the SMK-37's input, set **Controller type** to
   **M-VAVE SMK-37 Pro (user)**, enable it.
3. View → Script output shows the script's messages.

## Make the map

```sh
git clone https://github.com/anilalperoner/smk37-midi-map
# measure (smk37-midi-map's README), then:
python3 tools/make_map.py ../smk37-midi-map/maps/stock-v016.json
```

The block between `# BEGIN MAP` and `# END MAP` is rewritten; two controls on the same message: the second is left
out, with a warning. A different MIDI Suite setup or mode: measure it under its own label and make the map from that.

Notes: FL Studio's fader at the top is above 0 dB (FL puts 0 dB at 80 %), as on most controllers.

## Tests

`python3 tests/test_script.py`: the script with stand-in FL Studio modules and a made-up measurement.

## Licence

By Anıl Öner ([aniloner.com](https://aniloner.com)). MPL-2.0 ([LICENSE](LICENSE)). Unofficial; not affiliated with
M-VAVE or Image-Line.
