# RGB156 · maximum odpovídající 80 % původního jasu

Volitelná varianta pro **EMOS ZIW249R, KZ52P4-V1.2, CBU BK7231N, 63 RGB adres**. Pro plný rozsah zůstává k dispozici [standardní varianta](../../README.md).

RGB156 se hodí například tehdy, když ze stejného zdroje jako LED napájíte přes vhodný měnič také ESP32 s displejem. Omezením LED lze získat rezervu a snížit riziko resetů při poklesu napětí. Výstupní proud zdroje, úbytek napětí na lištách, odběr dalších zařízení a chování při startu ověřte měřením. P8 v režimu AlwaysHigh může během restartu krátce přerušit napájení.

## Jak se změní jas

Posuvník v HA a na webu zůstává v rozsahu 0–100 %. Ověřená konfigurace hlavního světla v OpenBeken má zapnutou gama korekci 2,2 a kalibraci RGB 1,0. Při plné bílé a jasu 80 % tak původní ovladač posílá přibližně `255 × 0,80^2,2 = 156,08` na kanál. Pouhé omezení na 80 % rozsahu bajtu by dovolilo vyšší výstup (204 z 255).

| Posuvník hlavního světla | Přibližný ekvivalent původního posuvníku při gama 2,2 |
|---:|---:|
| 0 % | 0 % |
| 25 % | 20 % |
| 50 % | 40 % |
| 75 % | 60 % |
| 100 % | 80 % |

Ovladač přepočítá každý bajt těsně před kódováním SPI podle `round(x × 156 / 255)`. Maximum je 156 z 255. Stejný limit platí i pro segmenty z MQTT, webový panel, PixelAnim, SetPixel a SetRaw přes SM16703P. Tyto režimy mohou obcházet gama korekci hlavního světla. U nich je poměr výstupních hodnot přibližně 61,2 % původních hodnot. Efekty při čtení předchozí barvy dostanou původní hodnotu, takže se limit při opakovaném vykreslení nehromadí.

Firmware neměří proud. Hodnota na posuvníku neudává procento příkonu zdroje ani přesný světelný tok. Při jiné gama křivce se změní ekvivalent na původním posuvníku, strop 156 zůstane.

## Instalace na funkční OpenBeken

1. Ověřte typ čipu a [konfiguraci](../../README.md#konfigurace-openbeken). Uložte vlastní zálohu flash, nastavení a souborů LittleFS. Pro první přechod z Tuya použijte [návod přes UART](../../docs/flash.md).
2. Lokálně sestavte variantu podle postupu níže a porovnejte její SHA-256 se [součtem](SHA256SUMS). Při odlišném součtu považujte obraz za nové, samostatně neověřené sestavení. Před nasazením ověřte jeho funkce na zkušebním kusu se zálohou a možností obnovy. Pro OTA aktualizaci OpenBekenu zajistěte stabilní napájení. Soubor RBL je určen pro OTA.
3. Po restartu ověřte verzi `1.18.326-RGB156`, běh SM16703P a PixelAnim, připojení MQTT a zachování souborů. Není třeba měnit HA, panel ani přidávat `led_dimmerScale 0.8`. Další přepočet by jas omezil dvakrát.
4. Volitelný [autoexec.bat](autoexec.bat) přidává před inicializaci pixelů řádek `if $rebootReason==0 then led_dimmer 50`. Po připojení napájení nastaví hlavní posuvník na 50 %, tedy přibližně 40 % původního posuvníku při gama 2,2. Softwarový restart podmínku nespustí. Samostatné segmenty přijímají vlastní jas.
5. Pro návrat k plnému rozsahu nahrajte oficiální [OpenBK7231N 1.18.326](https://github.com/openshwprojects/OpenBK7231T_App/releases/tag/1.18.326) přes OTA. Běžná aktualizace na standardní firmware vlastní limit také odstraní.

## Zdroj a ověření

[Patch](EMOS-RGB156.patch) vychází z [OpenBeken 2d1e672](https://github.com/openshwprojects/OpenBK7231T_App/tree/2d1e67227bb21eba531d422e5c0434c21793951a) s SDK OpenBK7231N `07fd9e0e2da0aabaddab00be2a897589be235158`. Změna se týká pouze drv_sm16703P.c. Paměť pro původní hodnoty má 189 bajtů. Tato varianta je určena výhradně pro konfiguraci 63 RGB adres.

### Místní sestavení pro Linux x86-64

V prostředí podle [Dockerfile OpenBekenu](https://github.com/openshwprojects/OpenBK7231T_App/blob/2d1e67227bb21eba531d422e5c0434c21793951a/docker/Dockerfile) spusťte z kořene tohoto repozitáře následující příkaz. Potřebujete síťové připojení a prostor pro dočasnou kopii zdrojů, SDK a nástrojů. Sestavovací skripty stažených projektů se spustí pod vaším účtem. Použijte izolované prostředí bez přístupových údajů.

```sh
python3 variants/RGB156/build.py
```

Skript stáhne uvedenou revizi a závislosti, použije patch a otestuje 48 384 kombinací vstupní hodnoty a adresy kanálu včetně zpětného dekódování SPI. Potom spustí sestavení pro BK7231N s ARM GCC 4.9.3 a výchozí variantou 0. Do aktuálního adresáře uloží `OpenBK7231N_1.18.326-RGB156.rbl` a vypíše SHA-256. Existující soubor nepřepíše. Nic nenahrává do zařízení ani na GitHub.

SDK přebírá verzi do hlavičky RBL z proměnné `CURRENT_TIME`. Skript nastaví tuto hodnotu i `APP_VERSION` na `1.18.326-RGB156`. Zkontroluje oddíl, verzi, délky a obě CRC. Za ukončením názvu oddílu a verze vynuluje proměnlivou výplň, přepočítá CRC hlavičky a ověří zachování všech bajtů za hlavičkou.

[SHA256SUMS](SHA256SUMS) identifikuje původní obraz. Nové sestavení může mít jiný čas, obsah i součet. Kontroly CRC nepotvrzují funkčnost zařízení. Před dalším šířením ověřte podmínky aplikace, SDK a dalších závislostí.

### Původní ověření na zařízení

Na testovaném kusu byla po OTA ověřena verze, inicializace ovladačů, zachování panelu a připojení MQTT. Měření příkonu ani zátěžová zkouška dalšího MCU nebyly součástí tohoto ověření.
