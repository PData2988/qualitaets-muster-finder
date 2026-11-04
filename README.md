# Qualitäts-Muster-Finder

Was verrät die Struktur eines Krankenhauses über seine Qualität?
Datengrundlage: G-BA Qualitätsberichte, Berichtsjahr 2023.

## Ordner
- data/raw: Rohdaten (nicht im Repo, lokal ablegen)
- data/processed: erzeugte Tabellen (nicht im Repo)
- src: Skripte
- docs: Datenverzeichnis und Entscheidungslog

## Pipeline starten

Die Pipeline erzeugt aus den Rohdaten eine Analysetabelle mit einer Zeile je Krankenhaus-Standort
(`data/processed/analysetabelle.csv`, 2.310 Zeilen).

### 1. Voraussetzungen

- Python 3 (getestet mit 3.13) und die Pakete aus `requirements.txt`:

  ```
  pip install -r requirements.txt
  ```

### 2. Rohdaten ablegen

Die Rohdaten sind nicht im Repo (Größe, Datenschutz). Die G-BA-Qualitätsberichte (Berichtsjahr 2023, Qb-R, CSV)
müssen mit genau diesen Dateinamen in `data/raw` liegen:

| Datei | Inhalt |
|---|---|
| `QS.Qualitätsindikator.csv` | Qualitätsindikatoren (ca. 1 GB) |
| `SO.csv` | Standorte |
| `QS.Fortbildung.csv` | Fortbildungsnachweise |
| `SO.Personalliste.csv` | Personal je Standort |

### 3. Starten

Im Hauptordner des Repos (dort, wo diese README liegt):

```
python src/philipp/run_pipeline.py
```

Das Skript führt die nummerierten Schritte `01_...` bis `06_...` nacheinander aus und bricht beim ersten Fehler ab.
Der Lauf dauert wegen der großen QI-Tabelle einige Minuten.

### 4. Ergebnis und Kontrolle

Am Ende steht `data/processed/analysetabelle.csv`. Erwartete Kontrollwerte in der Ausgabe von Schritt 6:

- 2.310 Zeilen, 23 Spalten
- 1.416 Standorte mit Label (704 mit 1, 712 mit 0)
- 1.370 davon mit allen 8 Merkmalen (nur `fb_quote_nachweis` fehlt bei 46)

Weichen die Zahlen ab, stimmen die Rohdaten oder die Einstellungen nicht. Die Einstellungen (Auswahl der Bewertungscodes,
Mindestanzahl, Schwelle) stehen oben in `src/philipp/02_zielgroesse.py` und sind im Entscheidungslog begründet.

### Schritte

| Skript | Aufgabe | Ausgabe in `data/processed` |
|---|---|---|
| `01_laden_qi.py` | QI-Tabelle auf nötige Spalten kürzen, Duplikate entfernen | `qi_bereinigt.csv` |
| `02_zielgroesse.py` | Quote auffälliger QI je Standort, Label "über Median" | `ziel_pro_standort.csv` |
| `03_merkmale_so.py` | Betten, Träger, Uni, Region | `merkmale_so.csv` |
| `04_fortbildung.py` | Fortbildungsquote | `merkmale_fortbildung.csv` |
| `05_personal.py` | Ärzte und Pflegekräfte pro Bett | `merkmale_personal.csv` |
| `06_zusammenfuehren.py` | alles zu einer Tabelle zusammenführen | `analysetabelle.csv` |

Begründungen für alle Festlegungen: `docs/Entscheidungslog.md`. Bedeutung der Tabellen und Spalten: `docs/Datenverzeichnis.md`.

## Analysetabelle ansehen

[📊 Analysetabelle im Browser öffnen](https://claude.ai/artifact/LiaX1KA9txvuZs4E1sAMq7)
