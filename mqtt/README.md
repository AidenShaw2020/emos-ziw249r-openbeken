# Home Assistant přes MQTT Discovery

Výsledkem je hlavní světlo RGB s jasem a šesti efekty a až 63 individuálních RGB světel. Hlavní entita nenabízí teplotu bílé. Instalace vlastního doplňku do HA není potřeba.

## Příprava

1. Ověřte [místní test barev](../README.md#první-test). V OpenBeken nastavte MQTT a ověřte stav **connected**. V Home Assistantu nastavte [integraci MQTT](https://www.home-assistant.io/integrations/mqtt/) na stejný broker a zapněte Discovery.
2. Zjistěte dlouhý název zařízení z titulku stránky OpenBeken a ID MQTT z konfigurace nebo z pole `mqtttopic` na `/api/info`. Pokud už používáte automatické Discovery, ověřte také identifikátor zařízení v HA. Dodržte velikost písmen.
3. Připravte Python 3.9+ a pro odesílání klienta [mosquitto_pub](https://mosquitto.org/man/mosquitto_pub-1.html). Přihlašovací údaje a případné TLS nastavte v soukromé konfiguraci klienta Mosquitto podle jeho dokumentace. Účet pro publikaci potřebuje právo zapisovat do příslušných témat Discovery. Hesla neukládejte do tohoto projektu.

## Vygenerování a kontrola

Spusťte z kořene repozitáře. Všechny názvy jsou ilustrační. Při více svítidlech zvolte pro každé vlastní prefix a dále jej neměňte.

```sh
python3 mqtt/discovery.py --device OpenBK7231N_AABBCCDD --client obkAABBCCDD \
  --prefix emos_lines > discovery-output.json
```

Bez `--publish` skript pouze vypíše slovník témat a jejich JSON zpráv. Zkontrolujte `dev.ids`, `cmd_t` a adresy v první a poslední entitě. Pro vlastní kořen Discovery použijte `--root`. Počet aktivních adres lze omezit pomocí `--count 7`. Výchozí hodnota je 63. Snížení počtu samo neodstraní dříve publikované entity.

## Publikace

```sh
python3 mqtt/discovery.py --device OpenBK7231N_AABBCCDD --client obkAABBCCDD \
  --prefix emos_lines --host broker.example.org --port 1883 --publish
```

Příkaz odešle konfigurační zprávy s QoS 1 a příznakem retain. Pro MQTT přes TLS nastavte odpovídající port a konfiguraci klienta. Při chybě odesílání se skript zastaví. Se stejnými identifikátory jej můžete spustit znovu.

- **Hlavní světlo** používá stejné téma a ID jako výchozí OpenBeken Discovery. Přepíše konfiguraci této jedné entity. Předem si uložte případné vlastní úpravy. Ruční opakování vestavěného Discovery může nabídku teploty vrátit. V takovém případě zopakujte publikaci.
- **Segment 01** ovládá adresu 0, **Segment 02** adresu 1 a **Segment 63** adresu 62. Vyzkoušejte první dva v různých barvách a jeden zhasněte. Ke změně celé scény slouží hlavní světlo.
- **Stav je odhadovaný.** Segmenty vycházejí z posledních příkazů HA. Globální změny, animace ani webový panel neaktualizují stav jednotlivých entit v HA. Při neznámé barvě a jasu se použije bílá na 20 %. Pro přesnou scénu pošlete současně barvu a jas.
- Šablony používají výchozí ID jako `light.emos_lines_segment_01`. Pokud HA přiřadí jiné ID, opravte ho nebo upravte odkazy v šabloně. Uživatelský název můžete měnit nezávisle.
- Při odebrání vlastní entity odešlete prázdnou retained zprávu jen do jejího přesného tématu `.../config`. Pozor na hlavní entitu sdílenou s OpenBeken.

## Samostatný test bez generátoru

V nástroji pro publikaci MQTT použijte téma `cmnd/obkAABBCCDD/backlog` s vlastním ID klienta. U povelů ponechte retain vypnutý. Následující zpráva nastaví jen druhý segment na zelenou při 20 % jasu.

```text
Anim -1;SM16703P_SetPixel 1 0 51 0;SM16703P_Start
```

Vypnutí stejného segmentu:

```text
Anim -1;SM16703P_SetPixel 1 0 0 0;SM16703P_Start
```

Při nedostupnosti entity zkontrolujte zprávu `online` na `obkAABBCCDD/connected`. Pro podrobnosti viz [MQTT Light](https://www.home-assistant.io/integrations/light.mqtt/).
