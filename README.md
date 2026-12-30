# Aurelien · Tojoku Studios

**[Aurelien Canon Bible lesen](AURELIEN-CANON-BIBLE.md)**

Die Projektleitung hat die erste gemeinsame Fassung am 30. Dezember 2026 freigegeben. Maßgeblich ist die Datei `AURELIEN-CANON-BIBLE.md` auf `main`. Sie gilt für Simucracy, Ludexus und weitere Projekte derselben fiktiven Welt.

[Land und Spielbeginn](AURELIEN-CANON-BIBLE.md#k1) · [Chronik](AURELIEN-CANON-BIBLE.md#k4) · [Parteien und Wahlen](AURELIEN-CANON-BIBLE.md#k7) · [Sprachfassungen](AURELIEN-CANON-BIBLE.md#k18) · [Ludexus](AURELIEN-CANON-BIBLE.md#x-01) · [Beschlussnachweis](AURELIEN-CANON-BIBLE.md#nachweis)

## Änderungen an der gemeinsamen Welt

1. Vor der Umsetzung die betroffenen Kennnummern in der [freigegebenen Fassung](AURELIEN-CANON-BIBLE.md#p-01) nachschlagen. Historische Tatsachen, ausdrücklich offene Fragen und Ereignisse einzelner Partien auseinanderhalten.
2. Abweichungen vorab an die Projektleitung melden. Die Meldung soll Kennnummer, geltende Fassung, vorgeschlagene Änderung und Folgen für weitere Kapitel und Spiele enthalten. Vertrauliches Material aus den Spieleprojekten bleibt privat.
3. Eine neue Fassung braucht einen Pull Request. Die automatische Prüfung meldet geänderte Abschnitte und prüft Struktur, Verweise und ausgewählte Zahlen. Die inhaltliche Entscheidung liegt allein bei Tom.
4. Nur **@TomKufeld** darf die GitHub-Umgebung **Kanonfreigabe** für den geprüften Stand bestätigen. GitHub zeigt diese Prüfung unter „Review deployments“ an. Der Schritt dokumentiert die Freigabe und veröffentlicht weder ein Spiel noch eine Website. Jeder neue Stand muss erneut geprüft und freigegeben werden. Ein Merge bleibt eine eigene Handlung der Projektleitung.

Bis zur ausdrücklichen Zustimmung gilt der veröffentlichte Stand. Automatische Prüfungen, Kommentare und Mehrheitsmeinungen ersetzen keine Zustimmung. Agenten dürfen die persönliche Freigabe weder selbst erteilen noch stellvertretend über Toms Konto auslösen.

## Prüfung vor einem Vorschlag

Die Prüfung läuft mit Python 3 und der Standardbibliothek im Stammverzeichnis einer lokalen Kopie dieses Repositorys.

```sh
git fetch origin main
basis=$(mktemp)
git show origin/main:AURELIEN-CANON-BIBLE.md > "$basis"
python3 .github/kanon/pruefen.py "$basis" AURELIEN-CANON-BIBLE.md
rm -- "$basis"
```

Der [Änderungsverlauf](https://github.com/TomKufeld/Aurelien-Canon/commits/main/AURELIEN-CANON-BIBLE.md) zeigt frühere Fassungen. Die [Prüfläufe](https://github.com/TomKufeld/Aurelien-Canon/actions) enthalten die Ergebnisse zu jedem geprüften Stand.

<!-- Technische Freigabeprobe ohne Änderung der Canon Bible. Kein Merge vorgesehen. -->
