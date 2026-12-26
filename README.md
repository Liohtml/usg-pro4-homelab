# Homelab-Firmware für das USG-Pro-4

Eigene Firmware auf Basis von OpenWrt 25.12.7 für das Ubiquiti UniFi Security Gateway Pro 4 (Cavium CN6120, 2 × 1 GHz, 2 GB RAM).

**Stand: Auf einem echten Gerät installiert und in Betrieb.** Nicht getestet sind SFP, WAN 2, die VLANs und das Zurückspielen der Sicherung. Starte sie auf deinem Gerät trotzdem zuerst nur im RAM (Schritt 3) und installiere erst, wenn alle Tests aus Schritt 5 bestanden sind.

## Was du brauchst

- Netzkabel Schuko auf Kleeblatt (IEC C5)
- Konsolenkabel USB auf RJ45, Cisco-kompatibel
- USB-Stick ab 8 GB, mit FAT32 formatiert
- PC mit Terminalprogramm, z. B. PuTTY (115200 Baud, 8N1, keine Flusskontrolle)

## 1. Firmware bauen

**Über GitHub:** Diesen Ordner als Repository hochladen (Branch `main`). Der Bau startet von selbst, das Ergebnis liegt danach unter *Actions* als `usg-pro4-homelab` zum Herunterladen.

**Oder auf einem eigenen Linux-Rechner** (nicht als root, etwa 20 GB frei). Die nötigen Pakete stehen in `.github/workflows/build.yml`.

    ./build.sh --check    # nur prüfen
    ./build.sh            # bauen, Ergebnis in out/

Kopiere `usg-ram.bin` und `usg-install.tar` auf den USB-Stick.

## 2. Bootloader ansehen

1. Konsolenkabel an *Console*, Stick an *USB*, Terminal öffnen, dann erst Strom anschließen.
2. Beim Start sofort mehrmals eine Taste drücken, bis eine Eingabezeile mit `#` erscheint.
3. `printenv` eingeben und die Ausgabe als Textdatei auf dem PC speichern.

In der Zeile `bootcmd=` muss `vmlinux.64` vorkommen. Steht dort etwas anderes, nicht installieren: Dann würde der Bootloader die neue Firmware nicht finden.

Keine Befehle wie `saveenv`, `erase`, `protect` oder `update` benutzen. Der Bootloader ist der Rettungsanker.

## 3. Nur im RAM starten

    usb start
    fatload usb 0:1 $(loadaddr) usg-ram.bin
    bootoctlinux 0 numcores=2 endbootargs mem=0

Rund 8 Sekunden Pause beim Start sind normal.

Dabei wird nichts überschrieben. Strom weg, und das Original ist wieder da. Wenn der Start durch ist, Enter drücken.

## 4. Original sichern

    usg-backup

Das Programm liest den internen Speicher zweimal und bricht ab, wenn die Daten nicht gleich sind. Bei `FERTIG` den Ordner `usg-backup-1` zusätzlich auf einen PC kopieren. **Ohne gute Sicherung nicht weitermachen.**

## 5. Testen

PC an **LAN 1** anschließen, dann <https://10.10.1.1> öffnen (die Zertifikatswarnung ist normal). Benutzer `root`, noch kein Passwort. **WAN 1** kommt an den vorhandenen Router.

- [ ] LAN 1, LAN 2 und WAN 1 zeigen Link
- [ ] Internet funktioniert über WAN 1
- [ ] Die Lüfter drehen, das Gerät wird nach 30 Minuten nicht heiß
- [ ] Tempo messen: `iperf3 -s` auf einem PC hinter WAN, `iperf3 -c ADRESSE` auf einem PC am LAN
- [ ] `usg-probe /mnt/usb/usg-probe.txt` ausführen. Die Datei wird für SFP und Lüfter gebraucht. Sie enthält MAC-Adressen, also nicht öffentlich posten.

## 6. Installieren

Weiterhin im RAM-System:

    sysupgrade -n /mnt/usb/usg-install.tar

Danach startet das Gerät neu. Stick abziehen und als Erstes unter *System → Administration* ein Passwort setzen.

Spätere Updates ohne `-n`, dann bleiben die Einstellungen erhalten.

## 7. VLANs (optional)

    homelab-vlans apply
    homelab-vlans confirm

| Netz | VLAN | Adressen | Zugriff |
|---|---|---|---|
| Hauptnetz | ohne Tag | 10.10.1.x | Internet, server, iot |
| server | 10 | 10.10.10.x | Internet und Heimnetz hinter WAN |
| iot | 20 | 10.10.20.x | nur Internet |
| gast | 30 | 10.10.30.x | nur Internet |

LAN 1 bleibt ein normaler Anschluss. LAN 2 wird zum Trunk für einen VLAN-fähigen Switch. Ohne `confirm` kommt nach 3 Minuten der alte Stand zurück. Die VLANs nutzen vorerst nur IPv4.

## Rettung

Startet die Firmware nicht mehr: Schritt 2 und 3 wiederholen, dann

    mkdir -p /mnt/usb && mount /dev/sda1 /mnt/usb
    usg-restore /mnt/usb/usg-backup-1

Das spielt das Original zurück. Der Bootloader wird dabei nie angefasst.

## Was drin ist

- Weboberfläche auf Deutsch mit HTTPS
- WireGuard, auch mit QR-Code fürs Handy
- Werbefilter (adblock), ab Werk aktiv. Lädt seine Listen, sobald WAN verbunden ist, und täglich um 4:30 Uhr neu.
- SQM gegen Lag. Dafür unter *Netzwerk → Firewall* die Software-Beschleunigung ausschalten, beides zusammen geht nicht.
- Messwerte für Prometheus/Grafana unter `http://10.10.1.1:9100/metrics`, Verbrauch pro Gerät in der Oberfläche
- Wake-on-LAN, LLDP, iperf3, tcpdump, htop

Weitere Programme kommen in `config.seed`, eigene Dateien in `files/`.

## Bekannte Grenzen

- **SFP:** nicht eingerichtet. RJ45 benutzen.
- **WAN 2 (eth3):** absichtlich frei gelassen.
- **Lüfter:** Steuerung ungeklärt, siehe Schritt 5.
- **Tempo:** NAT läuft über die CPU, nicht über die Cavium-Beschleunigung.
- **Zusätzliche Kernel-Module** aus den OpenWrt-Paketquellen passen nicht zum eigenen Kernel. Sie müssen in `config.seed` mitgebaut werden.

## Fahrplan

1. RAM-Start, Sicherung, Tests
2. Lüfter und Temperatur auslesen
3. SFP anbinden
4. Hardware-Beschleunigung für den CN6120 (Vorbild: OpenWrt-PR 25645 für den CN5020)

## Herkunft und Lizenz

- `patches/0001`: Geräteunterstützung von Niko Huuskonen, [OpenWrt-PR 24786](https://github.com/openwrt/openwrt/pull/24786)
- `patches/0002`: eigene Ergänzung, damit Einstellungen ein Update überleben
- OpenWrt und diese Patches stehen unter GPL-2.0.
