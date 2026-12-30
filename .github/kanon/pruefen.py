"""Vergleicht zwei Git-Blobs der Canon Bible als Text. Keine Freigabeentscheidung."""
from collections import defaultdict
from decimal import Decimal
from pathlib import Path
import re
import sys

IDS = {f"{gruppe}-{i:02}" for gruppe, anzahl in
       {"P": 3, "H": 40, "G": 33, "V": 31, "M": 12, "X": 6, "T": 3}.items() for i in range(1, anzahl + 1)}
LIMIT = 1_000_000


class Befund(Exception):
    """Nur feste Meldungen und geprüfte Kennnummern ins Protokoll geben."""


def fordere(ok, grund):
    if not ok:
        raise Befund(grund)


def lesen(pfad):
    with Path(pfad).open("rb") as datei:
        daten = datei.read(LIMIT + 1)
    fordere(len(daten) <= LIMIT, "Datei zu groß")
    return daten.decode("utf-8")


def gliedern(text):
    """Abschnitte einschließlich Leerzeilen verfolgen, übrigen Text getrennt prüfen."""
    teile = defaultdict(list)
    gruppe = "Rahmentext"
    for zeile in text.splitlines(keepends=True):
        if (zeile.startswith(("## ", '<a id="k', '<a id="nachweis"'))
                or (zeile.startswith("### ") and zeile[4:8] not in IDS)):
            gruppe = "Rahmentext"
        anker = re.fullmatch(r'<a id="([a-z]-[0-9]{2})"></a>', zeile.strip())
        if anker and anker[1].upper() in IDS:
            gruppe = anker[1].upper()
        teile[gruppe].append(zeile)
    return teile


def struktur(text):
    zeilen = text.splitlines()
    fordere(len(zeilen) <= 15000 and all(len(z) <= 4000 for z in zeilen), "Zeilenlimit")
    anker = re.findall(r'^<a id="([a-z0-9-]{1,60})"></a>$', text, re.M)
    ziele = re.findall(r'\]\(#([a-z0-9-]{1,60})\)', text)
    fordere(len(anker) == len(set(anker)) and len(anker) == text.count('<a id=')
            and len(ziele) == text.count('](') and set(ziele) == set(anker), "Sprungmarken")
    kapitel = re.findall(r"^## ([0-9]{1,3})\. ", text, re.M)
    fordere(kapitel == list(map(str, range(1, 21))), "Kapitel 1 bis 20")
    for nr in kapitel:
        fordere(f'<a id="k{nr}"></a>\n\n## {nr}. ' in text, "Kapitelverweis")
    codes = re.findall(r"^### ([A-Z]-[0-9]{2}) · ", text, re.M)
    fordere(len(codes) == len(IDS) and set(codes) == IDS, "Beschlusskennungen")
    for code in IDS:
        fordere(f'<a id="{code.lower()}"></a>\n\n### {code} · ' in text
                and f'| [{code}](#{code.lower()}) |' in text, code + " Zuordnung")

    tabellen = defaultdict(list)
    code = "Rahmentext"
    block = []
    for z in zeilen + [""]:
        if z.startswith("|"):
            fordere(z.endswith("|") and z.count("|") <= 80, "Tabellenrand")
            block.append([x.strip().replace("**", "") for x in z[1:-1].split("|")])
            continue
        if block:
            fordere(len(block) >= 3 and len(block[0]) >= 2
                    and all(len(r) == len(block[0]) for r in block)
                    and all(re.fullmatch(r":?-{3,}:?", x) for x in block[1]),
                    code + " Tabellenaufbau")
            tabellen[code].append(block[2:])
            block = []
        if z.startswith(("## ", "### ")):
            nr = z[4:8]
            code = nr if nr in IDS else "Rahmentext"
    return tabellen


def zahl(wert):
    roh = wert.removesuffix(" %").replace("−", "-")
    fordere(re.fullmatch(r"[+-]?[0-9]{1,12}(?:\.[0-9]{3}){0,3}(?:,[0-9]{1,3})?", roh),
            "Ungültiges Zahlenformat")
    return Decimal(roh.replace(".", "").replace(",", "."))


def summen(zeilen, ziel, code):
    for i, erwartet in enumerate(ziel, 1):
        fordere(sum(zahl(z[i]) for z in zeilen) == erwartet, code + " Spaltensumme")


def inhalte(t):
    regionen = t["G-10"][0]
    orte = regionen[:-1]
    fordere(len({z[0] for z in orte}) == len(orte) == 18, "G-10 Regionen")
    summen(orte, [311999, 26056172], "G-10")
    fordere(regionen[-1][1:] == ["311.999", "26.056.172", "7", "55 Provinzen"]
            and sum(z[3] == "ja" for z in orte) == 7, "G-10 Gesamtwerte")
    nummern = [int(n) for z in orte if z[4] != "—" for n in z[4].split(", ")]
    fordere(sorted(nummern) == list(range(1, 56)), "G-10 Provinzen")

    for code, anzahl in (("H-37", 13), ("H-35", 9), ("H-12", 12)):
        wahlen = t[code][0]
        fordere(len({z[0] for z in wahlen}) == len(wahlen) == anzahl, code + " Wahltermine")
        for zeile in wahlen:
            anteile = [x.split(" / ") for x in zeile[1:] if x != "–"]
            fordere(all(len(a) == 2 and a[1].isascii() and a[1].isdigit()
                        and zahl(a[0]) >= 0 for a in anteile), code + " Sitzangaben")
            fordere(sum(zahl(a) for a, _ in anteile) == 100
                    and sum(int(b) for _, b in anteile) == 200, code + " Wahlergebnis")

    wahl = t["G-08"][0]
    sitze = {"NUB": 47, "ÖB": 43, "KU": 35, "KPA": 28, "SAP": 28, "FP": 14, "LUP": 5}
    fordere(len(wahl) == 8 and {z[0]: zahl(z[4]) for z in wahl[:-1]} == sitze, "G-08 Mandate")
    for daten in [wahl[:-1], wahl[-1:]]:
        summen(daten, [100, 100, 0, 200], "G-08")
    fordere(all(zahl(z[1]) + zahl(z[3]) == zahl(z[2]) for z in wahl), "G-08 Veränderung")
    fordere([zahl(z[2]) for z in t["G-08"][1]] == [106, 94], "G-08 Koalition")
    fordere(sorted(z[0] for z in t["G-08"][2]) == sorted(sitze), "G-08 Parteipositionen")

    for code, ziel in (("H-11", [200, 153, 44, 3]), ("H-21", [200, 143, 57]),
                       ("H-22", [200, 118, 17, 65])):
        stimmen = [z for z in t[code][0] if z[0] != "Anteil aller Mandate"]
        summen(stimmen[:-1], ziel, code)
        summen(stimmen[-1:], ziel, code)
        fordere(all(zahl(z[1]) == sum(map(zahl, z[2:])) for z in stimmen), code + " Fraktionen")

    for code, anzahl in (("H-18", 4), ("H-19", 2), ("H-23", 3)):
        for tabelle in t[code][:anzahl]:
            fordere(tabelle[-1][0] == "Summe", code + " Wahlgänge")
            for spalte in [-2, -1]:
                werte = [z[spalte] for z in tabelle[:-1] if z[spalte] != "—"]
                fordere(sum(map(zahl, werte)) == zahl(tabelle[-1][spalte]) == 100,
                        code + " Präsidentschaftswahl")
        fordere(len(t[code]) >= anzahl, code + " Wahlreihe")
    summen(t["M-02"][0][:-1], [100, 2730, 10900000], "M-02")
    summen(t["M-04"][0][:-1], [100], "M-04")
    summen(t["V-29"][0], [100], "V-29")


def pruefen(alt, neu):
    a, b = gliedern(alt), gliedern(neu)
    delta = sorted(k for k in a.keys() | b.keys() if a.get(k) != b.get(k))
    print("Abweichung in " + ", ".join(delta) if delta else
          "Kanontext unverändert." if alt == neu else "Reihenfolge geändert.")
    inhalte(struktur(neu))
    print("Struktur und ausgewählte Summen stimmen. Keine automatische Freigabe.")


def main(args):
    try:
        fordere(len(args) == 2, "Aufruf python3 pruefen.py ALT.md NEU.md")
        pruefen(lesen(args[0]), lesen(args[1]))
        return 0
    except Befund as fehler:
        print("Prüfung fehlgeschlagen ·", fehler)
    except (OSError, ValueError, IndexError, ArithmeticError):
        print("Prüfung fehlgeschlagen · Datei, Zahl oder Tabelle unlesbar.")
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
