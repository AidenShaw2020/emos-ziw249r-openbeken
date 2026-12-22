# EMOS ZIW249R RGBIC s OpenBeken a Home Assistantem

> RGB156 je upravená varianta. Zdrojový archiv vynechává hotový RBL. Pro místní sestavení viz [postup](variants/RGB156/README.md). Podmínky SDK BK7231N a aplikace se posuzují samostatně.

Ověřeno na desce **KZ52P4-V1.2** s modulem Tuya CBU (BK7231N) a oficiálním [OpenBeken 1.18.326](https://github.com/openshwprojects/OpenBK7231T_App/releases/tag/1.18.326).

**Pokud fungují tlačítka, ale lišty nesvítí, zkontrolujte P8.** Na této revizi zapíná napájení LED vysoká úroveň na P8. Data odcházejí přes P16. Po nastavení P8 fungují barvy i animace se standardním časováním OpenBeken.

| Co potřebujete | Kde začít |
|---|---|
| Standardní varianta s plným jasem | [Oficiální firmware a nastavení](#konfigurace-openbeken) |
| Sdílený zdroj pro LED a další elektroniku | [Varianta RGB156 s maximem odpovídajícím 80 % původního posuvníku](variants/RGB156/README.md) |
| Přechod z původního firmwaru | [UART, záloha a flash](docs/flash.md) |
| Zprovoznění LED po flashi | [Konfigurace níže](#konfigurace-openbeken) |
| Webový panel v ovladači | [pixely.html](openbeken/pixely.html) a [autoexec.bat](openbeken/autoexec.bat) |
| Hlavní RGB světlo a až 63 samostatných světel | [Home Assistant přes MQTT Discovery](mqtt/README.md) |

## Konfigurace OpenBeken

V **Config → Configure Module** nastavte role podle tabulky. Označení P je číslo GPIO čipu. Před změnou ověřte revizi desky.

| GPIO | Role | Kanál | Účel |
|---|---|---|---|
| P8 | `AlwaysHigh` | 0 | Drží zapnuté napájení LED i při zhasnutí |
| P16 | `SM16703P_DIN` | 0 | Data RGB přes SPI MOSI |
| P9 | `IRRecv` | 0 | Vstup IR přijímače |
| P20 | `Btn` | 1 | První tlačítko |
| P22 | `Btn` | 2 | Druhé tlačítko |
| P23 | bez role | — | Mikrofon původního firmwaru, zde se nepoužívá |

Ostatní GPIO ponechte bez role. IR kódy a přiřazení efektů tlačítkům nejsou součástí nastavení. P8 je řídicí signál. Napájení příslušenství přímo z GPIO by mohlo čip poškodit.

1. Uložte role a restartujte ovladač. Připojte alespoň jednu svítící lištu. Samotná spojka pro kontrolu světla nestačí.
2. V aplikaci OpenBeken otevřete souborový systém LittleFS. Stáhněte si kopie stávajících souborů. Do kořenové složky nahrajte [pixely.html](openbeken/pixely.html) a [autoexec.bat](openbeken/autoexec.bat). Pokud máte vlastní startovací skript, sloučte příkazy a ponechte volný index 0 pro tlačítko panelu.
3. V krátkém startovacím příkazu odstraňte případnou duplicitní inicializaci SM16703P a PixelAnim. Spouštějte je jen jednou.
4. Restartujte a ověřte aktivní ovladače SM16703P, PixelAnim a HTTPButtons. Otevřete **Pixely a segmenty** nebo `http://ADRESA_OVLADACE/api/lfs/pixely.html`.

## První test

Následující příkaz do konzole přepíše předchozí obrazec. Rozsvítí první tři adresy červeně, zeleně a modře na 20 %.

```text
backlog Anim -1;SM16703P_SetPixel all 0 0 0;SM16703P_SetPixel 0 51 0 0;SM16703P_SetPixel 1 0 51 0;SM16703P_SetPixel 2 0 0 51;SM16703P_Start
```

Zhasnutí pouze druhé adresy při zachování ostatních barev:

```text
backlog Anim -1;SM16703P_SetPixel 1 0 0 0;SM16703P_Start
```

Čísla 1–63 v panelu i v HA odpovídají adresám 0–62. Tlačítka G1–G21 slouží k obarvení trojic. G2 zahrnuje adresy 3, 4 a 5, tedy segmenty 04–06. Pro vypnutí celé trojice použijte ⏻. Opětovné klepnutí na číslo vypne jednotlivý segment. Režim **Přebarvit** umožní přímou změnu jeho barvy.

Při testu na konkrétní sestavě se potvrdilo nezávislé ovládání sousedních adres. Inicializace 63 adres neudává počet připojených fyzických dílů. Pokud používáte rozbočovač, nejprve ověřte pořadí barev na jedné větvi.

## Co se při zprovoznění ukázalo

- Původní firmware požadoval SPI 6,6 MHz a pro bity používal bajty `C0` a `FC`. Standardní [drv_spiLED.c](https://github.com/openshwprojects/OpenBK7231T_App/blob/1.18.326/src/driver/drv_spiLED.c) používá čtyřbitové symboly `1000` a `1110`. [drv_spidma.c](https://github.com/openshwprojects/OpenBK7231T_App/blob/1.18.326/src/driver/drv_spidma.c) požaduje 3 MHz. Jde o hodnoty v kódu. Skutečná frekvence na vodiči nebyla změřena.
- Změna časování sama problém nevyřešila. Po zapnutí P8 fungoval i oficiální build. Speciální firmware není potřeba.
- Pokud změna segmentu vyvolá bílý záblesk, vynechte před zápisem `led_enableAll 1`. Tento příkaz může vykreslit globální barvu po celé liště. Panel zastaví animaci, upraví vybrané adresy a jednou zavolá `SM16703P_Start`.
- Při zhasnutí zůstává řídicí elektronika lišt pod napětím a má klidový odběr. Během restartu může napájení krátce vypadnout. Pro další zařízení na konci lišty nejprve ověřte napětí pod zátěží, rezervu zdroje a vhodný měnič.
- Webový panel uchovává návrh v prohlížeči. Změny z HA se do něj nepropisují. Jas a tlačítko **Odeslat** přepíší celou lištu uloženým návrhem.

## Rozsah

Repozitář obsahuje konfiguraci, webový panel a generátor MQTT Discovery. Firmware stahujte od autorů OpenBeken. Zálohy flash mohou obsahovat síťové údaje a klíče, uchovejte je soukromě.
