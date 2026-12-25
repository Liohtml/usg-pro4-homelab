#!/usr/bin/env bash
# Baut die Homelab-Firmware fuer das USG-Pro-4.
#
#   ./build.sh            alles bauen, Ergebnis liegt in out/
#   ./build.sh --check    nur Quellen holen, Patches und Paketauswahl pruefen
set -euo pipefail

VERSION=v25.12.7
COMMIT=9b2171e9c4934faed2e074f9075c26686b55b505

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SRC="$ROOT/build/openwrt"
OUT="$ROOT/out"
JOBS="${JOBS:-$(nproc)}"

say() { printf '\n==> %s\n' "$*"; }
die() { printf '\nFEHLER: %s\n' "$*" >&2; exit 1; }

case "$ROOT" in *[[:space:]]*) die "Der Projektpfad darf keine Leerzeichen enthalten." ;; esac
if [ "$(id -u)" -eq 0 ] && [ "${1:-}" != "--check" ]; then
	die "Bitte nicht als root bauen."
fi

say "OpenWrt $VERSION holen"
if [ ! -d "$SRC/.git" ]; then
	git -c advice.detachedHead=false clone --quiet --depth 1 --branch "$VERSION" https://github.com/openwrt/openwrt.git "$SRC"
fi
cd "$SRC"
[ "$(git rev-parse HEAD)" = "$COMMIT" ] || die "Unerwarteter Quellcode-Stand, bitte build/ loeschen."
git checkout --quiet -- .
git clean -fdq -- target package

say "Patches einspielen"
for p in "$ROOT"/patches/*.patch; do
	git apply "$p" || die "$(basename "$p") passt nicht."
	echo "  $(basename "$p")"
done

say "Paketquellen holen (feste Staende des Releases, ueber GitHub)"
sed -E -e '/^src-git (packages|luci|routing) /!d' \
	-e 's#https://git\.openwrt\.org/(feed|project)/#https://github.com/openwrt/#' \
	feeds.conf.default > feeds.conf
./scripts/feeds update -a >"$ROOT/build/feeds.log" 2>&1 || die "Paketquellen nicht geladen, siehe build/feeds.log"
./scripts/feeds install -a >>"$ROOT/build/feeds.log" 2>&1

say "Einstellungen uebernehmen"
rm -rf files
cp -r "$ROOT/files" files
# Beim Hochladen per Browser oder unter Windows gehen Dateirechte verloren
chmod 755 files/usr/sbin/* files/etc/uci-defaults/*
{
	echo "OPENWRT=$VERSION"
	echo "PROJEKT=$(git -C "$ROOT" rev-parse --short HEAD 2>/dev/null || echo lokal)"
} > files/etc/homelab-release

cp "$ROOT/config.seed" .config
make defconfig >"$ROOT/build/defconfig.log" 2>&1 || die "Konfiguration ungueltig, siehe build/defconfig.log"
missing=0
while read -r line; do
	grep -qxF "$line" .config || { echo "  fehlt: $line"; missing=1; }
done < <(grep '^CONFIG_' "$ROOT/config.seed")
[ "$missing" -eq 0 ] || die "Nicht alle gewuenschten Pakete sind verfuegbar."
echo "  $(grep -c '^CONFIG_PACKAGE_.*=y' .config) Pakete ausgewaehlt, alle Wuensche erfuellt"

if [ "${1:-}" = "--check" ]; then
	say "Pruefung bestanden"
	exit 0
fi

say "Quelltexte herunterladen"
make -j"$JOBS" download

say "Bauen mit $JOBS Prozessen (dauert lange)"
make -j"$JOBS" || { say "Fehler, zweiter Versuch mit ausfuehrlicher Ausgabe"; make -j1 V=s; }

say "Ergebnis einsammeln"
BIN=bin/targets/octeon/generic
rm -rf "$OUT"
mkdir -p "$OUT"
cp "$BIN"/*usg-pro-4-initramfs-kernel.bin "$OUT/usg-ram.bin"
cp "$BIN"/*usg-pro-4-squashfs-sysupgrade.tar "$OUT/usg-install.tar"
cp "$BIN"/*.manifest "$OUT/pakete.txt"
cp files/etc/homelab-release "$OUT/version.txt"
(cd "$OUT" && sha256sum usg-ram.bin usg-install.tar > pruefsummen.sha256)
ls -lh "$OUT"
