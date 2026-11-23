import streamlit as st

from hilfen.daten import gefilterte_daten


daten = gefilterte_daten()

st.title("🔍 Ähnliche Häuser")

st.info(
    "Platzhalter – Inhalt folgt.",
    icon="🚧",
)

# Test: Filter kommen an
st.caption(f"{len(daten)} Standorte in der aktuellen Auswahl")
