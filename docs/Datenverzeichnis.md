# Datenverzeichnis

Beschreibt, **welche Tabellen und Spalten** das Projekt nutzt, woher sie kommen und was darin steht.
Stand: 03.11.2026 (Tag 2). Wird mit jedem Pipeline-Schritt ergänzt.

Datengrundlage: G-BA Qualitätsberichte (Qb-R), Berichtsjahr 2023, 84 CSV-Tabellen.
Rohdaten liegen nur lokal in `data/raw` und sind nicht im Repo.

## 1. Tabellenauswahl

Von den 84 Tabellen nutzt das Projekt vier. Alle hängen über `SO.QBID` (Standort-ID) zusammen.

| Tabelle | Zeilen | Rolle | Status |
|---|---|---|---|
| `QS.Qualitätsindikator` | 417.799 (roh) | Quelle der Zielgröße | bereinigt (Schritt 1 und 2) |
| `SO` | 2.310 | Stammtabelle, eine Zeile je Standort, Basis für den späteren Merge | Merkmale aufbereitet (Schritt 3) |
| `QS.Fortbildung` | 2.310 | Fortbildungsquote | offen |
| `SO.Personalliste` | 78.637 | Ärzte und Pflegekräfte pro Bett | offen |

Nicht genutzt: alle `*.Key`-Lookups, Textseiten, die abteilungsbezogenen Tabellen (`FA`, `HD`, `OPS`, ...) und `GIQI`
(nur 144 Standorte). Begründungen im Entscheidungslog (E01).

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
| `QSQI.Leistungsbereich` | Fachgebiet des Indikators | |
| `QSQI.Indikator` | Name des Indikators, am Anfang die 5-stellige ID | |
| `QSQI.ArtDesWertes` | `QI` = Qualitätsindikator, sonst Kennzahl (TKez, EKez, KKez, TKEZ) | nur `QI` wird genutzt |
| `QSQI.Ergebnis` | Ergebniswert des Standorts | Dezimalkomma möglich, teils leer |
| `QSQI.Referenzbereich` | Bereich, in dem ein Ergebnis als unauffällig gilt | teils Freitext statt Zahl |
| `QSQI.Referenzwert` | Zahlenwert zum Referenzbereich | bei etwa der Hälfte leer |
| `QSQI.Bundesdurchschnitt` | Bundesweiter Vergleichswert | |
| `QSQI.FallzahlGrundgesamtheit` | Fälle, auf die sich das Ergebnis bezieht | teils leer |

### Bewertungscodes (`QSErgBewStrukDialog`)

Der erste Buchstabe bestimmt die Gruppe. Zahlen in der bereinigten QI-Tabelle (108.820 Zeilen):

| Gruppe | Bedeutung | Zeilen |
|---|---|---|
| R (R10) | Ergebnis liegt im Referenzbereich | 71.559 |
| N (N01, N02, N99) | Bewertung nicht vorgesehen | 31.283 |
| U (U61, U62, U63, U99) | nach Strukturiertem Dialog qualitativ unauffällig | 2.871 |
| A (A71, A72, A99) | nach Strukturiertem Dialog qualitativ auffällig | 1.220 |
| H (H99) | Einrichtung auf rechnerisch auffälliges Ergebnis hingewiesen | 851 |
| S (S92, S99) | Sonstiges | 547 |
| D (D80, D81, D99) | Bewertung nicht möglich wegen fehlerhafter Dokumentation | 489 |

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

## 6. Merkmaltabelle `merkmale_so.csv`

Entsteht in Schritt 3 (`03_merkmale_so.py`), eine Zeile je Standort mit nur den gewählten Merkmalen.
Ablage: `data/processed/merkmale_so.csv` (nicht im Repo). 2310 Zeilen.

| Spalte | Bedeutung | Typ | Kommentar |
|---|---|---|---|
| `SO.QBID` | Standort-ID (eindeutig)| Text | Schlüssel zu allen anderen Tabellen |
| `betten` | Anzahl Betten pro Standort | Integer | 97 Standorte haben 0 Betten |
| `uni` | Uniklinik Ja=1 Nein=0 | 0/1 | 111 Ja, 2.199 Nein |
| `betten_gueltig` | Betten größer als 0 | True/False | Markiert die 97 Nullwerte, damit sie schnell filterbar sind |
| `traeger_art` | Träger: privat / freigemeinnützig / öffentlich | Text | 30 Standorte ohne Angabe (leer). "Kirchlich" steckt in freigemeinnützig |
| `bundesland` | zugehöriges Bundesland des Standorts | Text | 16 Werte
| `kreis` | Kreis des Standorts, mit Zusatz in Klammern | Text | z. B. "Ostholstein (Kreis)" |
| `stadt_land` | Stadt oder Land | Text | Aus dem Klammerzusatz bei `kreis` abgeleitet: Kreisfreie Stadt und Stadtkreis = Stadt (753), Landkreis und Kreis = Land (1.557) |
| `latitude` | Breitengrad | Zahl | Aus Dezimalkomma umgewandelt, alle in Deutschland |
| `longitude` | Längengrad | Zahl | wie `latitude` |

## 7. Merkmalstabelle Fortbildung `merkmale_fortbildung.csv`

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

## Bekannte Datenprobleme (bisher)

- Rohtabelle enthält Duplikate: 417.799 Zeilen werden zu 164.023 (siehe E03).
- Von 2.310 Standorten haben 489 keine bewertbaren QI und damit keine Zielgröße (1.821 haben sie).
- Weitere Probleme bei `SO` (Betten = 0, fehlende Trägerangaben, Dezimalkomma bei Koordinaten) und der
  Personalliste sind erkannt, aber noch nicht bereinigt.
- `QS.Fortbildung`: Die Quote hat einen starken Deckeneffekt (1.291 von 2.125 Häusern bei 1,0) und bei kleinen Nennern (Median 2 bis 3 Personen) nur grobe Stufen. 185 Häuser haben keine fälligen Nachweise und damit keine Quote.