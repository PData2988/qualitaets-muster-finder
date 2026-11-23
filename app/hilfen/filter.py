import streamlit as st


def zeige_filter(daten):
    """Filter in der Seitenleiste zeichnen, gefilterte Tabelle zurückgeben."""
    st.sidebar.header("Filter")

    nur_belastbar = st.sidebar.toggle(
        "Nur belastbare Häuser",
        value=True,
        key="filter_belastbar",
        help="Mindestens 5 bewertbare Qualitätsindikatoren (E07). Nur diese Häuser haben ein Label.",
    )

    bundeslaender = st.sidebar.multiselect(
        "Bundesland",
        options=sorted(daten["bundesland"].dropna().unique()),
        placeholder="alle",
        key="filter_bundesland",
    )

    traeger = st.sidebar.multiselect(
        "Träger",
        options=sorted(daten["traeger_art"].dropna().unique()),
        placeholder="alle",
        key="filter_traeger",
    )

    stadt_land = st.sidebar.multiselect(
        "Stadt / Land",
        options=sorted(daten["stadt_land"].dropna().unique()),
        placeholder="alle",
        key="filter_stadt_land",
    )

    uni = st.sidebar.radio(
        "Uni-Klinik",
        options=["alle", "ja", "nein"],
        horizontal=True,
        key="filter_uni",
    )

    # Filter anwenden – leere Auswahl = kein Filter
    gefiltert = daten

    if nur_belastbar:
        gefiltert = gefiltert[gefiltert["ziel_belastbar"]]

    if bundeslaender:
        gefiltert = gefiltert[gefiltert["bundesland"].isin(bundeslaender)]

    if traeger:
        gefiltert = gefiltert[gefiltert["traeger_art"].isin(traeger)]

    if stadt_land:
        gefiltert = gefiltert[gefiltert["stadt_land"].isin(stadt_land)]

    if uni != "alle":
        gefiltert = gefiltert[gefiltert["uni"] == (1 if uni == "ja" else 0)]

    # Anzahl unter den Filtern
    anzahl = f"{len(gefiltert):,}".replace(",", ".")
    gesamt = f"{len(daten):,}".replace(",", ".")
    st.sidebar.caption(f"{anzahl} von {gesamt} Standorten ausgewählt")

    return gefiltert
