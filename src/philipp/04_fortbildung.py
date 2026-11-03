"""
04_fortbildung.py
Schritt 4 der Pipeline: Fortbildungs-Feature aus QS.Fortbildung berechnen.

Eingabe : data/raw/QS.Fortbildung.csv  (2.310 Standorte, eine Zeile je Standort)
Ausgabe : data/processed/merkmale_fortbildung.csv  (eine Zeile je Standort)
"""
import sys
from pathlib import Path
import pandas as pd

FB_DATEI = Path(sys.argv[1] if len(sys.argv) > 1 else "data/raw/QS.Fortbildung.csv")
AUSGABE = Path("data/processed/merkmale_fortbildung.csv")

# 1) Laden. Alles als Text, dann gezielt in Zahlen umwandeln.
fb = pd.read_csv(FB_DATEI, dtype=str, encoding="utf-8-sig")
print("QS.Fortbildung geladen:", fb.shape)  # erwartet: 2.310 Zeilen, 4 Spalten

# 2) Schlüssel prüfen: jede SO.QBID nur einmal, sonst würde der spätere Merge Zeilen verdoppeln.
assert fb["SO.QBID"].is_unique, "SO.QBID ist nicht eindeutig"

# 3) Spalten in Zahlen umwandeln. Die drei Spalten sind Personenzahlen:
#    pflichtige         = Personen, die der Fortbildungspflicht unterliegen
#    nachweispflichtige = davon diejenigen, deren Nachweis fällig ist
#    erbracht           = davon diejenigen, die den Nachweis erbracht haben
#    (Bedeutung aus Spaltennamen und G-BA-Regelung FKH-R abgeleitet, Staffelung unten geprüft.)
pflichtige = pd.to_numeric(fb["QS.Fortbildungspflichtige"])
nachweispflichtige = pd.to_numeric(fb["QS.Nachweispflichtige"])
erbracht = pd.to_numeric(fb["QS.Fortbildungsnachweis_Erbracht_Habende"])

# 4) Plausibilität: Die Zahlen müssen ineinander enthalten sein
#    (erbracht <= nachweispflichtige <= pflichtige). Sonst wäre eine Quote nicht sinnvoll.
assert (erbracht <= nachweispflichtige).all()
assert (nachweispflichtige <= pflichtige).all()

# 5) Feature (Entscheidung E15): Quote = erbracht / nachweispflichtige.
#    Teilen durch 0 ergibt "nicht definiert" (leer), NICHT 0 %.
#    Dazu ein Flag, damit Häuser ohne fälligen Nachweis (leere Quote) nicht verloren gehen.
out = pd.DataFrame({"SO.QBID": fb["SO.QBID"]})
out["fb_quote_nachweis"] = erbracht / nachweispflichtige.where(nachweispflichtige > 0)
out["fb_nachweis_faellig"] = (nachweispflichtige > 0).astype(int)

# 6) Kontrollausgabe
s = out["fb_quote_nachweis"]
print("\nNachweispflichtige = 0 (Quote leer):", int(s.isna().sum()))   # erwartet 185
print(f"fb_quote_nachweis: definiert {int(s.notna().sum())} | Median {s.median():.3f} | Mittel {s.mean():.3f} | genau 1,0: {int((s == 1).sum())}")
# erwartet: 2.125 / 1,000 / 0,893 / 1.291

AUSGABE.parent.mkdir(parents=True, exist_ok=True)
out.to_csv(AUSGABE, index=False)
print("\ngespeichert:", AUSGABE, out.shape)  # erwartet (2310, 3)