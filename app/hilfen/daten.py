from pathlib import Path

import pandas as pd
import streamlit as st


# Repo-Hauptordner = zwei Ebenen über dieser Datei (app/hilfen/daten.py)
REPO = Path(__file__).resolve().parents[2]

ANALYSETABELLE = REPO / "data" / "processed" / "analysetabelle.csv"
SO_ROHDATEN = REPO / "data" / "raw" / "SO.csv"


@st.cache_data
def _lese_analysetabelle():
    """CSV einlesen – einmal, danach aus dem Cache."""
    daten = pd.read_csv(
        ANALYSETABELLE,
        dtype={"SO.QBID": str},
    )

    # leer = keine QI-Daten -> nicht belastbar
    daten["ziel_belastbar"] = daten["ziel_belastbar"].eq(True)

    # Name + Ort nur zur Anzeige, falls SO.csv lokal vorhanden
    if SO_ROHDATEN.exists():
        namen = pd.read_csv(
            SO_ROHDATEN,
            usecols=["SO.QBID", "SO.Name", "SO.Ort"],
            dtype=str,
            encoding="utf-8-sig",
        )

        daten = daten.merge(
            namen,
            on="SO.QBID",
            how="left",
        )

    return daten


def lade_analysetabelle():
    """Analysetabelle laden, mit verständlicher Meldung falls sie fehlt."""
    if not ANALYSETABELLE.exists():
        st.error(
            "Analysetabelle nicht gefunden. "
            "Erst die Pipeline starten: `python src/philipp/run_pipeline.py`"
        )
        st.stop()

    return _lese_analysetabelle()


def gefilterte_daten():
    """Von app.py gefilterte Tabelle – für alle Seiten."""
    return st.session_state["daten_gefiltert"]
