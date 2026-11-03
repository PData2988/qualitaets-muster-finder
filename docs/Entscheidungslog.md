# Entscheidungslog

Hält fest, **welche Entscheidungen** im Projekt getroffen wurden, **warum**, und was die Alternative war.
Ziel: Jede Person (und die Abschlusspräsentation) kann nachvollziehen, warum die Daten so aussehen, wie sie aussehen.
Jede Entscheidung bekommt eine Nummer, ein Datum und eine Begründung mit Zahlen, wo möglich.

Stand: 03.11.2026 (Tag 2)

---

## E01: Tabellenauswahl (02.11.2026)

**Entscheidung:** Das Projekt nutzt vier Tabellen: `QS.Qualitätsindikator` (Ziel), `SO` (Stamm), `QS.Fortbildung`,
`SO.Personalliste`. Basis für den Merge ist `SO`.
**Begründung:** Die Merkmalsliste der Aufgabe (Betten, Personal pro Bett, Träger, Region, Uni, Fortbildung) lässt sich
daraus vollständig bilden. `SO` hat genau eine Zeile je Standort (2.310), wie es die Analysetabelle verlangt.
**Verworfen:** `GIQI` (nur 144 Standorte), `FA`, `HD`, `OPS` (Abteilungsebene, nicht in der Merkmalsliste), alle `*.Key`-Lookups.

## E02: Nur benötigte Spalten laden (03.11.2026)

**Entscheidung:** Von 29 Spalten der QI-Rohtabelle werden 11 geladen.
**Begründung:** Die übrigen sind lange Textspalten (Kommentare, fachliche Hinweise), die in jeder Zeile wiederholt werden
und den Großteil der 1 GB ausmachen. Sie werden für Ziel und Merkmale nicht gebraucht.

## E03: Duplikate entfernen (03.11.2026)

**Entscheidung:** `drop_duplicates()` auf den 11 Spalten.
**Wirkung:** 417.799 Zeilen werden zu 164.023.
**Begründung:** Ohne diesen Schritt würde jeder Indikator mehrfach gezählt und die Quote verfälscht.
**Offen:** Die Ursache der Duplikate ist nicht geprüft (Vermutung: Folge der Zusammenführung mehrerer Textspalten).

## E04: Nur echte Qualitätsindikatoren (03.11.2026)

**Entscheidung:** Nur Zeilen mit `QSQI.ArtDesWertes == "QI"` bleiben.
**Wirkung:** 164.023 Zeilen werden zu 108.820 (1.824 Standorte).
**Begründung:** Die übrigen Werte (TKez, EKez, KKez, TKEZ) sind Kennzahlen und haben nie eine Bewertung.

## E05: Nenner der Quote (03.11.2026)

**Entscheidung:** Bewertbar sind alle QI mit Bewertung außer den N-Codes ("Bewertung nicht vorgesehen").
R, D und S bleiben im Nenner.
**Wirkung:** 77.537 Zeilen, 1.821 Standorte (drei Standorte haben nur N-Codes).
**Begründung:** Bei N-Codes ist keine Auffälligkeit feststellbar, sie dürfen die Quote nicht verwässern.

## E06: Definition "auffällig" = H + A + U (03.11.2026)

**Entscheidung:** Für die Zielgröße zählen die Bewertungsgruppen H, A und U als auffällig.
**Begründung:** Alle drei beruhen auf einem Ergebnis außerhalb des Referenzbereichs (rechnerische Auffälligkeit).
H = nur Hinweis, A = im Dialog bestätigt, U = im Dialog entlastet. Folie 4 der Projektvorgabe beschreibt "auffällig"
als "außerhalb des Referenzbereichs". Stichprobe: Bei Indikatoren mit Referenzbereich "≤ x" liegen alle H-, A-, U- und
D-Zeilen außerhalb des Bereichs.
**Alternativen:**

| Variante | Median der Quote | Häuser mit Wert 0 |
|---|---|---|
| nur A | 0,000 | 63 % |
| A + H | 0,000 | 51 % |
| **H + A + U (gewählt)** | **0,045** | **32 %** |

**Auswirkung:** Bei H + A + U ist der Median größer als 0, das Label "über Median" ist dadurch aussagekräftig.
Zusätzlich wird `quote_A` (nur bestätigte Fälle) mitgeführt, um später zu prüfen, ob sich die Ergebnisse unterscheiden.

## E07: Mindestanzahl bewertbarer QI = 5, markieren statt löschen (03.11.2026)

**Entscheidung:** Häuser mit weniger als 5 bewertbaren QI bleiben in der Tabelle, werden aber über `ziel_belastbar = False`
markiert und bekommen kein Label.
**Begründung:** Mit 2 QI kann die Quote nur 0 %, 50 % oder 100 % sein. Solche Werte sind Zufall und würden Vergleiche verzerren.

| Mindestanzahl | Häuser übrig | Median |
|---|---|---|
| 1 | 1.821 | 0,045 |
| 3 | 1.436 | 0,057 |
| **5 (gewählt)** | **1.416** | **0,057** |
| 10 | 1.260 | 0,058 |

**Auswirkung:** 405 Häuser sind nicht belastbar. Die Analyse und das Modell filtern auf `ziel_belastbar == True`.
Die Mindestanzahl ist kein Modell-Feature, sondern ein Filter für die Zielgröße.

## E08: Label "über dem Median" (03.11.2026)

**Entscheidung:** `ueber_median = 1`, wenn `quote_auffaellig` **größer als** der Median ist (strikt, nicht gleich).
Der Median wird nur über die belastbaren Häuser berechnet.
**Wirkung:** Median 0,0571. Label 1 bei 704 Häusern, Label 0 bei 712 (davon 8 mit Gleichstand auf dem Median).
**Begründung:** Die Aufgabe spricht von "überdurchschnittlich" und "über dem Median". "Über" heißt streng größer.
**Alternativen:** Über Mittelwert (570 Häuser), oberes Viertel (354 Häuser). Mit "größer gleich" wären es 712 Häuser.
**Wichtig:** Alle Teammitglieder müssen dasselbe verwenden, sonst weichen die Ergebnisse wegen der 8 Gleichstände ab.

## E09: Bewertungscodes ohne Lookup-Eintrag (03.11.2026)

**Entscheidung:** Die Codes A71, A72, U61, U62, U63, D80, D81 und S92 werden nach dem ersten Buchstaben gruppiert.
**Begründung:** Sie fehlen in der Lookup-Tabelle `BewertungStrukDialog`, die nur 19 Codes enthält.
**Annahme:** Die Bedeutung entspricht der des Buchstabens (A auffällig, U unauffällig, D nicht bewertbar, S sonstiges).
Das ist eine Annahme und nicht belegt.

---

## Offene Entscheidungen

| Thema | Frage |
|---|---|
| Betten = 0 | 97 Standorte (bei 7 gibt es stationäre Fälle): ausschließen oder getrennt behandeln? |
| Träger fehlt | 30 Standorte ohne Angabe: als "unbekannt" führen oder ausschließen? |
| Pflegekräfte | Nur Pflegefachkräfte oder alle Pflege-Berufsgruppen? |
| Stadt/Land | Ableitung aus `SO.Kreis` (Kreisfreie Stadt und Stadtkreis als Stadt) bestätigen |