"""
06_zusammenfuehren.py
Schritt 6 der Pipeline: Ziel und Merkmale zu einer Analysetabelle zusammenführen.

Eingabe : data/processed/merkmale_so.csv            (2.310 Standorte, Basis)
          data/processed/ziel_pro_standort.csv      (1.821 Standorte mit bewertbaren QI)
          data/processed/merkmale_fortbildung.csv   (2.310)
          data/processed/merkmale_personal.csv      (2.310)
Ausgabe : data/processed/analysetabelle.csv         (eine Zeile je Standort, 2.310 Zeilen)

Die Tabelle enthält alle 2.310 Standorte. Es wird nichts ausgeschlossen. Wer ein Label hat,
steht in `ziel_belastbar` / `ueber_median` (1.416 Standorte). Gefiltert wird erst in der Analyse.
"""
from pathlib import Path
import pandas as pd

PROC = Path("data/processed")
AUSGABE = PROC / "analysetabelle.csv"
SCHLUESSEL = "SO.QBID"


def lade(name):
    """Eine Zwischentabelle laden. Die Standort-ID bleibt Text, sonst passen die Schlüssel nicht zusammen."""
    t = pd.read_csv(PROC / name, dtype={SCHLUESSEL: str})
    assert t[SCHLUESSEL].is_unique, f"{name}: {SCHLUESSEL} nicht eindeutig"
    print(f"{name}: {t.shape}")
    return t


so = lade("merkmale_so.csv")                  # erwartet (2310, 10)
ziel = lade("ziel_pro_standort.csv")          # erwartet (1821, 8)
fort = lade("merkmale_fortbildung.csv")       # erwartet (2310, 3)
pers = lade("merkmale_personal.csv")          # erwartet (2310, 6)

# 1) Left-Join auf SO: jeder Standort bleibt erhalten, auch ohne Ziel.
#    `betten` steckt in SO und in der Personal-Tabelle, es wird nur einmal übernommen (beide Werte sind identisch).
assert (so.set_index(SCHLUESSEL)["betten"] == pers.set_index(SCHLUESSEL)["betten"]).all(), "betten unterscheidet sich"
a = (so
     .merge(ziel, on=SCHLUESSEL, how="left", validate="1:1")
     .merge(fort, on=SCHLUESSEL, how="left", validate="1:1")
     .merge(pers.drop(columns="betten"), on=SCHLUESSEL, how="left", validate="1:1"))

# 2) Kontrolle: Der Join darf keine Zeilen verdoppeln oder verlieren.
assert len(a) == 2310, f"Zeilenzahl {len(a)} statt 2310"
assert a[SCHLUESSEL].is_unique

# 3) Träger fehlt (30 Standorte): als eigene Kategorie "unbekannt" führen, nicht löschen (E18).
a["traeger_art"] = a["traeger_art"].fillna("unbekannt")

# 4) Kontrollausgabe
print("\nAnalysetabelle:", a.shape)                                              # erwartet (2310, 23)
print("Träger unbekannt:", int((a["traeger_art"] == "unbekannt").sum()))          # erwartet 30
print("Standorte mit Label:", int(a["ueber_median"].notna().sum()))               # erwartet 1.416
print("Label 1 / 0:", int((a["ueber_median"] == 1).sum()), "/", int((a["ueber_median"] == 0).sum()))  # erwartet 704 / 712

merkmale = ["betten", "aerzte_pro_bett", "pflege_pro_bett", "traeger_art", "bundesland",
            "stadt_land", "uni", "fb_quote_nachweis"]
bel = a[a["ueber_median"].notna()]
print("Mit Label und allen 8 Merkmalen:", int(bel[merkmale].notna().all(axis=1).sum()))  # erwartet 1.370 (1.416 minus 46 ohne Fortbildungsquote)
print("Fehlende Merkmale unter den Standorten mit Label:")
print(bel[merkmale].isna().sum().to_string())                                       # erwartet nur fb_quote_nachweis: 46

a.to_csv(AUSGABE, index=False)
print("\ngespeichert:", AUSGABE, a.shape)