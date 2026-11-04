"""
run_pipeline.py
Startet die komplette Pipeline: alle nummerierten Schritte 01, 02, ... nacheinander.

Aufruf (aus dem Hauptordner des Repos, dort wo auch README.md und data/ liegen):
    python src/philipp/run_pipeline.py

Voraussetzung: Die Rohdateien liegen in data/raw (siehe README). Das Ergebnis ist
data/processed/analysetabelle.csv. Bricht ein Schritt ab, stoppt die Pipeline sofort,
damit kein späterer Schritt mit unvollständigen Zwischenergebnissen weiterläuft.
"""
import subprocess
import sys
import time
from pathlib import Path

SKRIPT_ORDNER = Path(__file__).resolve().parent
REPO = SKRIPT_ORDNER.parents[1]  # Hauptordner (src/philipp -> src -> Repo)

# Die Schritte sind die Dateien, die mit zwei Ziffern und Unterstrich beginnen (01_..., 02_...).
# Die Reihenfolge ergibt sich aus der Nummer.
schritte = sorted(SKRIPT_ORDNER.glob("[0-9][0-9]_*.py"))
if not schritte:
    sys.exit(f"Keine Schritte (01_*.py ...) in {SKRIPT_ORDNER} gefunden")

# Die Skripte nutzen Pfade wie data/raw/..., die vom Hauptordner aus gelten.
# Deshalb laufen alle Schritte mit dem Hauptordner als Arbeitsverzeichnis.
if not (REPO / "data" / "raw").is_dir():
    sys.exit(f"Ordner data/raw nicht gefunden in {REPO}. Rohdaten ablegen (siehe README).")

start = time.time()
for nr, skript in enumerate(schritte, 1):
    print(f"\n=== Schritt {nr}/{len(schritte)}: {skript.name} ===", flush=True)
    t0 = time.time()
    ergebnis = subprocess.run([sys.executable, str(skript)], cwd=REPO)
    if ergebnis.returncode != 0:
        sys.exit(f"\nABBRUCH: {skript.name} ist fehlgeschlagen (Code {ergebnis.returncode}).")
    print(f"--- fertig in {time.time() - t0:.0f} s", flush=True)

print(f"\nPipeline fertig in {time.time() - start:.0f} s: data/processed/analysetabelle.csv")