# fl-studio-smk37

**[English](README.md)**

Stok firmware'deki **M-VAVE SMK-37 Pro** için bir FL Studio kontrolcü script'i.

| SMK-37 | FL Studio |
|---|---|
| fader 1–4 | mixer kanalları 1–4 · FADER BANK: 5–8, 9–12, 13–16 |
| K1, K2 | seçili kanalın ses seviyesi ve pan'ı |
| K3–K8 | seçili kanalın eklentisi: parametre 1–6 (adı ve değeri ipucu çubuğunda) |
| `<` `>` | önceki / sonraki kanal |
| PLAY · REC · SEQ | çal/duraklat · kaydet · durdur |
| tuşlar, padler | seçili kanala notalar (padlerde davul çalmak için bir FPC seç) |
| tekerlekler | pitch bend ve mod, geldiği gibi |

> **Durum: ölçüm bekleniyor.** Her kontrolün ne gönderdiği [smk37-midi-map](https://github.com/anilalperoner/smk37-midi-map)
> ile bir klavyede ölçülüp `tools/make_map.py` ile script'e yazılıyor. O ölçüm gelene kadar script hiçbir şeyi
> eşlemez, her mesajı FL Studio'ya geldiği gibi iletir (kurmak henüz bir şey değiştirmez). Script'in kendisi uydurma
> bir ölçümle test edildi.

## Kurulum

FL Studio 20.8.4 ya da üstü, Windows ya da macOS.

1. FL Studio'nun donanım script'leri klasöründe `SMK-37 Pro` adlı bir klasör aç ve `device_SMK37.py`'yi içine koy:
   - Windows: `Belgeler\Image-Line\FL Studio\Settings\Hardware\SMK-37 Pro\device_SMK37.py`
   - macOS: `Documents/Image-Line/FL Studio/Settings/Hardware/SMK-37 Pro/device_SMK37.py`
2. FL Studio: **Options → MIDI settings**, SMK-37'nin girişini seç, **Controller type**'ı
   **M-VAVE SMK-37 Pro (user)** yap, etkinleştir.
3. View → Script output, script'in mesajlarını gösterir.

## Haritayı oluştur

```sh
git clone https://github.com/anilalperoner/smk37-midi-map
# ölç (smk37-midi-map'in README'si), sonra:
python3 tools/make_map.py ../smk37-midi-map/maps/stock-v016.json
```

`# BEGIN MAP` ile `# END MAP` arasındaki blok yeniden yazılır; aynı mesajı gönderen iki kontrolden ikincisi bir
uyarıyla dışarıda kalır. Farklı bir MIDI Suite ayarı ya da mod: kendi etiketiyle ölç, haritayı ondan oluştur.

Not: FL Studio'da fader en üstte 0 dB'nin üstündedir (FL 0 dB'yi %80'e koyar), çoğu kontrolcüdeki gibi.

## Testler

`python3 tests/test_script.py`: script'i sahte FL Studio modülleri ve uydurma bir ölçümle çalıştırır.

## Lisans

Anıl Öner ([aniloner.com](https://aniloner.com)). MPL-2.0 ([LICENSE](LICENSE)). Resmi değildir, M-VAVE ya da
Image-Line ile bağı yoktur.
