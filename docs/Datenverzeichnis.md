# Datenverzeichnis

Beschreibt, **welche Tabellen und Spalten** das Projekt nutzt, woher sie kommen und was darin steht.
Stand: 03.12.2026. Pipeline (Schritte 1 bis 6) und die Auswertungs-Notebooks 01 bis 04 sind abgeschlossen.

Datengrundlage: G-BA Qualitätsberichte (Qb-R), Berichtsjahr 2023, 84 CSV-Tabellen.
Rohdaten liegen nur lokal in `data/raw` und sind nicht im Repo.

## 1. Tabellenauswahl

Von den 84 Tabellen nutzt das Projekt vier. Alle hängen über `SO.QBID` (Standort-ID) zusammen.

| Tabelle | Zeilen | Rolle | Status |
|---|---|---|---|
| `QS.Qualitätsindikator` | 417.799 (roh) | Quelle der Zielgröße | bereinigt (Schritt 1 und 2) |
| `SO` | 2.310 | Stammtabelle, eine Zeile je Standort, Basis für den späteren Merge | Merkmale aufbereitet (Schritt 3) |
| `QS.Fortbildung` | 2.310 | Fortbildungsquote | Merkmal aufbereitet (Schritt 4) |
| `SO.Personalliste` | 78.637 | Ärzte und Pflegekräfte pro Bett | Merkmale aufbereitet (Schritt 5) |

Nicht genutzt: alle `*.Key`-Lookups, Textseiten, die abteilungsbezogenen Tabellen (`FA`, `HD`, `OPS`, ...) und `GIQI`
(nur 144 Standorte). Begründungen im Entscheidungslog (E01). Die Fachabteilungen (`FA.csv`, `Abt301.csv`) wurden auch in der Zusatzanalyse Fachbereich nicht ausgewertet (E22), dort dienen die Leistungsbereiche der QI-Tabelle.

## 2. Schlüssel

| Schlüssel | Bedeutung | Gilt für |
|---|---|---|
| `SO.QBID` | ID des Standorts im Qualitätsbericht (4-stellig) | QI-Tabelle, `SO`, `QS.Fortbildung`, `SO.Personalliste` |
| `QSQI.AEKey` | Schlüssel der Auswertungseinheit, genau ein Wert je `SO.QBID` | nur QI-Tabelle, kein Indikator-Schlüssel |

Die Indikator-ID steht als 5-stellige Zahl am Anfang des Textes in `QSQI.Indikator` (z. B. 52009).

## 3. QI-Tabelle: Rohdaten und bereinigte Fassung

Quelle: `data/raw/QS.Qualitätsindikator.csv`, 29 Spalten, ca. 1 GB. Geladen werden 11 Spalten.
Alle Spalten werden zunächst als Text gelesen (`dtype=str`), Zahlen werden gezielt umgewandelt.

| Spalte | Bedeutung | Besonderheit |
|---|---|---|
| `SO.QBID` | Standort-ID | Verbindung zu `SO` |
| `QSErgBewStrukDialog` | Bewertung des Ergebnisses (Buchstabe + Zahl) | siehe Codes unten |
| `QSQI.AEKey` | Schlüssel der Auswertungseinheit | ein Wert je Standort |
| `QSQI.Leistungsbereich` | Fachgebiet des Indikators, am Anfang das Kürzel (z. B. `DEK`, `PCI`, `GYN-OP`) | 30 Bereiche bei den bewertbaren QI der 1.416 Häuser |
| `QSQI.Indikator` | Name des Indikators, am Anfang die 5-stellige ID | 190 Indikatoren bei den bewertbaren QI der 1.416 Häuser |
| `QSQI.ArtDesWertes` | `QI` = Qualitätsindikator, sonst Kennzahl (TKez, EKez, KKez, TKEZ) | nur `QI` wird genutzt |
| `QSQI.Ergebnis` | Ergebniswert des Standorts | Dezimalkomma möglich, teils leer |
| `QSQI.Referenzbereich` | Bereich, in dem ein Ergebnis als unauffällig gilt | teils Freitext statt Zahl. Bei 90 von 190 Indikatoren relativ (Perzentil, z. B. „≤ 2,27 (95. Perzentil)“): auffällig heißt dort „am schlechtesten Ende der Verteilung“ |
| `QSQI.Referenzwert` | Zahlenwert zum Referenzbereich | bei etwa der Hälfte leer |
| `QSQI.Bundesdurchschnitt` | Bundesweiter Vergleichswert | |
| `QSQI.FallzahlGrundgesamtheit` | Fälle, auf die sich das Ergebnis bezieht | teils leer, Text möglich (z. B. `<=3` bei kleinen Fallzahlen) |

### Bewertungscodes (`QSErgBewStrukDialog`)

Der erste Buchstabe bestimmt die Gruppe. Zahlen in der bereinigten QI-Tabelle (108.820 Zeilen):

| Gruppe | Bedeutung | Zeilen | Rolle in der Zielgröße |
|---|---|---|---|
| R (R10) | Ergebnis liegt im Referenzbereich | 71.559 | bewertbar, nicht auffällig |
| N (N01, N02, N99) | Bewertung nicht vorgesehen | 31.283 | nicht bewertbar (zählt nicht mit) |
| U (U61, U62, U63, U99) | nach Strukturiertem Dialog qualitativ unauffällig | 2.871 | bewertbar, **auffällig** |
| A (A71, A72, A99) | nach Strukturiertem Dialog qualitativ auffällig | 1.220 | bewertbar, **auffällig** |
| H (H99) | Einrichtung auf rechnerisch auffälliges Ergebnis hingewiesen | 851 | bewertbar, **auffällig** |
| S (S92, S99) | Sonstiges | 547 | bewertbar, nicht auffällig |
| D (D80, D81, D99) | Bewertung nicht möglich wegen fehlerhafter Dokumentation | 489 | bewertbar, nicht auffällig |

Begründung der Zuordnung in E05 und E06. U zählt als auffällig, weil das rechnerische Ergebnis außerhalb des Referenzbereichs lag, auch wenn der Dialog es später entlastet hat.

**N ist nicht einheitlich** (Prüfung vom 03.12.2026): Bei 55 % der N-Zeilen fehlt das Ergebnis, bei 45 % (13.961) gibt es ein Ergebnis und eine Fallzahl, aber keine Bewertung. Der Referenzbereich ist bei allen N-Zeilen vorhanden. Die Ursache ist nicht geprüft.

**Code H** wird nur in 6 von 16 Bundesländern vergeben (Rheinland-Pfalz, Mecklenburg-Vorpommern, Nordrhein-Westfalen, Hessen, Baden-Württemberg, Bayern). Ohne H würden 217 von 1.416 Häusern das Label wechseln (E19).

Hinweis: A71, A72, U61 bis U63, D80, D81 und S92 stehen nicht in der Lookup-Tabelle `BewertungStrukDialog`.
Die Bedeutung ist aus dem Buchstaben abgeleitet (Annahme, siehe Entscheidungslog E09).

## 4. Zieltabelle `ziel_pro_standort.csv`

Entsteht in Schritt 2 (`02_zielgroesse.py`), eine Zeile je Standort mit mindestens einem bewertbaren QI.
Ablage: `data/processed/ziel_pro_standort.csv` (nicht im Repo). 1.821 Zeilen.

| Spalte | Bedeutung | Wertebereich |
|---|---|---|
| `SO.QBID` | Standort-ID (eindeutig) | |
| `n_bewertbar` | Anzahl bewertbarer QI (alle außer N-Codes) | 2 bis 183 |
| `n_auffaellig` | davon mit Code H, A oder U | ganze Zahl |
| `n_bestaetigt_A` | davon mit Code A (im Dialog bestätigt) | ganze Zahl |
| `quote_auffaellig` | `n_auffaellig / n_bewertbar` (Zielgröße) | 0 bis 1 |
| `quote_A` | `n_bestaetigt_A / n_bewertbar` (zweite Variante) | 0 bis 1 |
| `ziel_belastbar` | `True`, wenn `n_bewertbar` mindestens 5 | True/False |
| `ueber_median` | Label: 1, wenn `quote_auffaellig` größer als der Median, sonst 0 | 1 / 0 / leer |

`ueber_median` ist leer, wenn `ziel_belastbar` False ist. Median der Quote (nur belastbare Häuser): 0,0571.
Kennzahlen: 1.416 belastbar, Label 1 bei 704 Häusern, Label 0 bei 712.

## 5. Merkmaltabelle `merkmale_so.csv`

Entsteht in Schritt 3 (`03_merkmale_so.py`), eine Zeile je Standort mit nur den gewählten Merkmalen.
Ablage: `data/processed/merkmale_so.csv` (nicht im Repo). 2.310 Zeilen.

| Spalte | Bedeutung | Typ | Kommentar |
|---|---|---|---|
| `SO.QBID` | Standort-ID (eindeutig)| Text | Schlüssel zu allen anderen Tabellen |
| `betten` | Anzahl Betten pro Standort | Integer | 97 Standorte haben 0 Betten |
| `uni` | Uniklinik Ja=1 Nein=0 | 0/1 | 111 Ja, 2.199 Nein (unter den 1.416 Häusern mit Label: 78 Ja) |
| `betten_gueltig` | Betten größer als 0 | True/False | Markiert die 97 Nullwerte, damit sie schnell filterbar sind |
| `traeger_art` | Träger: privat / freigemeinnützig / öffentlich | Text | 30 Standorte ohne Angabe (leer). "Kirchlich" steckt in freigemeinnützig |
| `bundesland` | zugehöriges Bundesland des Standorts | Text | 16 Werte |
| `kreis` | Kreis des Standorts, mit Zusatz in Klammern | Text | z. B. "Ostholstein (Kreis)" |
| `stadt_land` | Stadt oder Land | Text | Aus dem Klammerzusatz bei `kreis` abgeleitet: Kreisfreie Stadt und Stadtkreis = Stadt (753), Landkreis und Kreis = Land (1.557) |
| `latitude` | Breitengrad | Zahl | Aus Dezimalkomma umgewandelt, alle in Deutschland |
| `longitude` | Längengrad | Zahl | wie `latitude` |

## 6. Merkmalstabelle Fortbildung `merkmale_fortbildung.csv`

Entsteht in Schritt 4 (`04_fortbildung.py`) aus `data/raw/QS.Fortbildung.csv`, eine Zeile je Standort (2.310).
Ablage: `data/processed/merkmale_fortbildung.csv` (nicht im Repo).

Rohspalten (4, eine Zeile je `SO.QBID`, keine fehlenden Werte, Personenzahlen):

| Rohspalte | Bedeutung |
|---|---|
| `QS.Fortbildungspflichtige` | Personen, die der Fortbildungspflicht unterliegen (Fachärzte, Psychotherapeuten) |
| `QS.Nachweispflichtige` | davon Personen, deren Nachweis fällig ist |
| `QS.Fortbildungsnachweis_Erbracht_Habende` | davon Personen, die den Nachweis erbracht haben |
| `SO.QBID` | Standort-ID |

Ausgabespalten:

| Spalte | Bedeutung | Wertebereich |
|---|---|---|
| `SO.QBID` | Standort-ID (eindeutig) | |
| `fb_quote_nachweis` | erbracht / nachweispflichtige, leer bei 0 Nachweispflichtigen | 0 bis 1, 185 leer |
| `fb_nachweis_faellig` | 1, wenn mindestens eine Person nachweispflichtig ist | 1 (2.125) / 0 (185) |

Kennzahlen: Median 1,000, Mittel 0,893, 1.291 Häuser genau bei 1,0. Begründung der Auswahl in E15.

## 7. Merkmalstabelle Personal `merkmale_personal.csv`

Entsteht in Schritt 5 (`05_personal.py`) aus `data/raw/SO.Personalliste.csv` und `data/raw/SO.csv`, eine Zeile je Standort (2.310).
Ablage: `data/processed/merkmale_personal.csv` (nicht im Repo).

Aufbau der Rohtabelle `SO.Personalliste`: 78.637 Zeilen, 19 Spalten, Long-Format. Je Standort und Personalart steht eine Zeile
(im Mittel 34 Zeilen je Standort, 8 bis 75). Je Standort und Personalart gibt es genau eine Zeile, keine fehlenden Zahlen.
Gelesen werden nur drei Spalten, Personennamen werden nicht geladen.

| Rohspalte | Bedeutung | Besonderheit |
|---|---|---|
| `SO.QBID` | Standort-ID | Verbindung zu `SO` |
| `SO.Personal.Type` | Personalart (z. B. "Ärzte ohne Belegärzte", "Altenpfleger/in") | über 80 verschiedene Arten |
| `SO.Personal.Anzahl` | Anzahl der Personen | Dezimalkomma, Vollkräfte (Belegärzte: Köpfe) |

Verwendete Personalarten:

| Gruppe | Personalarten | Verwendung |
|---|---|---|
| Ärzte | "Ärzte ohne Belegärzte" | Zähler von `aerzte_pro_bett` (E16) |
| Pflegefachkräfte | "Gesundheits- und Krankenpfleger/in", "Gesundheits- und Kinderkrankenpfleger/in", "Altenpfleger/in", "Pflegefachpersonen", "Pflegefachpersonen BSc" | Summe ist Zähler von `pflege_pro_bett` (E17) |

Nicht verwendet: Belegärzte (Köpfe statt Vollkräfte), Helfer und Assistenz (Krankenpflegehelfer/in, Pflegehelfer/in, Pflegeassistent/in),
alle Zeilen mit "(ohne FA-Zuordnung)" (Teilmengen der Hauptzeilen, dürfen nie addiert werden) sowie alle übrigen Berufsgruppen
(Hebammen, Therapieberufe, Assistenzberufe und weitere).

Ausgabespalten:

| Spalte | Bedeutung | Wertebereich |
|---|---|---|
| `SO.QBID` | Standort-ID (eindeutig) | |
| `betten` | Bettenzahl aus `SO.Betten` | 0 bis 3.011 |
| `aerzte_vk` | angestellte Ärzte in Vollkräften ("Ärzte ohne Belegärzte") | 0 bis 3.034,26 |
| `pflege_vk` | Pflegefachkräfte in Vollkräften (Summe der 5 Arten) | 0 oder mehr |
| `aerzte_pro_bett` | `aerzte_vk` / `betten`, leer bei Betten = 0 | 0 bis 1,71, 97 leer |
| `pflege_pro_bett` | `pflege_vk` / `betten`, leer bei Betten = 0 | 0 bis 3,50, 97 leer |

Fehlt für ein Haus die Zeile einer Personalart, zählt das als 0 Personen (bei Pflege relevant, weil nicht jedes Haus alle fünf Arten meldet).
Betten und Vollkräfte bleiben als Rohwerte in der Tabelle, damit sich die Quoten nachrechnen lassen.

Kennzahlen:

| Merkmal | Werte | Median | Mittel | Maximum |
|---|---|---|---|---|
| `aerzte_pro_bett` | 2.213 | 0,250 | 0,266 | 1,71 |
| `pflege_pro_bett` | 2.213 | 0,682 | 0,663 | 3,50 |

Begründung der Definitionen in E16 (Ärzte) und E17 (Pflege).

## 8. Analysetabelle `analysetabelle.csv`

Entsteht in Schritt 6 (`06_zusammenfuehren.py`), eine Zeile je Standort (2.310), 23 Spalten.
Ablage: `data/processed/analysetabelle.csv` (nicht im Repo).

Aufbau: Left-Join auf `SO.QBID` mit `merkmale_so.csv` als Basis, dazu `ziel_pro_standort.csv`, `merkmale_fortbildung.csv`
und `merkmale_personal.csv`. Die Spalte `betten` kommt nur einmal vor. Es wird kein Standort ausgeschlossen.

| Gruppe | Spalten | Quelle |
|---|---|---|
| Schlüssel | `SO.QBID` | alle |
| Stammdaten | `betten`, `uni`, `betten_gueltig`, `traeger_art`, `bundesland`, `kreis`, `stadt_land`, `latitude`, `longitude` | Schritt 3 |
| Ziel | `n_bewertbar`, `n_auffaellig`, `n_bestaetigt_A`, `quote_auffaellig`, `quote_A`, `ziel_belastbar`, `ueber_median` | Schritt 2 |
| Fortbildung | `fb_quote_nachweis`, `fb_nachweis_faellig` | Schritt 4 |
| Personal | `aerzte_vk`, `pflege_vk`, `aerzte_pro_bett`, `pflege_pro_bett` | Schritt 5 |

Die acht Merkmale für die Analyse: `betten`, `aerzte_pro_bett`, `pflege_pro_bett`, `traeger_art`, `bundesland`, `stadt_land`,
`uni`, `fb_quote_nachweis`. Ziel: `ueber_median` (nur bei `ziel_belastbar` = True).

Bearbeitung:
- `traeger_art` fehlend (30 Standorte) wird zu `unbekannt` (E18).
- Die Ziel-Spalten sind bei 489 Standorten leer (keine bewertbaren QI), `ueber_median` zusätzlich bei den 405 nicht belastbaren.
- Quoten pro Bett sind bei Betten = 0 leer (97 Standorte, alle ohne Label).

Kennzahlen: 1.416 Standorte mit Label (704 Label 1, 712 Label 0), davon 1.370 mit allen 8 Merkmalen.
Es fehlt nur `fb_quote_nachweis` bei 46 Standorten (kein fälliger Nachweis).

Einschränkung: Die Standorte mit Label sind größer als die ohne (Betten-Median 230 gegen 36).

## 9. Abgeleitete Größen in den Auswertungs-Notebooks (nicht in der Pipeline)

Die Analysetabelle und die Pipeline bleiben für die Notebooks unverändert (E22). Die folgenden Größen werden erst im jeweiligen Notebook berechnet.

| Größe | Bedeutung | Notebook |
|---|---|---|
| `ind` | Nummer des Indikators, erstes Wort von `QSQI.Indikator` | 03, 04 |
| `lb` | Kürzel des Leistungsbereichs, erstes Wort von `QSQI.Leistungsbereich` | 03, 04 |
| Bereichs-Quote | Anteil auffälliger QI-Ergebnisse (H, A, U) an den bewertbaren in einem Leistungsbereich, über alle Häuser (Gesamt-Quote aller QI: 6,4 %) | 03 |
| Erwartete Haus-Quote | Mittel der Quoten der übrigen Häuser bei den Indikatoren eines Hauses. In den Korrelationsanalysen „leave-one-out“, im Modell nur aus den Trainingshäusern (E22) | 03, 04 |
| Abweichung | tatsächliche minus erwartete Haus-Quote | 03 |
| Merkmalsspalten fürs Modell | 26 Spalten aus den 8 Merkmalen (4 Zahlen-Merkmale, Uni, Stadt/Land, 4 Trägerarten einschließlich „unbekannt“, 16 Bundesländer). Keine Spalte aus der Zielberechnung. | 02, 04 |

Begriffe: **Haus-Quote** = `quote_auffaellig` (Anteil auffälliger QI an den bewertbaren QI eines Standorts, Median 0,0571). Sie ist die Zielgröße und nicht zu verwechseln mit der Bereichs-Quote oder der Fortbildungsquote.

Zusätzliche Datei: `295 Standort-IDs_fuer_Philip.csv` in `data/processed/`, die Teststandorte der Team-Aufteilung (E21).

## 10. Ergebnisdateien

| Datei | Inhalt |
|---|---|
| `analyse/philipp/01_deskriptive_analyse.ipynb` | zehn Abbildungen, p-Werte, Prüfungen zu Uniklinik und Bundesland |
| `analyse/philipp/02_entscheidungsbaum.ipynb` | Entscheidungsbaum, Random Forest, Kennzahlen, Kreuzvalidierung |
| `analyse/philipp/03_fachbereich.ipynb` | Leistungsbereiche, erwartete Haus-Quote, Abweichung (Abbildung 11) |
| `analyse/philipp/04_fachbereich_modell.ipynb` | Modell mit Fachprofil-Merkmalen, Leck-Kontrolle |
| `reports/befund.md`, `reports/befund_modell.md`, `reports/befund_fachbereich.md` | Befunde zu den Notebooks |
| `reports/abbildungen/` | Abbildungen 01 bis 11 |

## Bekannte Datenprobleme

- Rohtabelle enthält Duplikate: 417.799 Zeilen werden zu 164.023 (siehe E03). Die Ursache ist nicht geprüft.
- Von 2.310 Standorten haben 489 keine bewertbaren QI und damit keine Zielgröße (1.821 haben sie). 405 davon haben zu wenige (unter 5) und werden nicht belastbar markiert, es bleiben 1.416 mit Label.
- Die Standorte mit Label sind deutlich größer als die ohne (Betten-Median 230 gegen 36). Die Ergebnisse gelten für mittlere und große Häuser.
- Behandelt, siehe Entscheidungslog: Betten = 0 (E10, E18), fehlende Trägerangaben (E12, E18), Dezimalkomma bei Koordinaten (E13), leere Quoten (E14, E20), Personalarten (E16, E17).
- Code H wird nur in 6 von 16 Ländern vergeben. Das beeinflusst Label und Bundesland-Merkmal gleichzeitig (E19).
- Die N-Zeilen sind gemischt (siehe Abschnitt 3). Bei 90 von 190 Indikatoren ist der Referenzbereich relativ (Perzentil).
- Kleine Nenner: Bei Häusern mit genau 5 bewertbaren QI springt die Haus-Quote in 20-%-Schritten (107 Häuser), 78 Häuser (11 % der Label-1-Häuser) liegen nur wegen eines einzigen auffälligen QI in Label 1.
- `QS.Fortbildung`: Die Quote hat einen starken Deckeneffekt (1.291 von 2.125 Häusern bei 1,0) und bei kleinen Nennern (Median 2 bis 3 Personen) nur grobe Stufen. 185 Häuser haben keine fälligen Nachweise und damit keine Quote (46 davon mit Label).
- `SO.Personalliste`: Long-Format mit über 80 Personalarten. Zeilen mit "(ohne FA-Zuordnung)" sind Teilmengen der Hauptzeilen und dürfen nicht addiert werden.
- `SO.Personalliste`: Belegärzte sind Köpfe (alle Werte ganzzahlig), alle übrigen Arten Vollkräfte. Beides darf nicht addiert werden.
- `SO.Personalliste`: Bei 41 Häusern gibt es 0 angestellte Ärzte, davon 29 mit Belegärzten (Belegkliniken).
- Personal pro Bett ist bei Häusern mit Betten = 0 (97) nicht definiert. Bei sehr kleinen Häusern ist die Quote durch den kleinen Nenner überzeichnet (2 Häuser über 3 Pflegekräfte je Bett), bei großen Häusern verzerren ambulante Tätigkeiten die Kennzahl.
