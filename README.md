# Homelab-Firmware für das USG-Pro-4

Ubiquiti liefert für das UniFi Security Gateway Pro 4 keine Updates mehr. Diese Firmware macht daraus wieder einen aktuellen Router fürs Homelab: OpenWrt 25.12.7 mit WireGuard, Werbefilter, Messwerten für Grafana und deutscher Weboberfläche.

[![Bau](https://img.shields.io/github/actions/workflow/status/Liohtml/usg-pro4-homelab/build.yml?branch=main&label=Bau&labelColor=2b3036)](https://github.com/Liohtml/usg-pro4-homelab/actions/workflows/build.yml)
[![OpenWrt 25.12.7](https://img.shields.io/badge/OpenWrt-25.12.7-1f5fbf?labelColor=2b3036)](https://github.com/openwrt/openwrt/tree/v25.12.7)
[![Kernel 6.12.122](https://img.shields.io/badge/Kernel-6.12.122-1f5fbf?labelColor=2b3036)](https://github.com/openwrt/openwrt/tree/v25.12.7)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/bilder/front-dunkel.svg">
  <img src="docs/bilder/front-hell.svg" width="100%" alt="Frontplatte des USG-Pro-4 als Anschlussplan. LAN 1 und LAN 2 führen zu deinen Geräten, die Oberfläche liegt auf 10.10.1.1. WAN 1 führt zum vorhandenen Router und bekommt seine Adresse per DHCP. Console und USB sind für Einbau und Rettung. WAN 2, SFP 1 und SFP 2 sind noch nicht in Betrieb.">
</picture>

Neu hier? Weiter mit der [Installation](#installation). Das Gerät startet nicht mehr? Direkt zur [Rettung](#rettung).

> [!NOTE]
> Die Firmware ist seit dem 26.12.2026 auf einem echten USG-Pro-4 installiert und in Betrieb. Was noch offen ist, steht unter [Noch nicht getestet](#noch-nicht-getestet).

## Was drin ist

| Funktion | Was du bekommst |
|---|---|
| **Fernzugriff** | WireGuard, auch mit QR-Code fürs Handy |
| **Werbefilter** | adblock, von Anfang an aktiv. Lädt seine Listen, sobald WAN verbunden ist, und täglich um 4:30 Uhr neu. |
| **Weniger Lag** | SQM hält die Leitung auch unter Last reaktionsschnell |
| **Getrennte Netze** | Server, IoT und Gäste mit einem Befehl aufteilen, siehe [VLANs](#vlans) |
| **Messwerte** | Für Prometheus und Grafana, dazu der Verbrauch pro Gerät in der Oberfläche |
| **Oberfläche** | LuCI auf Deutsch, mit HTTPS |
| **Werkzeuge** | Wake-on-LAN, LLDP, iperf3, tcpdump, htop |
| **Sicherheitsnetz** | Eigene Programme zum Sichern und Zurückspielen des Originals |

Die Messwerte liegen unter `http://10.10.1.1:9100/metrics`. SQM und die Software-Beschleunigung schließen sich aus. Wer SQM nutzt, schaltet die Beschleunigung unter *Netzwerk → Firewall* ab.

## Auf dem Gerät gemessen

| Prüfung | Ergebnis |
|---|---|
| LAN 1, LAN 2 und WAN 1 | je 1000 Mbit/s verbunden |
| Datenrate vom USG zum PC | 941 Mbit/s |
| Datenrate vom PC zum USG | 529 Mbit/s |
| Dauerlauf im RAM | über 10 Stunden ohne Fehler |
| Neustart | nach etwa 45 Sekunden wieder erreichbar |
| Werbefilter | rund 341.000 gesperrte Domains, lädt nach dem Start noch etwa eine Minute |

Die Datenraten stammen von iperf3 direkt mit dem USG. Wie schnell es zwischen WAN und LAN weiterleitet, ist noch nicht gemessen.

### Noch nicht getestet

- SFP 1, SFP 2 und WAN 2
- VLANs auf dem Gerät
- Zurückspielen der Sicherung auf dem Gerät
- Updates, bei denen die Einstellungen erhalten bleiben
- IPv6 für Geräte im LAN

## Installation

Bis einschließlich Schritt 5 läuft alles im Arbeitsspeicher. Strom weg, und das Original ist wieder da.

| Schritt | Was passiert | Ändert das Gerät? |
|---|---|---|
| [1. Firmware besorgen](#1-firmware-besorgen) | Zwei Dateien landen auf dem USB-Stick | nein |
| [2. Bootloader ansehen](#2-bootloader-ansehen) | Prüfen, ob dein Gerät passt | nein |
| [3. Im RAM starten](#3-im-ram-starten) | Probefahrt ohne Risiko fürs Original | nein |
| [4. Original sichern](#4-original-sichern) | Kompletter Speicher auf den Stick | nein |
| [5. Testen](#5-testen) | Anschlüsse, Internet, Temperatur | nein |
| [6. Installieren](#6-installieren) | Original wird ersetzt | **ja** |

**Das brauchst du**

- Netzkabel Schuko auf Kleeblatt (IEC C5)
- Konsolenkabel USB auf RJ45, Cisco-kompatibel
- USB-Stick ab 8 GB, mit FAT32 formatiert
- PC mit Terminalprogramm, z. B. PuTTY (115200 Baud, 8N1, keine Flusskontrolle)

### 1. Firmware besorgen

**Fertig herunterladen:** Den neuesten [erfolgreichen Bau](https://github.com/Liohtml/usg-pro4-homelab/actions/workflows/build.yml?query=branch%3Amain+is%3Asuccess) öffnen und unten `usg-pro4-homelab` laden. Dafür musst du bei GitHub angemeldet sein. Die Dateien bleiben 90 Tage verfügbar.

**Oder selbst bauen, auf GitHub:** Repository forken, im Fork unter *Actions* die Workflows aktivieren und *Firmware bauen* starten. Das dauert etwa eine Stunde.

**Oder selbst bauen, auf einem Linux-Rechner** (nicht als root, etwa 20 GB frei). Die nötigen Pakete stehen in [`build.yml`](.github/workflows/build.yml).

```sh
./build.sh --check    # nur prüfen
./build.sh            # bauen, Ergebnis in out/
```

Kopiere `usg-ram.bin` und `usg-install.tar` auf den USB-Stick. Die Prüfsummen dazu stehen in `pruefsummen.sha256`.

### 2. Bootloader ansehen

1. Konsolenkabel an *Console*, Stick an *USB*, Terminal öffnen, dann erst Strom anschließen.
2. Ab dem Einschalten laufend die Leertaste drücken, bis eine Eingabezeile mit `#` erscheint.
3. `printenv` eingeben und die Ausgabe als Textdatei auf dem PC speichern.

In der Zeile `bootcmd=` muss `vmlinux.64` vorkommen. Steht dort etwas anderes, nicht installieren: Dann würde der Bootloader die neue Firmware nicht finden.

> [!CAUTION]
> Keine Befehle wie `saveenv`, `erase`, `protect` oder `update` benutzen. Der Bootloader ist der Rettungsanker.

> [!TIP]
> Kommen wirre Zeichen an, fehlt dem Konsolenkabel oft die Masse. Dann nichts eintippen, sondern erst die Verbindung in Ordnung bringen.

### 3. Im RAM starten

```
usb start
fatload usb 0:1 $(loadaddr) usg-ram.bin
bootoctlinux 0 numcores=2 endbootargs mem=0
```

Rund 8 Sekunden Pause beim Start sind normal. Wenn der Start durch ist, Enter drücken.

### 4. Original sichern

```sh
usg-backup
```

Das Programm liest den internen Speicher zweimal und bricht ab, wenn die Daten nicht gleich sind. Bei `FERTIG` den Ordner `usg-backup-1` zusätzlich auf einen PC kopieren.

> [!IMPORTANT]
> Ohne gute Sicherung nicht weitermachen. Sie ist nach Schritt 6 der einzige Weg zurück zum Original.

### 5. Testen

PC an **LAN 1** anschließen, **WAN 1** an den vorhandenen Router. Dann <https://10.10.1.1> öffnen und als `root` ohne Passwort anmelden. Die Zertifikatswarnung ist normal.

- [ ] LAN 1, LAN 2 und WAN 1 zeigen Link
- [ ] Internet funktioniert über WAN 1
- [ ] Die Lüfter drehen, das Gerät wird nach 30 Minuten nicht heiß
- [ ] Tempo messen: `iperf3 -s` auf einem PC hinter WAN, `iperf3 -c ADRESSE` auf einem PC am LAN
- [ ] `usg-probe /mnt/usb/usg-probe.txt` ausführen. Die Datei hilft später bei SFP und Lüftern. Sie enthält MAC-Adressen, also nicht öffentlich posten.

### 6. Installieren

> [!WARNING]
> Dieser Schritt überschreibt das Original. Erst ausführen, wenn die Sicherung `FERTIG` gemeldet hat und alle Tests bestanden sind.

Weiterhin im RAM-System:

```sh
sysupgrade -n /mnt/usb/usg-install.tar
```

Danach startet das Gerät neu. Stick abziehen und als Erstes unter *System → Administration* ein Passwort setzen.

Spätere Updates ohne `-n` einspielen, dann sollen die Einstellungen erhalten bleiben. Das ist noch nicht getestet.

## VLANs

Auf Wunsch teilt ein Befehl das Heimnetz in vier getrennte Netze auf. LAN 1 bleibt ein normaler Anschluss, LAN 2 versorgt einen VLAN-fähigen Switch. Auf dem Gerät ist das noch nicht getestet.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/bilder/netze-dunkel.svg">
  <img src="docs/bilder/netze-hell.svg" width="100%" alt="LAN 2 führt über ein Kabel zu einem VLAN-Switch, der vier Netze verteilt: Hauptnetz ohne Tag mit 10.10.1.x, server als VLAN 10 mit 10.10.10.x, iot als VLAN 20 mit 10.10.20.x und gast als VLAN 30 mit 10.10.30.x.">
</picture>

```sh
homelab-vlans apply      # einrichten
homelab-vlans confirm    # behalten
```

Ohne `confirm` kommt nach 3 Minuten der alte Stand zurück. Verbinde dich dabei über LAN 1.

**Wer darf wohin?**

| Von | Internet | Heimnetz hinter WAN | Hauptnetz | server | iot | gast |
|---|:---:|:---:|:---:|:---:|:---:|:---:|
| **Hauptnetz** | ja | ja | – | ja | ja | nein |
| **server** | ja | ja | nein | – | nein | nein |
| **iot** | ja | nein | nein | nein | – | nein |
| **gast** | ja | nein | nein | nein | nein | – |

Geräte im Netz iot, etwa Chromecast oder Drucker, tauchen im Hauptnetz trotzdem von selbst auf. Die VLANs nutzen vorerst nur IPv4.

## Rettung

Startet die Firmware nicht mehr, hilft der USB-Stick mit `usg-ram.bin` und der Sicherung. [Schritt 2](#2-bootloader-ansehen) und [Schritt 3](#3-im-ram-starten) wiederholen, dann:

```sh
mkdir -p /mnt/usb && mount /dev/sda1 /mnt/usb
usg-restore /mnt/usb/usg-backup-1
```

Das Programm prüft zuerst die Sicherung, fragt nach und spielt dann das Original zurück. Der Bootloader wird dabei nie angefasst.

## Anpassen

| Ort | Inhalt |
|---|---|
| [`config.seed`](config.seed) | Welche Programme in die Firmware kommen |
| [`files/`](files) | Eigene Dateien, darunter die Grundeinstellungen für den ersten Start |
| [`patches/`](patches) | Unterstützung für das USG-Pro-4 |
| [`build.sh`](build.sh) | Holt OpenWrt in einer festen Version, prüft und baut |

Zusätzliche Kernel-Module aus den OpenWrt-Paketquellen passen nicht zum eigenen Kernel. Sie müssen über `config.seed` mitgebaut werden.

## Bekannte Grenzen

- **SFP:** nicht eingerichtet. RJ45 benutzen.
- **WAN 2:** absichtlich frei gelassen.
- **Lüfter und Temperatur:** Die Lüfter drehen, lassen sich aber noch nicht steuern. Die Temperatur lässt sich nicht auslesen.
- **Tempo:** NAT läuft über die CPU, nicht über die Cavium-Beschleunigung.

## Fahrplan

- [x] RAM-Start, Sicherung, Tests und Installation
- [ ] Lüfter und Temperatur auslesen
- [ ] SFP anbinden
- [ ] Hardware-Beschleunigung für den CN6120, Vorbild ist der [OpenWrt-PR 25645](https://github.com/openwrt/openwrt/pull/25645) für den CN5020

<details>
<summary><b>Technische Daten des Geräts</b></summary>

| Teil | Wert |
|---|---|
| **Prozessor** | Cavium CN6120, 2 × 1 GHz |
| **Arbeitsspeicher** | 2 GB |
| **Speicher** | 4 GB eMMC, dazu 8 MB Flash für den Bootloader |
| **Bootloader** | U-Boot 2012.04.01 |
| **LAN 1, LAN 2** | `eth0`, `eth1` |
| **WAN 1, WAN 2** | `eth2`, `eth3`, gemeinsam mit SFP 1 und SFP 2 |
| **Stromverbrauch** | höchstens 40 W |

</details>

## Herkunft und Lizenz

- [`patches/0001`](patches/0001-octeon-usg-pro-4-support.patch): Geräteunterstützung von Niko Huuskonen, [OpenWrt-PR 24786](https://github.com/openwrt/openwrt/pull/24786)
- [`patches/0002`](patches/0002-octeon-usg-pro-4-keep-config.patch): eigene Ergänzung, damit Einstellungen ein Update überleben
- OpenWrt und diese Patches stehen unter GPL-2.0.

Ein privates Projekt, weder von Ubiquiti noch von OpenWrt. Ubiquiti und UniFi sind Marken von Ubiquiti Inc. Benutzung auf eigene Gefahr.
