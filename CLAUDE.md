# Übergabe: Homelab-Firmware für das USG-Pro-4

Dieses Projekt wurde in einem Claude-Chat begonnen. Hier steht alles, was zum Weiterarbeiten nötig ist. Mit dem Nutzer Deutsch sprechen, kurz und ohne unnötigen Fachjargon.

## Ziel

Eigene Firmware auf OpenWrt-Basis für ein Ubiquiti USG-Pro-4 (EOL). Einsatz: Homelab, nicht als einziger Internet-Router. Die Bedienung steht in `README.md`. Die Bilder dort zeichnet `docs/bilder/zeichnen.py`, SVG-Dateien nicht von Hand ändern.

## Stand (26.12.2026)

- Repository: https://github.com/Liohtml/usg-pro4-homelab (öffentlich). Commits laufen über die GitHub-noreply-Adresse, nur in diesem Repository eingestellt. Bei einem neuen Klon wieder setzen. Dateien immer einzeln stagen, nie `git add -A`.
- **Bau:** erfolgreich (Actions-Lauf 51844122603, Commit f81b97b, 57 Minuten). Das Image liegt lokal in `out/` und auf dem Stick, die Prüfsummen stimmen. Der Vorgänger 8062b85, mit dem die Tests im RAM (Tempo, LAN 2, Dauerlauf) liefen, liegt in `out/alt-8062b85`.
- **RAM-Start auf dem echten Gerät erfolgreich.** Geprüft: beide Kerne, 2 GB RAM, eMMC mit p1 bis p3, USB-Stick, LAN 1, LAN 2 und WAN 1 mit 1000 Mbit, DHCP auf beiden Seiten, Internet, DNS, IPv6-Adresse am WAN, SSH, Weboberfläche mit HTTPS, Messwerte auf Port 9100. Die Lüfter drehen, das Gehäuse war nach rund 25 Minuten nicht heiß (Angabe des Nutzers). Der Schreibzähler des eMMC blieb auf 0. Über Nacht lief das RAM-System mehr als 10 Stunden ohne Fehler.
- **Sicherung gut:** `usg-backup` meldete `FERTIG`, beide Lesevorgänge identisch. Sie liegt auf dem Stick (`usg-backup-1`) und als geprüfte Kopie auf dem PC in `konsole/usg-backup-1`.
- **Tempo:** Laptop zu USG 529 Mbit/s, USG zu Laptop 941 Mbit/s (iperf3 direkt mit dem USG). Internet-Download durchs USG 93 Mbit/s bei höchstens 14 % Last auf einem Kern, da begrenzt also nicht das USG. Reines Routing mit Gigabit ist nicht gemessen, dafür fehlt ein PC hinter WAN.
- **Installiert am 26.12.2026** (f81b97b, mit ausdrücklichem Ja des Nutzers, `sysupgrade -n`). Start vom eMMC mit dem originalen `bootcmd`, danach ein Neustart: Einstellungen, Schlüssel und Zertifikat bleiben erhalten, Internet, DNS, Weboberfläche und Messwerte laufen, Werbefilter mit 341 111 Domains. Nach einem Neustart ist das Gerät nach etwa 45 s erreichbar, der Werbefilter braucht rund eine Minute länger und zeigt so lange 0 Domains.
- Der originale Kernel liegt noch als `vmlinux.64.previous` auf p1. Das originale Root-Dateisystem auf p2 ist überschrieben, zurück geht es nur mit der Sicherung.
- **Es ist noch kein Root-Passwort gesetzt.** Das macht der Nutzer selbst.
- Mitschnitte (Originalstart, `printenv`, RAM-Start) und eine Kopie von boot0, boot1 und eeprom liegen außerhalb des Repositorys im Nachbarordner `konsole/`. Sie enthalten MAC-Adresse und Seriennummer. Dort liegt auch `usg-probe.txt`.
- Der Rechner des Nutzers läuft mit Windows und WSL.

### Konsole

- Dem USB-Konsolenkabel (Prolific, COM9) fehlt die **Masse**. Es geht nur mit einer zusätzlichen festen Verbindung zwischen Laptop- und USG-Gehäuse. Ohne sie kippen Zeichen, dann nie im Bootloader tippen. Mit angestecktem Laptop-Ladegerät war sie ebenfalls gestört.
- Vor jedem Befehl im Bootloader das Echo mit dem Gesendeten vergleichen, erst dann Enter schicken.
- `bootdelay` ist 0: ab der Meldung `U-Boot` laufend Leerzeichen senden, dann hält er an.
- `printenv`: `bootcmd` lädt `vmlinux.64` vom eMMC (passt), `loadaddr=0x20000000`.

### Offene Mängel

- **Werbefilter (behoben und im Bau f81b97b bestätigt):** adblock lud die Listen nur einmal beim Start und blieb leer, wenn WAN später kam. `90-homelab` setzt jetzt `adb_trigger='wan'` und lädt täglich um 4:30 Uhr neu. Beides am Gerät getestet.
- **HTTPS-Zertifikat:** Im RAM-System gültig von 2001 bis 2002, weil dort alle Dateien das Datum 1970 tragen und das Gerät keine Uhr mit Batterie hat. Im installierten System stimmt es (gültig vom 19.12.2026 bis 20.01.2028).
- **Temperatur:** kein `hwmon`, es lässt sich nichts auslesen. Am I2C-Bus 0 antworten 0x33, 0x4d, 0x4e und 0x53. 0x4d und 0x4e könnten Temperaturfühler sein, noch nicht untersucht.

## Nächste Schritte

1. Prüfen, ob der Nutzer ein Root-Passwort gesetzt hat.
2. VLANs einrichten, falls gewünscht (README, Schritt 7). Auf dem Gerät noch nicht getestet, LAN 1 als Zugang benutzen.
3. Weiter mit dem Fahrplan unten.

## Sicherheitsregeln

- Im Bootloader nur `printenv`, `usb start`, `usb part`, `fatls`, `fatload` und `bootoctlinux` benutzen. Niemals `saveenv`, `erase`, `protect`, `cp` auf Flash-Adressen oder ein Bootloader-Update.
- Kein `sysupgrade` und kein `usg-restore` ohne vollständige Sicherung (Meldung `FERTIG`) **und** ausdrückliches Ja des Nutzers direkt davor.
- Meldet `usg-backup` unterschiedliche Lesevorgänge: abbrechen, nicht installieren.
- `printenv`, `usg-probe.txt` und die Sicherungen enthalten MAC-Adressen und evtl. Seriennummern. Nicht committen.

## Entscheidungen

- **Basis OpenWrt v25.12.7** (Commit 9b2171e9, Kernel 6.12.122) statt `main` (Kernel 6.18), weil stabil. Patch 0001 passt auf beide.
- **Patch 0001** ist der offene PR 24786 (Stand bdbecb47958b). Vor größeren Änderungen prüfen, ob er inzwischen aufgenommen oder erneuert wurde.
- **Patch 0002** ist von uns: Der PR trägt das Gerät nicht in `79_move_config` ein, dadurch gingen bei `sysupgrade` alle Einstellungen verloren. Am 25.12.2026 hat kristjan-jonsson im PR genau diese Änderung vorgeschlagen und auf echter Hardware bestätigt. Ein eigener Hinweis ist damit überflüssig. Übernimmt der PR sie, fällt Patch 0002 weg.
- **Paketquellen** kommen über die GitHub-Spiegel, mit den festen Commits des Releases.
- **LAN 10.10.1.1/24**, damit es hinter FritzBox & Co. keinen Konflikt gibt. Nur `eth2` ist WAN, `eth3` bleibt frei.
- **`/etc/config/homelab`** ist die Marke, damit `90-homelab` nach Updates keine Einstellungen überschreibt.
- IoT und Gast dürfen nicht ins private Netz hinter WAN (Regeln `private_iot`, `private_gast`).

## Was geprüft wurde

- `./build.sh --check` läuft durch, 234 Pakete ausgewählt.
- Kernel 6.12.122 mit allen OpenWrt-Patches und dem Geräte-Patch kompiliert (gcc 12, nur `vmlinux`). Der Device Tree kompiliert fehlerfrei und lässt sich einbetten.
- Erster Start mit echtem `config_generate` und `uci` simuliert, Firewall mit echtem `fw4` erzeugt und mit `nft -c` geprüft. Simuliert wurde nur ubus.
- `homelab-vlans`: apply, confirm, rollback und automatische Rücknahme.
- `usg-backup` und `usg-restore` unter busybox ash mit Testdateien, auch mit fehlerhaftem Lesen, defekter Sicherung und laufendem System. Alle Pfade lassen sich über Umgebungsvariablen umlenken (`EMMC`, `PROC_MTD`, `MTD_DEV`, `PROC_MOUNTS`).

Auf dem Gerät geprüft: siehe Stand. Nicht geprüft: WAN 2, SFP, Routing mit Gigabit, `homelab-vlans` und `usg-restore` auf dem Gerät, `sysupgrade` mit Erhalt der Einstellungen (ohne `-n`), IPv6 fürs LAN.

## Fremde Tests auf echter Hardware

Aus den Kommentaren zu PR 24786 (think-techDE 11.12.2026, kristjan-jonsson 25.12.2026). Beide mit PR-Stand bdbecb4, aber **OpenWrt-Snapshot mit Kernel 6.18.44**, nicht mit unserem 25.12.7.

- Funktioniert: RAM-Start vom USB-Stick mit dem originalen U-Boot, 2 Kerne, 2 GB RAM, alle vier RJ45-Ports mit 1000 Mbit, MAC-Adressen, LEDs, Reset-Taster, USB, `sysupgrade` auf den eMMC, Start vom eMMC mit dem originalen `bootcmd`.
- Ladebefehl dort: `fatload usb 0:1 $(loadaddr) DATEI`.
- Normal beim Start: rund 8 s Pause bei `Extended Query` und die Meldung `physmap-flash ... error -22`. Nicht mit `bank-width` "reparieren", sonst geht die gemeinsame Sperre von NOR und eMMC verloren.
- Der Watchdog löst vermutlich schon nach etwa 10 s statt 30 s aus (aus dem Code hergeleitet, nicht gemessen).
- Von niemandem getestet: SFP, Durchsatz, IPv6, Dauerbetrieb.

## Hardware

- Cavium CN6120, 2 × 1 GHz, 2 GB RAM, Board UBNT_E220, U-Boot 2012.04.01
- 8 MB NOR (Bootloader). Der sichtbare Teil ist über `mtdparts` schreibgeschützt.
- 4 GB eMMC: p1 FAT mit `vmlinux.64`, p2 Root-Dateisystem, dazu eine p3 (Inhalt unbekannt, `usg-backup` sichert sie mit). Takt im Device Tree auf 26 MHz begrenzt, weil das Schwestermodell E200 sonst fehlerhaft liest (OpenWrt-Issue 13762).
- eth0/eth1 = LAN 1/2 (PHY 4/5 an SMI0), eth2/eth3 = WAN 1/2 (PHY 0/1 an SMI1, Kombi mit SFP)
- Stromverbrauch bis 40 W, internes Netzteil

## Fahrplan danach

1. Lüfter und Temperatur: mit `usg-probe` I2C und GPIO auswerten.
2. SFP: Im Device Tree fehlt jeder `sfp`-Knoten. Zuerst I2C-Bus und GPIOs der Käfige finden.
3. Beschleunigung für den CN6120, Vorbild OpenWrt-PR 25645 und 25823 (nur CN5020).
