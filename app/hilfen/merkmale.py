# Die acht Merkmale der Analyse (Datenverzeichnis, Abschnitt Analysetabelle)

# Zahlen-Merkmale: Spalte -> Anzeigename
ZAHLEN = {
    "betten": "Betten",
    "aerzte_pro_bett": "Ärzte pro Bett",
    "pflege_pro_bett": "Pflegekräfte pro Bett",
    "fb_quote_nachweis": "Fortbildungsquote",
}

# Gruppen-Merkmale: Spalte -> Anzeigename
GRUPPEN = {
    "uni": "Uni-Klinik",
    "traeger_art": "Trägerart",
    "stadt_land": "Stadt / Land",
    "bundesland": "Bundesland",
}

# Uni als Text statt 0/1
UNI_TEXT = {
    1: "Uni-Klinik",
    0: "keine Uni-Klinik",
}

# Kurze Erklärung je Merkmal
ERKLAERUNG = {
    "betten": "Anzahl Betten des Standorts.",
    "aerzte_pro_bett": "Angestellte Ärzte (Vollkräfte, ohne Belegärzte) geteilt durch Betten.",
    "pflege_pro_bett": "Pflegefachkräfte (Vollkräfte) geteilt durch Betten.",
    "fb_quote_nachweis": "Anteil der Fortbildungsnachweise, die erbracht wurden. Leer, wenn niemand nachweispflichtig war.",
    "uni": "Ist der Standort eine Uni-Klinik?",
    "traeger_art": "Öffentlich, freigemeinnützig oder privat.",
    "stadt_land": "Kreisfreie Stadt / Stadtkreis = Stadt, Landkreis / Kreis = Land.",
    "bundesland": "Bundesland des Standorts.",
}
