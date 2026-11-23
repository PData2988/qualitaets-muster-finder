import streamlit as st

from hilfen.daten import lade_analysetabelle
from hilfen.filter import zeige_filter
from hilfen.theme import zeige_theme_schalter


# Grundeinstellungen
st.set_page_config(
    page_title="Qualitäts-Muster-Finder",
    page_icon="🏥",
    layout="wide",
)


# Seiten festlegen – Pfade relativ zu app.py
start = st.Page(
    "seiten/start.py",
    title="Start",
    icon="🏠",
    default=True,
)

uebersicht = st.Page(
    "seiten/uebersicht.py",
    title="Übersicht",
    icon="🗺️",
)

vergleiche = st.Page(
    "seiten/vergleiche.py",
    title="Vergleiche",
    icon="⚖️",
)

aehnliche_haeuser = st.Page(
    "seiten/aehnliche_haeuser.py",
    title="Ähnliche Häuser",
    icon="🔍",
)

risiko_rechner = st.Page(
    "seiten/risiko_rechner.py",
    title="Risiko-Rechner",
    icon="🎯",
)


# Navigation in der Seitenleiste – gruppiert nach Bereichen
navigation = st.navigation(
    {
        "Einstieg": [start],
        "Analyse": [uebersicht, vergleiche, aehnliche_haeuser],
        "Modell": [risiko_rechner],
    }
)


# Daten einmal laden
daten = lade_analysetabelle()

# Filter in der Seitenleiste – Ergebnis für alle Seiten ablegen
st.session_state["daten_gefiltert"] = zeige_filter(daten)

# Hell/Dunkel-Schalter oben – gilt für alle Seiten
zeige_theme_schalter()


# gewählte Seite ausführen
navigation.run()