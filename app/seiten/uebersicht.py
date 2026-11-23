import plotly.express as px
import streamlit as st

from hilfen.daten import gefilterte_daten
from hilfen.farben import KOENIGSBLAU, LABEL_FARBEN, LABEL_NAMEN


# Grau für Häuser ohne Label (unter 5 QI)
GRAU = "#9AA0A6"
OHNE_LABEL = "nicht belastbar"

# Schwelle für Label 1 – Teamentscheidung (Median aller belastbaren Häuser)
MEDIAN_SCHWELLE = 0.0571


def zahl(wert):
    # deutsches Zahlenformat: 1.416
    return f"{wert:,}".replace(",", ".")


def prozent(wert):
    # deutsches Prozentformat: 49,7 %
    return f"{wert * 100:.1f} %".replace(".", ",")


daten = gefilterte_daten()
dunkel = st.context.theme.type == "dark"

# Hilfslinien: im Dunkelmodus weiß, sonst Königsblau
LINIEN_FARBE = "#FFFFFF" if dunkel else KOENIGSBLAU

belastbar = daten[daten["ziel_belastbar"]]


st.title("🗺️ Übersicht")

st.markdown(
    "Wo liegen die Häuser, wie verteilt sich die Auffälligkeitsquote "
    "und wie unterscheiden sich die Bundesländer?"
)


# Abbruch bei leerer Auswahl
if belastbar.empty:
    st.warning(
        "Keine belastbaren Häuser in der Auswahl – bitte Filter anpassen.",
        icon="⚠️",
    )
    st.stop()


# ---------- Kennzahlen ----------
spalte_1, spalte_2, spalte_3, spalte_4 = st.columns(4)

spalte_1.metric(
    "Belastbare Standorte",
    zahl(len(belastbar)),
    help="mindestens 5 bewertbare Qualitätsindikatoren",
)

spalte_2.metric(
    "Anteil viele Probleme",
    prozent(belastbar["ueber_median"].mean()),
    help="Label 1 = Auffälligkeitsquote über dem Median (5,7 %)",
)

spalte_3.metric(
    "Median Auffälligkeitsquote",
    prozent(belastbar["quote_auffaellig"].median()),
    help="auffällig = Bewertung H, A oder U",
)

spalte_4.metric(
    "Ø bewertbare QI je Haus",
    f"{belastbar['n_bewertbar'].mean():.0f}",
)


# ---------- Karte ----------
st.subheader("Karte")

karte_daten = daten.copy()

# Label als Text – ohne Label grau
karte_daten["Gruppe"] = karte_daten["ueber_median"].map(LABEL_NAMEN).fillna(OHNE_LABEL)
karte_daten["Quote"] = karte_daten["quote_auffaellig"] * 100

gruppen_farben = {
    LABEL_NAMEN[1]: LABEL_FARBEN[1],
    LABEL_NAMEN[0]: LABEL_FARBEN[0],
    OHNE_LABEL: GRAU,
}

# Kartenhintergrund passend zum Hell/Dunkel-Modus
karten_stil = "carto-darkmatter" if dunkel else "carto-positron"

# Infos beim Drüberfahren
# - Name/Ort nur, wenn SO.csv vorhanden (liegt nicht im Repo)
hover_infos = {
    "bundesland": True,
    "betten": True,
    "n_bewertbar": True,
    "Quote": ":.1f",
    "latitude": False,
    "longitude": False,
    "Gruppe": False,
}

if "SO.Ort" in karte_daten:
    hover_infos = {"SO.Ort": True} | hover_infos

karte = px.scatter_map(
    karte_daten,
    lat="latitude",
    lon="longitude",
    color="Gruppe",
    color_discrete_map=gruppen_farben,
    category_orders={"Gruppe": list(gruppen_farben)},
    hover_name="SO.Name" if "SO.Name" in karte_daten else None,
    hover_data=hover_infos,
    labels={
        "SO.Ort": "Ort",
        "bundesland": "Bundesland",
        "betten": "Betten",
        "n_bewertbar": "bewertbare QI",
        "Quote": "Auffälligkeitsquote (%)",
    },
    center={"lat": 51.2, "lon": 10.4},
    zoom=4.8,
    height=600,
    map_style=karten_stil,
)

karte.update_traces(marker={"size": 7, "opacity": 0.8})

karte.update_layout(
    margin={"l": 0, "r": 0, "t": 0, "b": 0},
    legend={"title": None, "orientation": "h", "y": 1.02, "x": 0},
)

st.plotly_chart(
    karte,
    width="stretch",
)

st.caption("Ein Punkt = ein Standort. Hineinzoomen mit Mausrad, Gruppen per Klick in der Legende ein-/ausblenden.")


# ---------- Verteilung + Bundesländer ----------
links, rechts = st.columns(2)


# Histogramm der Auffälligkeitsquote
with links:
    st.subheader("Verteilung der Auffälligkeitsquote")

    histo_daten = belastbar.copy()
    histo_daten["Quote"] = histo_daten["quote_auffaellig"] * 100
    histo_daten["Gruppe"] = histo_daten["ueber_median"].map(LABEL_NAMEN)

    histo = px.histogram(
        histo_daten,
        x="Quote",
        color="Gruppe",
        color_discrete_map={LABEL_NAMEN[1]: LABEL_FARBEN[1], LABEL_NAMEN[0]: LABEL_FARBEN[0]},
        category_orders={"Gruppe": [LABEL_NAMEN[0], LABEL_NAMEN[1]]},
        labels={"Quote": "Auffälligkeitsquote (%)"},
        height=420,
    )

    # Balken je 1 %-Punkt
    histo.update_traces(xbins={"start": 0, "size": 1})

    # Median-Linie = Grenze zwischen den Labels
    histo.add_vline(
        x=MEDIAN_SCHWELLE * 100,
        line_dash="dash",
        line_color=LINIEN_FARBE,
        annotation_text="Median 5,7 %",
        annotation_position="top right",
    )

    histo.update_layout(
        yaxis_title="Anzahl Häuser",
        legend={"title": None, "orientation": "h", "y": 1.1, "x": 0},
        bargap=0.05,
        xaxis_range=[0, 40],
    )

    st.plotly_chart(
        histo,
        width="stretch",
    )

    st.caption("Ausschnitt bis 40 % – wenige Ausreißer liegen darüber (Achse per Doppelklick zurücksetzen).")


# Anteil Label 1 je Bundesland
with rechts:
    st.subheader("Anteil „viele Probleme“ je Bundesland")

    laender = (
        belastbar
        .groupby("bundesland")
        .agg(
            anteil=("ueber_median", "mean"),
            anzahl=("ueber_median", "size"),
        )
        .reset_index()
        .sort_values("anteil")
    )

    laender["Anteil"] = laender["anteil"] * 100

    balken = px.bar(
        laender,
        x="Anteil",
        y="bundesland",
        orientation="h",
        hover_data={"anzahl": True, "Anteil": ":.1f", "bundesland": False},
        labels={
            "Anteil": "Anteil viele Probleme (%)",
            "bundesland": "",
            "anzahl": "Häuser",
        },
        height=420,
    )

    balken.update_traces(marker_color=LABEL_FARBEN[1])

    # 50 % = Durchschnitt über alle belastbaren Häuser
    balken.add_vline(
        x=50,
        line_dash="dash",
        line_color=LINIEN_FARBE,
    )

    balken.update_layout(
        xaxis_range=[0, 100],
        xaxis_dtick=25,
    )

    st.plotly_chart(
        balken,
        width="stretch",
    )

    st.caption("Gestrichelte Linie = 50 %. Kleine Länder (z. B. Bremen, Saarland) haben wenige Häuser – dort schwanken die Werte stark.")
