# Záloha a flash přes UART

Tento postup platí pro EMOS ZIW249R, PCB KZ52P4-V1.2 a modul CBU s BK7231N. Pokud již běží OpenBeken, přejděte na [nastavení GPIO](../README.md#konfigurace-openbeken).

## Připojení

Odpojte původní napájecí adaptér i LED díly. Použijte převodník USB–UART s logikou 3,3 V a stabilní napájení 3,3 V s dostatečnou proudovou rezervou. Nekombinujte dva zdroje a nepřivádějte 5 V na CBU. Před zapnutím zkontrolujte polaritu a případné zkraty.

![Orientační nákres desky s ploškami UART1, CEN, GND a 3,3 V](uart.svg)

Nákres ukazuje orientaci s výstupem k lištám nahoře. Popisky u krajů označují stranu převodníku. Ověřte plošky na skutečné desce podle [dokumentace modulu CBU](https://developer.tuya.com/en/docs/iot/cbu-module-datasheet?id=Ka07pykl5dk4u).

| Deska | Připojení |
|---|---|
| RXD1 | TX převodníku |
| TXD1 | RX převodníku |
| GND | Společná zem zdroje a převodníku |
| 3.3V | Regulovaných 3,3 V |
| CEN | Krátce spojit s GND při navazování spojení, poté uvolnit |

Pro zápis použijte UART1. Výstup V+ pro LED má jinou funkci než napájení modulu 3,3 V.

## Postup v BK7231GUIFlashTool

1. Stáhněte [BK7231GUIFlashTool](https://github.com/openshwprojects/BK7231GUIFlashTool/releases) a vyberte **BK7231N** a port převodníku.
2. Nejdříve proveďte samostatné úplné čtení flash. Při hlášce **Getting bus** krátce stáhněte CEN na GND a uvolněte. U ověřeného kusu má úplný obraz QIO 2 097 152 bajtů. Uložte ho mimo repozitář.
3. Čtení zopakujte a porovnejte obě kopie, například příkazem `shasum -a 256 prvni.bin druhy.bin`. Při neshodě ověřte napájení a zapojení, než začnete mazat. Samotná shoda dvou prázdných souborů nestačí.
4. Pro první flash zvolte obraz určený pro BK7231N a použitý nástroj. Flasher nabízí **Download latest from Web**. Ověřená verze projektu je [1.18.326](https://github.com/openshwprojects/OpenBK7231T_App/releases/tag/1.18.326). Soubor RBL pro OTA nepatří na začátek flash jako plný obraz QIO.
5. Spusťte **Backup and flash new**, při čekání na spojení zopakujte reset přes CEN. Tento režim po záloze automaticky začne mazat a zapisovat. Během zápisu neodpojujte napájení. Ověřte úspěšný výsledek v protokolu.
6. Vypněte zdroj 3,3 V, odpojte UART a překontrolujte desku. Po bezpečném sestavení použijte původní adaptér, připojte se k přístupovému bodu OpenBeken a nastavte vlastní Wi-Fi. IP adresu zjistíte v DHCP přehledu routeru.
7. Pokračujte [konfigurací OpenBeken](../README.md#konfigurace-openbeken).

Při obnově použijte vlastní zálohu stejného kusu a postup pro plný obraz podle [dokumentace flasheru](https://github.com/openshwprojects/BK7231GUIFlashTool#detailed-usage-instructions-bk72xx). Zálohu výrobního firmwaru nezveřejňujte.
