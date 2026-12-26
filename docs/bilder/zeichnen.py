#!/usr/bin/env python3
"""Zeichnet die Bilder fuer das README, je eine helle und eine dunkle Fassung.

    pip install fonttools
    python3 zeichnen.py ORDNER_MIT_D-DIN

Schrift: D-DIN (SIL Open Font License), https://github.com/amcchord/datto-d-din
Der Text wird in Umrisse gewandelt, damit er ueberall gleich aussieht.
"""
import sys
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

HIER = Path(__file__).parent
FONTS = {
    "normal": TTFont(Path(sys.argv[1]) / "D-DIN.otf"),
    "fett": TTFont(Path(sys.argv[1]) / "D-DIN-Bold.otf"),
}

# Farbe = Netz, wie bei Patchkabeln im Schrank
THEMEN = {
    "hell": dict(
        text="#1f2328", leise="#59636e", linie="#8c959f",
        lan="#1f5fbf", fahne="#1f5fbf", wan="#f0a30a", server="#0b8a6a", iot="#7d4cc2", gast="#c43d78",
        rand="#8d949c",
    ),
    "dunkel": dict(
        text="#f0f6fc", leise="#9198a1", linie="#656c76",
        lan="#4c8df0", fahne="#2a68cc", wan="#f5b52e", server="#2fbf95", iot="#a67ee8", gast="#ea6fa3",
        rand="#4a5058",
    ),
}


def breite(s, groesse, schnitt="normal"):
    f = FONTS[schnitt]
    cmap, hmtx = f.getBestCmap(), f["hmtx"]
    return sum(hmtx[cmap[ord(c)]][0] for c in s) * groesse / f["head"].unitsPerEm


def text(x, y, s, groesse, farbe, schnitt="normal", anker="links", extra=""):
    f = FONTS[schnitt]
    glyphen, cmap, hmtx = f.getGlyphSet(), f.getBestCmap(), f["hmtx"]
    k = groesse / f["head"].unitsPerEm
    if anker == "mitte":
        x -= breite(s, groesse, schnitt) / 2
    elif anker == "rechts":
        x -= breite(s, groesse, schnitt)
    stift = SVGPathPen(glyphen, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
    for c in s:
        name = cmap[ord(c)]
        glyphen[name].draw(TransformPen(stift, (k, 0, 0, -k, x, y)))
        x += hmtx[name][0] * k
    return f'<path fill="{farbe}" d="{stift.getCommands()}"{extra}/>'


def kabel(d, farbe, dicke=11):
    """Kabel mit dunkler Kante und Lichtstreifen."""
    return (
        f'<g fill="none" stroke-linecap="round" stroke-linejoin="round">'
        f'<path d="{d}" stroke="#000" stroke-opacity=".28" stroke-width="{dicke + 3}"/>'
        f'<path d="{d}" stroke="{farbe}" stroke-width="{dicke}"/>'
        f'<path d="{d}" stroke="#fff" stroke-opacity=".3" stroke-width="{dicke * .22:.1f}" transform="translate(-2 0)"/>'
        f"</g>"
    )


def rj45(cx, y, led=None, w=44, h=34):
    """Buchse mit Rastnase unten und zwei Leuchten oben."""
    x = cx - w / 2
    aus = "#4a4f55"
    links, rechts = led or (aus, aus)
    kl = ' class="link"' if led else ""
    return (
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="2" fill="#24282d"/>'
        f'<path d="M{x + 5} {y + 9}h{w - 10}v14h-7v5h-{w - 24}v-5h-7z" fill="#0c0e10"/>'
        f'<path d="M{x + 11} {y + 9}v6m4-6v6m4-6v6m4-6v6m4-6v6m4-6v6" stroke="#c9a24a" stroke-width="1.6"/>'
        f'<rect{kl} x="{x + 4}" y="{y + 2}" width="9" height="5" rx="1" fill="{links}"/>'
        f'<rect{kl} x="{x + w - 13}" y="{y + 2}" width="9" height="5" rx="1" fill="{rechts}"/>'
    )


def stecker(cx, y, farbe):
    return (
        f'<rect x="{cx - 15}" y="{y + 9}" width="30" height="23" rx="3.5" fill="{farbe}"/>'
        f'<rect x="{cx - 15}" y="{y + 9}" width="30" height="23" rx="3.5" fill="none" stroke="#000" stroke-opacity=".3" stroke-width="1.5"/>'
        f'<rect x="{cx - 6}" y="{y + 11}" width="12" height="5" rx="1.5" fill="#fff" fill-opacity=".38"/>'
    )


def kopf(w, h, titel, stil=""):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">'
        f"<title>{titel}</title>{stil}"
    )


ALU = (
    '<linearGradient id="alu" x1="0" y1="0" x2="0" y2="1">'
    '<stop offset="0" stop-color="#eceef0"/><stop offset=".07" stop-color="#d5d8dc"/>'
    '<stop offset=".9" stop-color="#bfc3c8"/><stop offset="1" stop-color="#9ba0a6"/></linearGradient>'
)


def frontplatte(t):
    """Masse nach der Kurzanleitung des Herstellers (484 x 44 mm)."""
    W, H, k = 1200, 400, 1200 / 675
    px = lambda v: round(v * k, 1)
    o, hoehe = 8, 110
    by = o + 32
    lan1, lan2, wan1, wan2 = px(351), px(391), px(432), px(472)
    sfp1, sfp2 = px(558), px(593)
    konsole, usb = px(122), px(156)
    gruen, gedruckt = "#35c759", "#3b4046"

    # Einmaliger Ablauf wie beim echten Start: Leuchte weiss, dann blau, dann Link
    stil = (
        "<style>@media (prefers-reduced-motion:no-preference){"
        ".blau{animation:an 3s steps(1) both}.weiss{animation:aus 3s steps(1) both}"
        ".link{animation:link 4.6s steps(1) both}"
        "@keyframes an{0%{opacity:0}100%{opacity:1}}"
        "@keyframes aus{0%{opacity:1}100%{opacity:0}}"
        "@keyframes link{0%{opacity:.15}66%{opacity:1}74%{opacity:.3}78%{opacity:1}86%{opacity:.3}89%{opacity:1}94%{opacity:.3}97%{opacity:1}}"
        "}</style>"
    )
    s = [kopf(W, H, "Frontplatte des USG-Pro-4 mit Anschluessen", stil)]
    s.append(
        f"<defs>{ALU}"
        '<linearGradient id="weg" x1="0" y1="0" x2="0" y2="1"><stop offset=".72" stop-color="#fff"/>'
        '<stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
        f'<mask id="auslauf" maskUnits="userSpaceOnUse" x="0" y="0" width="{W}" height="{H}"><rect width="{W}" height="{H}" fill="url(#weg)"/></mask>'
        '<filter id="schein" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="5"/></filter></defs>'
    )
    # Blech und Rackohren
    s.append(f'<rect x="1" y="{o}" width="{W - 2}" height="{hoehe}" rx="5" fill="url(#alu)" stroke="{t["rand"]}" stroke-width="1.5"/>')
    s.append(f'<path d="M{px(29)} {o + 1}v{hoehe - 2}M{W - px(29)} {o + 1}v{hoehe - 2}" stroke="#000" stroke-opacity=".13" stroke-width="1.5"/>')
    for x in (px(15), W - px(15)):
        for y in (o + 14, o + hoehe - 14):
            s.append(f'<rect x="{x - 13}" y="{y - 5.5}" width="26" height="11" rx="5.5" fill="{"#ffffff" if t is THEMEN["hell"] else "#0d1117"}" stroke="#7f858c" stroke-width="1.2"/>')
    # Statusleuchte
    lx, ly = px(33), o + 23
    s.append(f'<rect class="blau" x="{lx}" y="{ly}" width="64" height="64" rx="7" fill="none" stroke="#1d8bff" stroke-width="7" opacity=".75" filter="url(#schein)"/>')
    s.append(f'<rect x="{lx}" y="{ly}" width="64" height="64" rx="7" fill="#c6cacf" stroke="#2f95ff" stroke-width="3.5"/>')
    s.append(f'<rect class="weiss" x="{lx}" y="{ly}" width="64" height="64" rx="7" fill="none" stroke="#fff" stroke-width="3.5" opacity="0"/>')
    # Aufdruck
    s.append(text(px(182), o + 61, "usg-lab", 46, "#2a2e33", "fett"))
    s.append(text(px(182) + 2, o + 88, "OpenWrt", 23, "#4b5158"))
    # Console und USB
    s.append(rj45(konsole, by))
    s.append(f'<rect x="{usb - 8}" y="{by - 3}" width="16" height="40" rx="2" fill="#24282d"/><rect x="{usb - 1}" y="{by + 2}" width="5" height="30" fill="#e8eaec"/>')
    # Linien der Kombi-Anschluesse, wie auf dem Original
    s.append(
        f'<path d="M{wan1} {by - 5}V{o + 14}H{sfp1}V{by - 13}M{wan2} {by + 54}V{o + 98}H{sfp2}V{by + 54}" fill="none" stroke="{gedruckt}" stroke-width="1.4"/>'
    )
    for cx, name, led in (
        (lan1, "LAN 1", (gruen, gruen)), (lan2, "LAN 2", (gruen, gruen)),
        (wan1, "WAN 1", (gruen, gruen)), (wan2, "WAN 2", None),
    ):
        s.append(rj45(cx, by, led))
    for cx in (sfp1, sfp2):
        s.append(f'<rect x="{cx - 20}" y="{by + 1}" width="40" height="31" rx="2" fill="#24282d"/><rect x="{cx - 14}" y="{by + 7}" width="28" height="19" fill="#0c0e10"/>')
        s.append(f'<rect x="{cx - 5}" y="{by - 9}" width="10" height="5" rx="1" fill="#6d737a"/>')
    for cx, name in ((konsole, "Console"), (wan2, "WAN 2"), (sfp1, "SFP 1"), (sfp2, "SFP 2")):
        s.append(text(cx, by + 49, name, 14.5, gedruckt, "fett", "mitte"))
    s.append(f'<circle cx="{px(621)}" cy="{by + 17}" r="3.4" fill="#24282d"/>')
    s.append(text(px(621), by + 49, "Reset", 14.5, gedruckt, "fett", "mitte"))
    # Beschriftung neben dem Kabel, damit es sie nicht verdeckt
    for cx, name in ((lan1, "LAN 1"), (lan2, "LAN 2"), (wan1, "WAN 1")):
        s.append(text(cx - 10, by + 49, name[:3], 14.5, gedruckt, "fett", "rechts"))
        s.append(text(cx + 10, by + 49, name[-1], 14.5, gedruckt, "fett"))

    # Hinweise zu den Anschluessen ohne Kabel
    hy = o + hoehe + 12
    s.append(
        f'<path d="M{konsole - 22} {hy}v9H{usb + 9}v-9M{wan2 - 22} {hy}v9H{sfp2 + 20}v-9" fill="none" stroke="{t["linie"]}" stroke-width="2"/>'
    )
    s.append(text(konsole - 22, hy + 38, "Einbau und Rettung", 25, t["leise"]))
    s.append(text(wan2 - 22, hy + 38, "noch nicht in Betrieb", 25, t["leise"]))

    # Kabel
    ky = by + 21
    s.append('<g mask="url(#auslauf)">')
    s.append(kabel(f"M{lan2} {ky}C{lan2} 180 672 205 666 262S650 350 616 420", t["lan"]))
    s.append(kabel(f"M{lan1} {ky}C{lan1} 170 628 205 626 262S608 350 566 420", t["lan"]))
    s.append(kabel(f"M{wan1} {ky}C{wan1} 180 778 210 784 262S806 350 836 420", t["wan"]))
    s.append("</g>")
    for cx, f in ((lan1, "lan"), (lan2, "lan"), (wan1, "wan")):
        s.append(stecker(cx, by, t[f]))

    # Kabelfahnen
    fy, fh = 216, 92
    s.append(f'<path d="M309 {fy}H681q5 0 5 5v{fh - 10}q0 5-5 5H309q-5 0-5-5v-{fh - 10}q0-5 5-5z" fill="{t["fahne"]}"/>')
    s.append(f'<rect x="606" y="{fy}" width="80" height="{fh}" rx="5" fill="#000" fill-opacity=".2"/>')
    s.append(text(326, fy + 40, "Deine Geräte", 32, "#fff", "fett"))
    s.append(text(326, fy + 72, "Oberfläche: 10.10.1.1", 25, "#fff"))
    s.append(f'<path d="M776 {fy}h354q5 0 5 5v{fh - 10}q0 5-5 5H776q-5 0-5-5v-{fh - 10}q0-5 5-5z" fill="#f5b52e"/>')
    s.append(f'<rect x="771" y="{fy}" width="25" height="{fh}" rx="5" fill="#000" fill-opacity=".16"/>')
    s.append(text(814, fy + 40, "Vorhandener Router", 32, "#1f2328", "fett"))
    s.append(text(814, fy + 72, "Adresse kommt per DHCP", 25, "#1f2328"))
    s.append("</svg>")
    return "".join(s)


def netze(t):
    W, H = 1200, 400
    zeilen = [
        ("lan", "Hauptnetz", "ohne Tag", "10.10.1.x"),
        ("server", "server", "VLAN 10", "10.10.10.x"),
        ("iot", "iot", "VLAN 20", "10.10.20.x"),
        ("gast", "gast", "VLAN 30", "10.10.30.x"),
    ]
    s = [kopf(W, H, "Aufteilung der Netze an LAN 2")]
    s.append(f"<defs>{ALU}</defs>")
    # Ausschnitt der Frontplatte
    s.append(f'<rect x="1" y="125" width="190" height="150" rx="5" fill="url(#alu)" stroke="{t["rand"]}" stroke-width="1.5"/>')
    s.append(f'<g transform="translate(118 200) scale(1.75) translate(0 -17)">{rj45(0, 0, ("#35c759", "#35c759"))}</g>')
    s.append(text(118, 262, "LAN 2", 23, "#3b4046", "fett", "mitte"))
    # Trunk: vier Netze in einem Kabel
    for i, z in enumerate(zeilen):
        y = 186.5 + i * 9
        s.append(f'<path d="M132 {y}H470" stroke="{t[z[0]]}" stroke-width="9"/>')
    s.append('<path d="M132 182H470M132 218H470" stroke="#000" stroke-opacity=".28" stroke-width="1.5"/>')
    s.append('<rect x="90" y="178" width="48" height="44" rx="5" fill="#454b52" stroke="#000" stroke-opacity=".35" stroke-width="1.5"/><rect x="98" y="186" width="10" height="28" rx="2" fill="#fff" fill-opacity=".25"/>')
    s.append(text(330, 160, "ein Kabel,", 25, t["leise"], anker="mitte"))
    s.append(text(330, 252, "vier Netze", 25, t["leise"], anker="mitte"))
    # Switch
    s.append(f'<rect x="466" y="22" width="112" height="356" rx="7" fill="#2b3036" stroke="{t["rand"]}" stroke-width="1.5"/>')
    s.append(f'<g transform="translate(531 206) rotate(-90)">{text(0, 0, "VLAN-Switch", 30, "#f0f6fc", "fett", "mitte")}</g>')
    for i, (f, name, tag, adr) in enumerate(zeilen):
        y = 65 + i * 90
        s.append(kabel(f"M584 {y}H706", t[f], 13))
        s.append(f'<rect x="566" y="{y - 14}" width="26" height="28" rx="4" fill="{t[f]}" stroke="#000" stroke-opacity=".3" stroke-width="1.5"/>')
        s.append(text(734, y + 11, name, 34, t["text"], "fett"))
        s.append(text(930, y + 9, tag, 27, t["leise"]))
        s.append(text(1194, y + 9, adr, 27, t["text"], anker="rechts"))
        if i < 3:
            s.append(f'<path d="M734 {y + 45}H1194" stroke="{t["linie"]}" stroke-opacity=".45" stroke-width="1.5"/>')
    s.append("</svg>")
    return "".join(s)


for thema, farben in THEMEN.items():
    (HIER / f"front-{thema}.svg").write_text(frontplatte(farben), encoding="utf-8")
    (HIER / f"netze-{thema}.svg").write_text(netze(farben), encoding="utf-8")
