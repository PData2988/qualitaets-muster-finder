"""
03_merkmale_so.py
Schritt 3 der Pipeline: Merkmale aus der Stammtabelle SO aufbereiten.

Eingabe : data/raw/SO.csv  (2.310 Standorte, 49 Spalten, eine Zeile je Standort)
Ausgabe : data/processed/merkmale_so.csv  (eine Zeile je Standort, nur die gewählten Merkmale)
"""
import sys
from pathlib import Path
import pandas as pd

SO_DATEI = Path(sys.argv[1] if len(sys.argv) > 1 else "data/raw/SO.csv")
AUSGABE = Path("data/processed/merkmale_so.csv")

# 1) Laden. Nur die Spalten, die wir brauchen (SO hat 49, darunter Namen und Adressen,
#    die für die Analyse nicht nötig sind). Alles als Text, Umwandlung folgt gezielt.
SPALTEN = ["SO.QBID", "SO.Betten", "KH.Träger.Art", "SO.Uni", "SO.Bundesland",
           "SO.Kreis", "SO.Latitude", "SO.Longitude"]
so = pd.read_csv(SO_DATEI, usecols=SPALTEN, dtype=str, encoding="utf-8-sig")
print("SO geladen:", so.shape)  # erwartet: 2.310 Zeilen, 8 Spalten

# 2) Schlüssel prüfen. Jede Zeile muss ein eigener Standort sein, sonst würde der
#    spätere Merge Zeilen verdoppeln.
assert so["SO.QBID"].is_unique, "SO.QBID ist nicht eindeutig"

# 3) Zahlen umwandeln: Betten sind ganze Zahlen, Uni ist 0/1.
out = pd.DataFrame({"SO.QBID": so["SO.QBID"]})
out["betten"] = so["SO.Betten"].astype(int)
out["uni"] = so["SO.Uni"].astype(int)

# 4) Betten = 0 NICHT stillschweigend ändern oder löschen. Wir markieren sie, damit
#    spätere Berechnungen "pro Bett" diese Standorte gezielt behandeln können.
#    (Offene Entscheidung im Entscheidungslog: ausschließen oder getrennt behandeln.)
out["betten_gueltig"] = out["betten"] > 0

# 5) Träger: Fehlende Angaben bleiben leer und werden nicht erfunden.
#    Erlaubte Werte: öffentlich, freigemeinnützig, privat. "Kirchlich" steckt in freigemeinnützig.
out["traeger_art"] = so["KH.Träger.Art"]

# 6) Region: Bundesland übernehmen und aus dem Kreis Stadt/Land ableiten.
out["bundesland"] = so["SO.Bundesland"]
out["kreis"] = so["SO.Kreis"]

#    SO.Kreis enthält einen Zusatz in Klammern ("Kiel (Kreisfreie Stadt)", "Ostholstein (Kreis)").
#    Bei Doppelklammern wie "Halle (Saale) (Kreisfreie Stadt)" zählt nur die LETZTE Klammer.
zusatz = so["SO.Kreis"].str.extract(r"\(([^()]*)\)\s*$")[0]

#    Kreisfreie Stadt und Stadtkreis gelten als Stadt, Landkreis und Kreis als Land.
out["stadt_land"] = zusatz.map({"Kreisfreie Stadt": "Stadt", "Stadtkreis": "Stadt",
                                "Landkreis": "Land", "Kreis": "Land"})
assert out["stadt_land"].notna().all(), "Kreis-Zusatz nicht erkannt: " + str(zusatz[out["stadt_land"].isna()].unique())

# 7) Koordinaten: Die Rohdaten haben Dezimalkomma ("54,523578"). Erst Komma durch Punkt
#    ersetzen, dann in Zahlen umwandeln. Gebraucht werden sie für die Deutschlandkarte im Dashboard.
out["latitude"] = pd.to_numeric(so["SO.Latitude"].str.replace(",", ".", regex=False))
out["longitude"] = pd.to_numeric(so["SO.Longitude"].str.replace(",", ".", regex=False))

# 8) Kontrollausgabe: Abgleich mit den erwarteten Werten.
print("\nBetten = 0:", int((~out["betten_gueltig"]).sum()))                       # erwartet 97
print("Träger fehlt:", int(out["traeger_art"].isna().sum()))                      # erwartet 30
print("Träger-Verteilung:", out["traeger_art"].value_counts().to_dict())          # 863 / 767 / 650
print("Uni:", out["uni"].value_counts().to_dict())                                # 2.199 Nein, 111 Ja
print("Stadt/Land:", out["stadt_land"].value_counts().to_dict())
print("Bundesländer:", out["bundesland"].nunique())                               # erwartet 16
print("Koordinaten in Deutschland:", int((out["latitude"].between(47, 55.1) & out["longitude"].between(5.5, 15.5)).sum()), "von", len(out))

AUSGABE.parent.mkdir(parents=True, exist_ok=True)
out.to_csv(AUSGABE, index=False)
print("\ngespeichert:", AUSGABE, out.shape)