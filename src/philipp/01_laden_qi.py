"""
01_laden_qi.py
Schritt 1 der Pipeline: QI-Tabelle (Qualitätsindikatoren) laden und säubern.

Eingabe : data/raw/QS.Qualitätsindikator.csv  (Rohdatei, ca. 1 GB, 29 Spalten)
Ausgabe : data/processed/qi_bereinigt.csv  (eine Zeile je Standort und Indikator)
"""
import sys
from pathlib import Path
import pandas as pd

# Pfad zur Rohdatei: als Argument übergeben oder hier anpassen.
# Rohdaten liegen nur lokal in data/raw und sind per .gitignore vom Repo ausgeschlossen.
QI_DATEI = Path(sys.argv[1] if len(sys.argv) > 1 else "data/raw/QS.Qualitätsindikator.csv")
AUSGABE = Path("data/processed/qi_bereinigt.csv")

# Nur die Spalten laden, die wir für Ziel und Auswertung brauchen.
# Die Rohdatei hat 29 Spalten, darunter sehr lange Textspalten (z. B. FachlicherHinweisIQTIG,
# Kommentare), die in jeder Zeile wiederholt werden und den Großteil der 1 GB ausmachen.
SPALTEN = [
    "SO.QBID",                       # Schlüssel zum Standort (Verbindung zu SO)
    "QSErgBewStrukDialog",           # Bewertung nach Strukturiertem Dialog (A/R/U/H/N/D/S + Zahl)
    "QSQI.AEKey",                    # Schlüssel der Auswertungseinheit (ein Wert je Standort)
    "QSQI.Leistungsbereich",         # Fachgebiet des Indikators
    "QSQI.Indikator",                # Text mit 5-stelliger Indikator-ID am Anfang
    "QSQI.ArtDesWertes",             # QI = echter Qualitätsindikator, sonst Kennzahl
    "QSQI.Ergebnis",                 # Ergebniswert des Hauses
    "QSQI.Referenzbereich",          # Bereich, ab dem ein Ergebnis als auffällig gilt
    "QSQI.Referenzwert",             # Zahlenwert zum Referenzbereich
    "QSQI.Bundesdurchschnitt",       # Vergleichswert bundesweit
    "QSQI.FallzahlGrundgesamtheit",  # Fälle, auf die sich das Ergebnis bezieht
]

# 1) Laden. dtype=str liest alles als Text, damit nichts unbemerkt falsch umgewandelt wird
#    (z. B. Dezimalkomma). Zahlen wandeln wir später gezielt um.
roh = pd.read_csv(QI_DATEI, usecols=SPALTEN, dtype=str)
print("Rohdaten:", roh.shape)  # erwartet: 417.799 Zeilen

# 2) Duplikate entfernen. In der Rohdatei kommen identische Zeilen mehrfach vor.
#    Ohne diesen Schritt würde jeder Indikator mehrfach gezählt und die Zielgröße verfälscht.
qi = roh.drop_duplicates()
print("nach drop_duplicates:", qi.shape)  # erwartet: 164.023 Zeilen

# 3) Nur echte Qualitätsindikatoren behalten. Die übrigen Zeilen (TKez, EKez, KKez, TKEZ)
#    sind Kennzahlen ohne Bewertung und gehören nicht zur Auffälligkeit.
qi = qi[qi["QSQI.ArtDesWertes"] == "QI"]
print("nur echte QI (keine Kennzahlen):", qi.shape)  # erwartet: 108.820 Zeilen

# 4) Nur Zeilen mit Bewertung. Bei den echten QI ist die Bewertung vollständig,
#    der Schritt ist hier eine Absicherung und ändert die Zeilenzahl nicht.
qi = qi[qi["QSErgBewStrukDialog"].notna()]
print("mit Bewertung:", qi.shape, "| Standorte:", qi["SO.QBID"].nunique())  # erwartet: 1.824

# 5) Überblick über die Bewertungscodes, als Grundlage für die Zielgröße:
#    A = auffällig nach Dialog, R = im Referenzbereich, U = unauffällig nach Dialog,
#    H = nur rechnerisch auffällig (Hinweis), N = Bewertung nicht vorgesehen,
#    D = nicht bewertbar wegen Dokumentation, S = sonstiges.
#    Hinweis: A71, A72, U61-U63, D80, D81 und S92 fehlen in der Lookup-Tabelle
#    BewertungStrukDialog, die Bedeutung ergibt sich aus dem Buchstaben.
print("\nBewertungscodes:")
print(qi["QSErgBewStrukDialog"].value_counts().to_string())

# 6) Ergebnis speichern, damit Schritt 2 darauf aufbaut (data/processed ist nicht im Repo).
AUSGABE.parent.mkdir(parents=True, exist_ok=True)
qi.to_csv(AUSGABE, index=False)
print("\ngespeichert:", AUSGABE)