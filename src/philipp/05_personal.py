"""
05_personal.py
Schritt 5 der Pipeline: Ärzte und Pflegekräfte pro Bett aus SO.Personalliste und SO berechnen.

Eingabe : data/raw/SO.Personalliste.csv  (78.637 Zeilen, Long-Format: eine Zeile je Standort und Personalart)
          data/raw/SO.csv                (für die Bettenzahl)
Ausgabe : data/processed/merkmale_personal.csv  (eine Zeile je Standort, 2.310 Zeilen)

Aus der Personalliste werden nur drei Spalten gelesen (Personalart, Anzahl, Standort-ID).
Namen von Personen werden nicht geladen.
"""
import sys
from pathlib import Path
import pandas as pd

PERSONAL_DATEI = Path(sys.argv[1] if len(sys.argv) > 1 else "data/raw/SO.Personalliste.csv")
SO_DATEI = Path(sys.argv[2] if len(sys.argv) > 2 else "data/raw/SO.csv")
AUSGABE = Path("data/processed/merkmale_personal.csv")

# Ärzte: nur angestellte Ärzte (Vollkräfte). Belegärzte werden nicht addiert, sie sind Köpfe
# (alle Werte ganzzahlig) und damit eine andere Einheit als die Vollkräfte (E16).
AERZTE_TYP = "Ärzte ohne Belegärzte"

# Pflege: nur Pflegefachkräfte (E17). Alle fünf Titel müssen in die Summe, weil Häuser je nach Meldung
# den alten Titel oder "Pflegefachpersonen" nutzen. Die Zeilen "(ohne FA-Zuordnung)" sind Teilmengen
# der Hauptzeilen und werden nie addiert. Helfer und Assistenz zählen nicht mit.
PFLEGE_TYPEN = [
    "Gesundheits- und Krankenpfleger/in",
    "Gesundheits- und Kinderkrankenpfleger/in",
    "Altenpfleger/in",
    "Pflegefachpersonen",
    "Pflegefachpersonen BSc",
]

# 1) Personalliste laden. usecols sortiert nach Dateireihenfolge, deshalb Spalten über ihren Namen
#    ansprechen und nicht per Position umbenennen.
p = pd.read_csv(
    PERSONAL_DATEI, dtype=str, encoding="utf-8-sig",
    usecols=["SO.QBID", "SO.Personal.Type", "SO.Personal.Anzahl"],
)
p = p.rename(columns={"SO.Personal.Type": "type", "SO.Personal.Anzahl": "anzahl"})
print("Personalliste geladen:", p.shape)  # erwartet: (78637, 3)

# 2) Anzahl als Zahl (Dezimalkomma). Die Werte sind Vollkräfte, bei Belegärzten Köpfe.
p["anzahl"] = p["anzahl"].str.replace(",", ".").astype(float)

# 3) Schlüssel prüfen: je Standort und Personalart genau eine Zeile, sonst würde die Summe doppelt zählen.
assert not p.duplicated(["SO.QBID", "type"]).any(), "Standort und Personalart nicht eindeutig"

# 4) Betten aus SO laden, eine Zeile je Standort.
so = pd.read_csv(SO_DATEI, dtype=str, encoding="utf-8-sig", usecols=["SO.QBID", "SO.Betten"])
assert so["SO.QBID"].is_unique, "SO.QBID nicht eindeutig"
so["betten"] = pd.to_numeric(so["SO.Betten"])
print("SO geladen:", so.shape)  # erwartet: (2310, 3)

# 5) Ärzte und Pflege je Standort. Fehlt für ein Haus die Zeile einer Art, zählt das als 0 Personen.
aerzte = p[p["type"] == AERZTE_TYP].set_index("SO.QBID")["anzahl"]
pflege = p[p["type"].isin(PFLEGE_TYPEN)].groupby("SO.QBID")["anzahl"].sum()

out = so[["SO.QBID", "betten"]].copy()
out["aerzte_vk"] = out["SO.QBID"].map(aerzte).fillna(0)
out["pflege_vk"] = out["SO.QBID"].map(pflege).fillna(0)

# 6) Pro Bett. Betten = 0 ergibt "nicht definiert" (leer), nicht unendlich (E14).
out["aerzte_pro_bett"] = out["aerzte_vk"] / out["betten"].where(out["betten"] > 0)
out["pflege_pro_bett"] = out["pflege_vk"] / out["betten"].where(out["betten"] > 0)

# 7) Kontrollausgabe
print("\nÄrzte-Zeile je Standort:", int(out["SO.QBID"].map(aerzte).notna().sum()))   # erwartet 2310
print("Betten = 0 (Quoten leer):", int((out["betten"] == 0).sum()))                  # erwartet 97
for c in ["aerzte_pro_bett", "pflege_pro_bett"]:
    s = out[c]
    print(f"{c}: definiert {int(s.notna().sum())} | Median {s.median():.3f} | Mittel {s.mean():.3f} | Max {s.max():.2f}")
# erwartet: aerzte 2.213 / 0,250 / 0,266 / 1,71 ; pflege 2.213 / 0,682 / 0,663 / 3,50

# 8) Speichern. Betten und Vollkräfte bleiben als Rohwerte zur Kontrolle in der Datei.
AUSGABE.parent.mkdir(parents=True, exist_ok=True)
out.to_csv(AUSGABE, index=False)
print("\ngespeichert:", AUSGABE, out.shape)  # erwartet (2310, 6)