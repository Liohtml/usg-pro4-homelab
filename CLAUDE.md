# Übergabe: Homelab-Firmware für das USG-Pro-4

Dieses Projekt wurde in einem Claude-Chat begonnen. Hier steht alles, was zum Weiterarbeiten nötig ist. Mit dem Nutzer Deutsch sprechen, kurz und ohne unnötigen Fachjargon.

## Ziel

Eigene Firmware auf OpenWrt-Basis für ein Ubiquiti USG-Pro-4 (EOL). Einsatz: Homelab, nicht als einziger Internet-Router. Die Bedienung steht in `README.md`.

## Stand

- Repository: https://github.com/Liohtml/usg-pro4-homelab (öffentlich, seit 25.12.2026). Der erste Bau läuft über Actions, Ergebnis dort nachsehen.
- **Unser Image ist noch nicht auf echter Hardware getestet.** Den Patch 0001 haben zwei Leute im PR erfolgreich getestet, siehe unten.
- Commits laufen über die GitHub-noreply-Adresse, nur in diesem Repository eingestellt. Bei einem neuen Klon wieder setzen.
- Beim Nutzer vorhanden: Gerät (vermutlich, nachfragen), ein USB-Stick und ein Kabel. Offen ist, ob es das Stromkabel (C5, Kleeblatt) oder das Konsolenkabel (USB auf RJ45) ist. Beide werden gebraucht.
- Der Rechner des Nutzers läuft mit Windows.

## Nächste Schritte

1. Nutzer fragen, welches Kabel er hat (Strom C5 oder Konsole).
2. Actions-Lauf beobachten, Baufehler beheben.
3. Artefakt `usg-pro4-homelab` herunterladen, Prüfsummen vergleichen, `usg-ram.bin` und `usg-install.tar` auf den FAT32-Stick.
4. Serielle Konsole (115200, 8N1): Startprotokoll und `printenv` mitschneiden und als Datei sichern. In `bootcmd` muss `vmlinux.64` vorkommen, sonst nicht installieren.
5. RAM-Start, `usg-backup`, `usg-probe`, Tests. Siehe README, Schritte 3 bis 5.
6. Erst danach installieren.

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

Nicht geprüft: vollständiger Bau, GitHub-Workflow, RAM-Start, Netzwerkports, `sysupgrade`, IPv6.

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
