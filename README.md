# Qualitäts-Muster-Finder

**Was verrät die Struktur eines Krankenhauses über seine Qualität?**
Eine datenanalytische Untersuchung der G-BA-Qualitätsberichte 2023 mit Auswertungs-Notebooks, Entscheidungsdokumentation und interaktiver Streamlit-App.

![Python](https://img.shields.io/badge/Python-3.13%2B-12239E)
![Streamlit](https://img.shields.io/badge/Streamlit-1.65-E66C37)
![Daten](https://img.shields.io/badge/Daten-G--BA%20Qb--R%202023-09124F)

---

## Inhalt

1. [Worum es geht](#worum-es-geht)
2. [Ergebnisse auf einen Blick](#ergebnisse-auf-einen-blick)
3. [Schnellstart](#schnellstart)
4. [Die Pipeline](#die-pipeline)
5. [Die Streamlit-App](#die-streamlit-app)
6. [Auswertungs-Notebooks](#auswertungs-notebooks)
7. [Methodik in Kürze](#methodik-in-kürze)
8. [Grenzen der Aussagen](#grenzen-der-aussagen)
9. [Projektstruktur](#projektstruktur)
10. [Dokumentation](#dokumentation)

---

## Worum es geht

Die Qualitätsberichte der Krankenhäuser (G-BA, Berichtsjahr 2023) bestehen aus 84 CSV-Tabellen. Das Projekt beantwortet die Leitfrage:

> Welche Merkmale eines Krankenhaus-Standorts hängen damit zusammen, dass er überdurchschnittlich viele auffällige Qualitätsindikatoren hat?

**Zielgröße.** Pro Standort wird die *Haus-Quote* berechnet: der Anteil auffälliger Qualitätsindikatoren (Bewertung H, A oder U) an allen bewertbaren Indikatoren. Standorte mit mindestens 5 bewertbaren Indikatoren erhalten ein Label: **Label 1 („viele Probleme“)** liegt über dem Median der Haus-Quote (5,7 %), **Label 0 („wenige Probleme“)** darunter oder gleich.

**Merkmale.** Acht Eigenschaften je Standort: Betten, Ärzte pro Bett, Pflegefachkräfte pro Bett, Fortbildungsquote, Trägerart, Bundesland, Stadt/Land, Uniklinik.

**Datenbasis.** 2.310 Standorte, davon 1.416 mit Label (704 Label 1, 712 Label 0).

---

## Ergebnisse auf einen Blick

| Frage | Ergebnis |
|---|---|
| Hängen Größe, Personal, Fortbildung, Stadt/Land mit der Haus-Quote zusammen? | **Nein**, die Zusammenhänge sind praktisch null (Spearman unter 0,04) |
| Trägerart | Öffentliche Häuser etwas öfter in Label 1 (53 % gegen 48 %), statistisch nicht gesichert (p = 0,15) |
| Uniklinik | **Schwaches Signal:** 68 % gegen 49 % in Label 1 (p = 0,0014). Der Effekt bleibt auch nach Herausrechnen des Leistungsprofils |
| Bundesland | **Deutliches Signal:** Anteil Label 1 zwischen 25 % und 67 % (p = 0,0001). Zum Teil durch unterschiedliche Vergabe des Codes H erklärbar |
| Vorhersagemodell (Entscheidungsbaum, Random Forest) | **Kaum besser als Raten:** Kreuzvalidierung Accuracy etwa 51 bis 52 % bei einer Basislinie von 50,3 %, AUC 0,51 bis 0,55 |
| Leistungsprofil (Fachbereich) | Die Bereichs-Quote unterscheidet sich stark (1,7 % bis 12,7 %), auf Hausebene bleibt der Effekt klein (Spearman 0,14 bei Häusern mit mindestens 20 QI) |

Mit den vorhandenen Merkmalen lassen sich Häuser mit vielen und wenigen Auffälligkeiten kaum auseinanderhalten. Ein Risikorechner auf dieser Grundlage wäre nicht belastbar und ist deshalb bewusst nicht Teil der App.

<p align="center">
  <img src="docs/bilder/abb_bundesland.png" alt="Anteil der Häuser mit vielen Problemen je Bundesland" width="640">
</p>

<p align="center">
  <img src="docs/bilder/abb_leistungsbereiche.png" alt="Anteil auffälliger QI je Leistungsbereich" width="640">
</p>

---

## Schnellstart

### Voraussetzungen

- Python 3 (Pipeline getestet mit 3.13, App mit 3.14)
- Pakete aus `requirements.txt`:

  ```
  pip install -r requirements.txt
  ```

  Wichtigste Versionen: pandas 3.1.0, streamlit 1.65.0, plotly 7.1.0, scipy 1.17.1, scikit-learn 1.9.1.

### Rohdaten ablegen

Die Rohdaten sind nicht im Repo (Größe, Datenschutz). Die G-BA-Qualitätsberichte (Berichtsjahr 2023, Qb-R, CSV) müssen mit genau diesen Dateinamen in `data/raw` liegen:

| Datei | Inhalt |
|---|---|
| `QS.Qualitätsindikator.csv` | Qualitätsindikatoren (ca. 1 GB) |
| `SO.csv` | Standorte |
| `QS.Fortbildung.csv` | Fortbildungsnachweise |
| `SO.Personalliste.csv` | Personal je Standort |

### Reihenfolge

1. Pipeline starten, sie erzeugt die Analysetabelle: `python src/philipp/run_pipeline.py`
2. App starten: Doppelklick auf `start_app.bat`
3. Notebooks öffnen: `analyse/philipp/` (die Analysetabelle muss vorhanden sein)

---

## Die Pipeline

Die Pipeline erzeugt aus den Rohdaten eine Analysetabelle mit einer Zeile je Krankenhaus-Standort (`data/processed/analysetabelle.csv`, 2.310 Zeilen, 23 Spalten).

Im Hauptordner des Repos:

```
python src/philipp/run_pipeline.py
```

Das Skript führt die nummerierten Schritte `01_...` bis `06_...` nacheinander aus und bricht beim ersten Fehler ab. Der Lauf dauert wegen der großen QI-Tabelle einige Minuten.

| Skript | Aufgabe | Ausgabe in `data/processed` |
|---|---|---|
| `01_laden_qi.py` | QI-Tabelle auf nötige Spalten kürzen, Duplikate entfernen | `qi_bereinigt.csv` |
| `02_zielgroesse.py` | Haus-Quote auffälliger QI je Standort, Label „über Median“ | `ziel_pro_standort.csv` |
| `03_merkmale_so.py` | Betten, Träger, Uni, Region | `merkmale_so.csv` |
| `04_fortbildung.py` | Fortbildungsquote | `merkmale_fortbildung.csv` |
| `05_personal.py` | Ärzte und Pflegekräfte pro Bett | `merkmale_personal.csv` |
| `06_zusammenfuehren.py` | alles zu einer Tabelle zusammenführen | `analysetabelle.csv` |

**Kontrollwerte** in der Ausgabe von Schritt 6:

- 2.310 Zeilen, 23 Spalten
- 1.416 Standorte mit Label (704 mit 1, 712 mit 0)
- 1.370 davon mit allen 8 Merkmalen (nur `fb_quote_nachweis` fehlt bei 46)

Weichen die Zahlen ab, stimmen die Rohdaten oder die Einstellungen nicht. Die Einstellungen (Auswahl der Bewertungscodes, Mindestanzahl, Schwelle) stehen oben in `src/philipp/02_zielgroesse.py` und sind im Entscheidungslog begründet.

---

## Die Streamlit-App

Die App macht die Analysetabelle interaktiv erkundbar: Häuser filtern, Merkmale vergleichen, ähnliche Häuser finden.

**Starten:** Doppelklick auf `start_app.bat` im Hauptordner. Der Browser öffnet sich von selbst, zum Beenden das Fenster schließen. Alternativ in der Konsole:

```
python -m streamlit run app/app.py
```

Voraussetzung ist die erzeugte `data/processed/analysetabelle.csv`. Fehlt sie, zeigt die App einen Hinweis, zuerst die Pipeline zu starten.

| Seite | Inhalt |
|---|---|
| **Start** | Leitfrage, Datengrundlage, Hinweise zum Lesen der App |
| **Übersicht** | Karte aller Standorte, Verteilung der Haus-Quote, Anteil „viele Probleme“ je Bundesland |
| **Vergleiche** | Ein Merkmal wählen und Häuser mit vielen und wenigen Problemen gegenüberstellen (Boxplot, Streudiagramm, Gruppenvergleich) |
| **Ähnliche Häuser** | Ein Haus wählen und vergleichbare Häuser nach Größe und Personal finden, auf Wunsch mit gleicher Region, Trägerart oder gleichem Uni-Status |

**Bedienung:**

- Die **Filter in der Seitenleiste** (belastbare Häuser, Bundesland, Träger, Stadt/Land, Uniklinik) gelten für alle Seiten.
- Der Schalter **Dunkelmodus** oben rechts wechselt das Design, die Auswahl gilt für alle Seiten.
- Namen und Orte der Häuser erscheinen nur, wenn `data/raw/SO.csv` lokal vorhanden ist. Sonst zeigt die App Kreis und Standort-ID.

**Aufbau:**

| Ordner | Inhalt |
|---|---|
| `app/app.py` | Einstieg, Navigation, Filter, Theme-Schalter |
| `app/seiten/` | die vier Seiten |
| `app/hilfen/` | Daten laden, Filter, Farben, Zahlenformate, Merkmalsbeschreibungen, Theme |
| `.streamlit/config.toml` | Projektfarben für hellen und dunklen Modus |

Die App vergleicht und bewertet kein einzelnes Haus. Ein Unterschied zwischen den Gruppen heißt nicht, dass das Merkmal die Ursache ist.

---

## Auswertungs-Notebooks

Die Notebooks liegen in `analyse/philipp/` und bauen aufeinander auf. Die Ergebnisse stehen in den Befunden unter `reports/`.

| Notebook | Inhalt | Befund |
|---|---|---|
| `01_deskriptive_analyse.ipynb` | Zehn Abbildungen zu den Merkmalen, Signifikanztests, Prüfungen zu Uniklinik und Bundesland (Code H) | `reports/befund.md` |
| `02_entscheidungsbaum.ipynb` | Entscheidungsbaum und Random Forest, Kennzahlen, Schwelle, Kreuzvalidierung | `reports/befund_modell.md` |
| `03_fachbereich.ipynb` | Quote je Leistungsbereich, erwartete Haus-Quote, Abweichung vom Erwarteten | `reports/befund_fachbereich.md` |
| `04_fachbereich_modell.ipynb` | Modell mit Fachprofil-Merkmalen, korrigierte Kreuzvalidierung, Kontrolle auf Datenleck | `reports/befund_fachbereich.md` |

Die Abbildungen 01 bis 11 liegen als interaktive Plotly-Dateien in `reports/abbildungen/` und lassen sich im Browser öffnen.

---

## Methodik in Kürze

- **Bewertbar** sind alle QI-Ergebnisse mit Bewertung außer dem Code N („Bewertung nicht vorgesehen“). R, D und S bleiben im Nenner.
- **Auffällig** sind die Codes H, A und U (rechnerisch außerhalb des Referenzbereichs).
- **Mindestanzahl:** Standorte mit weniger als 5 bewertbaren QI bleiben in der Tabelle, bekommen aber kein Label.
- **Label:** 1, wenn die Haus-Quote **größer** als der Median (0,0571) ist, sonst 0.
- **Statistik:** Spearman-Korrelation und Chi-Quadrat-Test (SciPy), bei mehreren Tests mit strengerer Schwelle (Bonferroni).
- **Modelle:** Entscheidungsbaum (Tiefe 3) und Random Forest. Bewertet mit der Aufteilung des Teams (295 Testhäuser) und mit 5-facher Kreuzvalidierung über alle 1.416 Häuser, jeweils gegen die Basislinie „immer Label 0“.
- **Datenleck:** Die erste Auswertung mit der erwarteten Haus-Quote war fehlerhaft (leave-one-out). Sie wurde verworfen, im Modell wird die Vergleichsquote nur noch aus den Trainingshäusern berechnet. Details in `reports/befund_fachbereich.md`.

---

## Grenzen der Aussagen

- **Nur ein Teil der Häuser:** Standorte mit genug bewertbaren QI sind deutlich größer (Betten-Median 230 gegen 36 bei allen). Die Ergebnisse gelten für mittlere und große Häuser.
- **Auffällig heißt nicht schlecht.** Ein Code sagt, dass nachgefragt wurde, nicht dass die Versorgung mangelhaft ist.
- **Code H** wird nur in 6 von 16 Bundesländern vergeben. Ein Teil der Länderunterschiede kann daher aus der Vergabepraxis stammen und nicht aus der Qualität.
- **Relative Referenzbereiche:** Bei 90 von 190 Indikatoren ist der Referenzbereich ein Perzentil. „Auffällig“ heißt dort „am schlechtesten Ende der Verteilung“.
- **Ein Zusammenhang ist keine Ursache.**
- **Das Label teilt am Median** mitten in der dichtesten Stelle der Verteilung und enthält dadurch viel Zufall.

---

## Projektstruktur

```
qualitaets-muster-finder/
├── .streamlit/            Design der App (config.toml)
├── analyse/philipp/       Auswertungs-Notebooks 01 bis 04
├── app/                   Streamlit-App (app.py, seiten/, hilfen/)
├── data/
│   ├── raw/               Rohdaten (nicht im Repo, lokal ablegen)
│   └── processed/         erzeugte Tabellen (nicht im Repo)
├── docs/                  Datenverzeichnis, Entscheidungslog, Bilder
├── exploration_notebook/  explorative Notebooks
├── reports/               Befunde und Abbildungen
├── src/philipp/           Pipeline-Skripte (01 bis 06, run_pipeline.py)
├── analysetabelle.html    Analysetabelle zum Ansehen im Browser
├── requirements.txt
└── start_app.bat          startet die App per Doppelklick
```

---

## Dokumentation

- **Entscheidungslog:** [`docs/Entscheidungslog.md`](docs/Entscheidungslog.md). Alle Festlegungen mit Begründung, Zahlen und Alternativen.
- **Datenverzeichnis:** [`docs/Datenverzeichnis.md`](docs/Datenverzeichnis.md). Bedeutung der Tabellen und Spalten.
- **Befunde:** [`reports/befund.md`](reports/befund.md), [`reports/befund_modell.md`](reports/befund_modell.md), [`reports/befund_fachbereich.md`](reports/befund_fachbereich.md).

### Analysetabelle ansehen

[📊 Analysetabelle im Browser öffnen](https://claude.ai/artifact/LiaX1KA9txvuZs4E1sAMq7)
