# Entscheidungslog

Hält fest, **welche Entscheidungen** im Projekt getroffen wurden, **warum**, und was die Alternative war.
Ziel: Jede Person (und die Abschlusspräsentation) kann nachvollziehen, warum die Daten so aussehen, wie sie aussehen.
Jede Entscheidung bekommt eine Nummer, ein Datum und eine Begründung mit Zahlen, wo möglich.

Stand: 03.12.2026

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
**Nachtrag (03.12.2026):** Die 31.283 N-Zeilen sind nicht einheitlich. Bei 55 % fehlt das Ergebnis ganz, bei 45 % (13.961) gibt es ein Ergebnis und eine Fallzahl, aber keine Bewertung. Der Referenzbereich ist bei allen N-Zeilen vorhanden. Häufigster Fallzahl-Eintrag ist `<=3`. Warum diese Zeilen nicht bewertet werden, ist nicht geprüft. Für die Quote ändert das nichts, N bleibt aus Zähler und Nenner heraus.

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

## E10: Betten = 0 markieren statt ändern (03.11.2026)

**Entscheidung:** Standorte mit 0 Betten bleiben unverändert in der Tabelle. Die Spalte `betten_gueltig`
(Betten größer als 0) markiert sie.
**Wirkung:** 97 Standorte haben 0 Betten, bei 7 davon gibt es stationäre Fälle (`SO.FZ.Voll` größer als 0).
**Begründung:** Aus den Daten ist nicht erkennbar, ob die 0 stimmt oder eine fehlende Angabe ist. Löschen oder
Ersetzen würde das stillschweigend verändern. Für die späteren Merkmale pro Bett (Ärzte, Pflegekräfte) ist bei
diesen Standorten keine Berechnung möglich.
**Offen:** Ausschließen oder getrennt behandeln (bleibt unter "Offene Entscheidungen").

## E11: Stadt/Land aus dem Kreis ableiten (03.11.2026)

**Entscheidung:** `stadt_land` wird aus dem Klammerzusatz bei `SO.Kreis` abgeleitet. Kreisfreie Stadt und
Stadtkreis gelten als Stadt, Landkreis und Kreis als Land. Bei Namen mit zwei Klammern zählt nur die letzte.
**Wirkung:** 753 Standorte Stadt, 1.557 Standorte Land, alle 2.310 zugeordnet.
**Begründung:** Die Aufgabe nennt "Region (Stadt/Land oder Bundesland)". In `SO` gibt es keine fertige
Stadt/Land-Spalte, der Klammerzusatz ist bei allen Standorten vorhanden.
**Einschränkung:** Grobe Einteilung. Ein Haus in einer Stadt innerhalb eines Landkreises zählt als Land.
**Alternative:** `SO.Kreis.Einwohnerzahl` als Maß für die Größe der Region (vollständig vorhanden).

## E12: Fehlende Trägerangaben bleiben leer (03.11.2026)

**Entscheidung:** Bei `traeger_art` werden fehlende Werte nicht ersetzt oder erfunden.
**Wirkung:** 30 Standorte ohne Angabe. Vorhandene Werte: öffentlich 863, freigemeinnützig 767, privat 650.
**Begründung:** Ein erfundener Wert wie "unbekannt" oder eine Schätzung wäre eine Festlegung, die ohne
Rücksprache im Team nicht getroffen werden soll. "Kirchlich" ist nicht getrennt, es steckt in freigemeinnützig.
**Offen:** Als eigene Kategorie "unbekannt" führen oder ausschließen. Muss vor der Analyse und dem Modell
entschieden sein (bleibt unter "Offene Entscheidungen").

## E13: Koordinaten von Dezimalkomma auf Punkt umwandeln (03.11.2026)

**Entscheidung:** In `SO.Latitude` und `SO.Longitude` wird das Komma durch einen Punkt ersetzt, danach
Umwandlung in Zahlen.
**Wirkung:** Betrifft alle 2.310 Standorte. Kontrolle: Alle Koordinaten liegen in Deutschland
(Breite 47 bis 55,1, Länge 5,5 bis 15,5).
**Begründung:** Mit Komma bleiben die Werte Text und lassen sich nicht für eine Karte oder Berechnungen nutzen.

## E14: Teilen durch 0 ergibt "leer", nicht 0 % (03.11.2026)

**Entscheidung:** Quoten, deren Nenner 0 ist, bleiben leer (NaN) und werden nicht auf 0 gesetzt.
**Begründung:** Ein Haus ohne Nenner hat keine Quote von 0 %, sondern gar keine. Eine 0 würde "alle durchgefallen" bedeuten.
**Wirkung:** Bei der Fortbildung sind 185 Häuser leer (siehe E15).

## E15: Fortbildungs-Feature = Quote der Nachweispflichtigen + Flag (03.11.2026)

**Entscheidung:** Feature ist `fb_quote_nachweis` = erbracht / nachweispflichtige (leer bei Nenner 0), dazu das Flag
`fb_nachweis_faellig` (1, wenn nachweispflichtige > 0). Die Quote `erbracht / pflichtige` entfällt.
**Begründung:**
- Die Zahlen sind ineinander enthalten (erbracht ≤ nachweispflichtige ≤ pflichtige, geprüft in allen 2.310 Zeilen).
- Laut G-BA-Regelung (FKH-R 2020, § 3 Abs. 3) ist der Nachweis erst alle fünf Jahre fällig und nicht in den ersten fünf Jahren nach Facharztanerkennung. Bei `erbracht / pflichtige` würden Häuser, bei denen noch kein Nachweis fällig ist, 0 % zeigen. Das ist ein Timing-Effekt und kein Fehlverhalten.
- Die Quote der Nachweispflichtigen misst die Erfüllung bei fälliger Pflicht.

**Zerlegung der Nullen (219 Häuser mit erbracht = 0):**

| Gruppe | Häuser | Deutung |
|---|---|---|
| Keine Pflichtigen | 58 | kleine Standorte (Median 23 Betten), vermutlich keine Fachärzte vor Ort (Annahme) |
| Pflichtige, aber keine Nachweispflichtigen | 127 | Nachweis vermutlich noch nicht fällig (Annahme), wenige Pflichtige (Median 3) |
| Nachweispflichtig, aber nichts erbracht | 34 | sehr kleine Zahlen (Median 2 Nachweispflichtige), Ursache nicht in den Daten sichtbar |

**Verteilung:** 2.125 Häuser mit Quote, Median 1,0, Mittel 0,893, 1.291 Häuser genau bei 1,0 (Deckeneffekt).
**Zusammenhang zum Target (Spearman mit `quote_auffaellig`):** −0,094 für `fb_quote_nachweis`, 0,008 für `quote_pflichtige`.
Beide sind schwach, der Zusammenhang wird offen als schwach berichtet.
**Erledigt:** Behandlung der leeren Quoten bei der Modellierung siehe E20 (für die 46 Häuser mit Label).

## E16: Ärzte pro Bett = angestellte Ärzte ÷ Betten (04.11.2026)

**Entscheidung:** `aerzte_pro_bett` = Zeile "Ärzte ohne Belegärzte" (Vollkräfte) geteilt durch `SO.Betten`, leer bei Betten = 0.
Belegärzte werden nicht addiert.
**Begründung:** Belegärzte sind Köpfe (alle Werte ganzzahlig), die angestellten Ärzte Vollkräfte (nur 6 % ganzzahlig).
Beides hat verschiedene Einheiten. Belegärzte sind bei über 75 % der Häuser 0 (Mittel 1,35, Max 70) und eher externe Partner.
**Wirkung:** 2.213 Werte, Median 0,25, Mittel 0,27, Max 1,71, keine Werte über 2. 97 Häuser leer (Betten = 0, siehe E14).
**Beobachtungen:**
- 41 Häuser haben 0 angestellte Ärzte, davon 29 mit Belegärzten (Belegkliniken). Die 0 ist inhaltlich richtig.
- Hohe Werte treten bei kleinen Häusern (kleiner Nenner) und großen Häusern (vermutlich Unikliniken, ambulante Tätigkeit der Ärzte) auf.
  Beides ist erklärbar, kein Fehler. Der ambulante Anteil verzerrt die Kennzahl leicht, weil sie nur Betten im Nenner hat.

## E17: Pflege pro Bett = Pflegefachkräfte ÷ Betten (04.11.2026)

**Entscheidung:** `pflege_pro_bett` = Summe von fünf Zeilen (Gesundheits- und Krankenpfleger/in, Gesundheits- und Kinderkrankenpfleger/in,
Altenpfleger/in, Pflegefachpersonen, Pflegefachpersonen BSc), Vollkräfte, geteilt durch Betten, leer bei Betten = 0.
Helfer und Assistenz (Krankenpflegehelfer/in, Pflegehelfer/in, Pflegeassistent/in) zählen nicht mit.
**Begründung:**
- Die Aufgabe nennt "Pflegekräfte"; die Fachkräfte machen 92 % der Pflege-Vollkräfte aus (391.922 von 425.624).
- Alle fünf Titel gehören in die Summe, weil Häuser je nach Meldung den alten Titel oder "Pflegefachpersonen" verwenden.
- Die Zeilen "(ohne FA-Zuordnung)" sind Teilmengen der Hauptzeilen und werden nie addiert.
- Die Wahl ändert die Rangfolge der Häuser kaum: Spearman 0,979 zwischen Fachkräfte-Variante und Variante inklusive Helfer.
**Annahme:** Die Zuordnung der Berufsgruppen zu "Pflegefachkraft" ist unsere Einordnung, nicht Teil der Daten.
**Wirkung:** 2.213 Werte, Median 0,68, Mittel 0,66, Max 3,50. 9 Häuser ohne Pflegefachkräfte (alle auch ohne Helfer).
2 Häuser über 3 pro Bett (6 Betten mit 21 VK, 8 Betten mit 26,6 VK), vermutlich überwiegend ambulant oder teilstationär (Annahme).
**Fehler beim Erkunden:** Beim ersten Vergleich fielen 380 Häuser ohne Helfer-Zeile heraus, weil leer + Zahl wieder leer ergibt.
Fehlende Zeilen zählen deshalb als 0 Personen.

## E18: Analysetabelle, nichts ausschließen, Träger fehlend = "unbekannt" (04.11.2026)

**Entscheidung:** `analysetabelle.csv` entsteht per Left-Join auf `SO` (2.310 Standorte). Es wird kein Standort ausgeschlossen.
Gefiltert wird erst in der Analyse über `ziel_belastbar` (1.416 Häuser mit Label). Fehlende Trägerangaben (30 Standorte)
werden als eigene Kategorie "unbekannt" geführt.
**Begründung:**
- Die 97 Häuser mit Betten = 0 haben alle kein Label (unter den 1.416 sind die Quoten für Ärzte und Pflege vollständig).
  Die Frage "Betten = 0 ausschließen oder getrennt behandeln" ist für die Modellierung damit erledigt.
- Kleine Häuser (Betten <= 10: 13), Häuser ohne angestellte Ärzte (16) und ohne Pflegefachkräfte (3) sind unter den 1.416 selten (zusammen rund 1 %).
- "unbekannt" erhält 22 Häuser mit Label, die sonst entfallen würden (1,6 %).
- Die Entscheidungen lassen sich bei der Auswertung im Team (Montag) noch ändern, weil die Analysetabelle nichts löscht.
**Wirkung:** 1.416 Häuser mit Label, davon 1.370 mit allen 8 Merkmalen. Es fehlt nur `fb_quote_nachweis` bei 46 Häusern
(kein fälliger Nachweis, Flag `fb_nachweis_faellig` bleibt).
**Einschränkung:** Die Häuser mit Label sind deutlich größer als die ohne (Betten-Median 230 gegen 36, unteres Viertel 132 gegen 17),
weil kleine Häuser meist unter 5 bewertbare QI liegen (E07). Die Aussagen gelten damit für mittlere und große Häuser.
Das wird in der Präsentation offen genannt. Der Uni-Anteil liegt mit Label bei 5,5 %, ohne bei 3,7 %.
 
## E19: Einstellungen der Pipeline bleiben (Teamabgleich, 16.11.2026)

**Entscheidung:** Das Team hat sich auf die Einstellungen der Pipeline geeinigt und behält sie bei:
- Zielgröße: Anteil der auffälligen QI (Codes H, A und U) an allen bewertbaren QI (alle außer N).
- Mindestens 5 bewertbare QI je Standort (MIN_QI = 5).
- Standorte mit 0 Betten bleiben in der Analysetabelle. Es gibt Standorte, die tatsächlich keine Betten haben. Sie haben kein Label, weil die Personalkennzahlen pro Bett dann nicht berechnet werden (Division durch 0, leer).
- Die Analysetabelle (analysetabelle.csv) ist die gemeinsame Grundlage.

**Begründung:** Die Ergebnisse der Gruppenmitglieder waren ähnlich, die Einstellungen wurden gemeinsam geprüft. Die Betreuung hat die Wahl freigegeben.

**Hinweis (aus der deskriptiven Analyse):** H wird nur in 6 von 16 Bundesländern vergeben. Ohne H würden 217 von 1.416 Häusern das Label wechseln. H bleibt trotzdem in der Zielgröße, die Auswirkung steht als Einschränkung im Befund.

## E20: Fehlende Fortbildungsquote im ML-Teil (18.11.2026)

**Entscheidung:** Die 46 Standorte mit Label und leerer Fortbildungsquote (keine nachweispflichtigen Personen) bleiben unverändert (leere Werte). Der Entscheidungsbaum und der Random Forest verarbeiten sie direkt.

**Begründung:** Test mit Alternative (Median einsetzen plus Kennzeichen fb_fehlt) ergab dieselbe Trefferquote (0,542). Der Baum verwendet die Fortbildungsquote nicht. Anteil Label 1 bei den 46 Häusern: 39 % (übrige 50 %), bei dieser Gruppengröße nicht gesichert.

**Hinweis:** Bei Modellen, die keine leeren Werte verarbeiten, Option C (Median + Kennzeichen) verwenden.

## E21: Aufteilung Training und Test aus dem Team (18.11.2026)

**Entscheidung:** Für den Entscheidungsbaum und den Random Forest gilt die Aufteilung der Kollegin aus Power BI: 295 Teststandorte (Datei `295 Standort-IDs_fuer_Philip.csv`), die übrigen 1.121 zum Lernen.
**Begründung:** Mit denselben Testhäusern lassen sich die Kennzahlen des Modells mit dem DAX-Risikowert der Kollegin vergleichen. Im Testteil liegen 47,1 % im Label 1, die Basislinie (immer Label 0) liegt bei 52,9 %.
**Alternative:** Eigene 80/20-Aufteilung (284 Testhäuser). Dasselbe Modell kam dort auf Accuracy 54,2 % und Recall 33 %, auf dem Team-Testteil auf 55,6 % und Recall 12 %. Bei knapp 300 Testhäusern schwanken Kennzahlen um etwa ±6 Prozentpunkte.
**Wirkung:** Zusätzlich zur Team-Aufteilung wird eine 5-fache Kreuzvalidierung über alle 1.416 Häuser berichtet (Baum 51,6 %, Random Forest 51,3 %, Basislinie 50,3 %). Sie ist verlässlicher als ein einzelner Testteil.
**Offen:** Der Vergleich mit dem DAX-Modell auf allen 1.416 Häusern (siehe `befund_modell.md`).

## E22: Zusatzanalyse Fachbereich ohne Änderung der Pipeline (24.11.2026)

**Entscheidung:** Die Anregung des Betreuers (Einfluss der Fachrichtung) wird mit den Leistungsbereichen der Qualitätssicherung untersucht. Pipeline und Analysetabelle bleiben unverändert. Alle neuen Größen werden nur in den Notebooks `03_fachbereich` und `04_fachbereich_modell` aus der QI-Tabelle berechnet.
**Begründung:** Die Leistungsbereiche sind das genauere Maß und stecken schon in der QI-Tabelle (30 Bereiche, 190 Indikatoren). Die Fachabteilungen (`FA.csv`, `Abt301.csv`) wurden nicht gesondert ausgewertet.
**Vor der Auswertung festgelegt:** Mindestens 100 Häuser mit und ohne Bereich (16 Bereiche), Indikatoren mit mindestens 30 Häusern, Zusatzprüfung bei Häusern mit mindestens 20 bewertbaren QI.
**Methode:** Die erwartete Haus-Quote (Mix der Indikatoren, Quote der übrigen Häuser) wird für die Korrelationsanalysen „leave-one-out“ berechnet. Im Modell erzeugte das ein Datenleck (AUC 0,947 bei Häusern mit 5 bis 9 QI, erste Auswertung mit AUC 0,60 verworfen). Deshalb wird sie im Modell in jedem Kreuzvalidierungs-Durchlauf nur aus den Trainingshäusern berechnet.
**Wirkung:** Die Bereichs-Quote unterscheidet sich stark (1,7 % bis 12,7 %), auf Hausebene bleibt der Effekt klein (Spearman 0,14 bei Häusern ab 20 QI, Modell AUC +0,02, im Bereich der Schwankung). Bundesland und Uniklinik bleiben nach Herausrechnen des Fachmixes bestehen. Bei 90 von 190 Indikatoren ist der Referenzbereich relativ (Perzentil), „auffällig“ heißt dort „am schlechtesten Ende der Verteilung“. Details in `befund_fachbereich.md`.
**Einschränkung:** Die erwartete Haus-Quote ist kein unabhängiges Merkmal des Hauses, sie wird aus denselben Indikatoren abgeleitet wie das Ziel und eignet sich nicht für eine Vorhersage von außen.

## Offene Entscheidungen (Stand 03.12.2026)

| Thema | Frage | Stand |
|---|---|---|
| Fachabteilungen als Gruppen | `FA.csv` und `Abt301.csv` den Häusern gegenüberstellen? (optional) | offen |
| Ergebnisse für den Teamabgleich | Sind Bundesland und Uniklinik nach Bereinigung um den Fachmix für den Abgleich relevant? | offen, mit dem Team klären |

### Erledigt

| Thema | Entscheidung |
|---|---|
| Pflegekräfte | Nur Pflegefachkräfte (E17), Pipeline im Teamabgleich beibehalten (E19) |
| Stadt/Land | Ableitung aus `SO.Kreis` (E11), Pipeline im Teamabgleich beibehalten (E19) |
| Betten = 0 und kleine Häuser | Bleiben in der Tabelle, ohne Label (E10, E18, E19) |
| Fortbildung, leere Quote (185 Häuser, davon 46 mit Label) | Leer lassen, Baum und Forest verarbeiten sie direkt (E15, E20) |
| Trägerangabe fehlt (30 Standorte) | Eigene Kategorie „unbekannt“ (E18) |
