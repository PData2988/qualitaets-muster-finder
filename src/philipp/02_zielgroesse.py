"""
02_zielgroesse.py
Schritt 2 der Pipeline: Zielgröße je Standort berechnen.

Eingabe : data/processed/qi_bereinigt.csv  (aus 01_laden_qi.py)
Ausgabe : data/processed/ziel_pro_standort.csv  (eine Zeile je Standort mit QI-Daten)
"""
from pathlib import Path
import pandas as pd

# ---------------------------------------------------------------------------
# EINSTELLUNGEN (Teamentscheidungen, im Entscheidungslog begründen)
# ---------------------------------------------------------------------------
# Welche Bewertungscodes zählen als "auffällig"? Entscheidung: H + A + U, weil alle drei
# aus einem Ergebnis außerhalb des Referenzbereichs stammen (rechnerische Auffälligkeit).
# H = nur Hinweis, A = im Dialog bestätigt, U = im Dialog entlastet.
AUFFAELLIG_CODES = ["H", "A", "U"]

# Mindestanzahl bewertbarer QI je Haus. Darunter ist die Quote zu unsicher
# (bei 2 QI kann sie nur 0 %, 50 % oder 100 % sein). Häuser darunter bleiben
# in der Tabelle, werden aber als nicht belastbar markiert.
MIN_QI = 5

# Label "auffällig": Quote strikt GRÖSSER als der Median (nicht gleich). "Über dem Median"
# heißt streng größer, Häuser genau auf dem Median gelten als nicht auffällig.
# ---------------------------------------------------------------------------

EINGABE = Path("data/processed/qi_bereinigt.csv")
AUSGABE = Path("data/processed/ziel_pro_standort.csv")

qi = pd.read_csv(EINGABE, dtype=str)

# 1) Bewertungsgruppe = erster Buchstabe des Codes (A, H, U, R, N, D, S).
qi["gruppe"] = qi["QSErgBewStrukDialog"].str[0]

# 2) Nenner: alle bewertbaren QI. N-Codes ("Bewertung nicht vorgesehen") zählen nicht mit,
#    weil für sie keine Auffälligkeit festgestellt werden kann. R, D und S bleiben im Nenner.
bewertbar = qi[qi["gruppe"] != "N"].copy()
print("bewertbare QI-Zeilen:", len(bewertbar), "| Standorte:", bewertbar["SO.QBID"].nunique())  # erwartet 77.537 / 1.821

# 3) Zähler: auffällige QI laut Einstellung (H + A + U).
bewertbar["auffaellig"] = bewertbar["gruppe"].isin(AUFFAELLIG_CODES)
#    Zusätzlich nur die im Dialog bestätigten Fälle (A) für einen späteren Vergleich.
bewertbar["bestaetigt_A"] = bewertbar["gruppe"] == "A"

# 4) Je Standort zusammenfassen: Anzahl bewertbarer QI, Anzahl auffälliger, Quote.
ziel = (bewertbar.groupby("SO.QBID")
        .agg(n_bewertbar=("gruppe", "size"),
             n_auffaellig=("auffaellig", "sum"),
             n_bestaetigt_A=("bestaetigt_A", "sum"))
        .reset_index())
ziel["quote_auffaellig"] = ziel["n_auffaellig"] / ziel["n_bewertbar"]
ziel["quote_A"] = ziel["n_bestaetigt_A"] / ziel["n_bewertbar"]

# 5) Belastbarkeit: nur Häuser mit genug bewertbaren QI haben eine aussagekräftige Quote.
ziel["ziel_belastbar"] = ziel["n_bewertbar"] >= MIN_QI

# 6) Median nur über die belastbaren Häuser, dann Label "über dem Median".
#    Nicht belastbare Häuser bekommen kein Label (leerer Wert), damit sie nicht
#    unbemerkt in Analyse und Modell landen.
median = ziel.loc[ziel["ziel_belastbar"], "quote_auffaellig"].median()
ziel["ueber_median"] = pd.array([pd.NA] * len(ziel), dtype="Int64")
ziel.loc[ziel["ziel_belastbar"], "ueber_median"] = (
    ziel.loc[ziel["ziel_belastbar"], "quote_auffaellig"] > median).astype("Int64")

# 7) Kontrollausgabe: Die Werte müssen mit den Erwartungen übereinstimmen.
print("\nStandorte mit QI-Daten:", len(ziel))                         # erwartet 1.821
print("davon belastbar (>= %d QI):" % MIN_QI, int(ziel["ziel_belastbar"].sum()))  # erwartet 1.416
print("Median der Quote (belastbar):", round(median, 4))              # erwartet 0,0571
print("Label 'über Median' = 1:", int((ziel["ueber_median"] == 1).sum()), "| = 0:", int((ziel["ueber_median"] == 0).sum()))  # erwartet 704 / 712
assert ziel["SO.QBID"].is_unique, "Pro Standort darf es nur eine Zeile geben"

AUSGABE.parent.mkdir(parents=True, exist_ok=True)
ziel.to_csv(AUSGABE, index=False)
print("\ngespeichert:", AUSGABE)