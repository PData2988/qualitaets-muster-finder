import numpy as np
import plotly.express as px
import streamlit as st

from hilfen.daten import gefilterte_daten
from hilfen.farben import KOENIGSBLAU, LABEL_FARBEN, LABEL_NAMEN
from hilfen.format import komma, prozent, zahl
from hilfen.merkmale import UNI_TEXT


# Schwelle für Label 1 – Teamentscheidung (Median aller belastbaren Häuser)
MEDIAN_SCHWELLE = 0.0571

# Ähnlichkeit über Größe und Personal
# - Betten logarithmiert: 100 vs. 200 Betten zählt wie 500 vs. 1.000
ABSTAND_MERKMALE = [
    "betten_log",
    "aerzte_pro_bett",
    "pflege_pro_bett",
]

# Merkmale, die gleich sein können
GLEICH_OPTIONEN = {
    "bundesland": "Bundesland",
    "traeger_art": "Trägerart",
    "stadt_land": "Stadt / Land",
    "uni": "Uni-Status",
}

GRAU = "#9AA0A6"
OHNE_LABEL = "nicht belastbar"

daten = gefilterte_daten()
dunkel = st.context.theme.type == "dark"

# Hilfslinien und gewähltes Haus: im Dunkelmodus weiß, sonst Königsblau
AKZENT = "#FFFFFF" if dunkel else KOENIGSBLAU


def haus_name(zeile):
    # Name + Ort, ohne SO.csv Kreis statt Name
    if "SO.Name" in zeile and isinstance(zeile["SO.Name"], str):
        return f"{zeile['SO.Name']} – {zeile['SO.Ort']}"
    return f"Standort {zeile['SO.QBID']} – {zeile['kreis']}"


def gruppe(wert):
    # Label als Text, ohne Label grau
    if wert != wert:
        return OHNE_LABEL
    return LABEL_NAMEN[int(wert)]


st.title("🔍 Ähnliche Häuser")

st.markdown(
    "Ein Haus auswählen und vergleichbare Häuser finden – ähnlich in **Größe** und **Personal**, "
    "auf Wunsch auch mit gleicher Region oder Trägerart. Wie schneiden diese Häuser ab?"
)


if daten.empty:
    st.warning(
        "Keine Häuser in der Auswahl – bitte Filter anpassen.",
        icon="⚠️",
    )
    st.stop()


# ---------- Haus auswählen ----------
pool = daten.copy()
pool["Anzeige"] = pool.apply(haus_name, axis=1)

# gleiche Namen (mehrere Standorte) unterscheidbar machen
doppelt = pool["Anzeige"].duplicated(keep=False)
pool.loc[doppelt, "Anzeige"] = pool.loc[doppelt, "Anzeige"] + " · Nr. " + pool.loc[doppelt, "SO.QBID"]

pool = pool.sort_values("Anzeige").set_index("SO.QBID", drop=False)

auswahl = st.selectbox(
    "Haus",
    options=pool.index.tolist(),
    format_func=lambda qbid: pool.at[qbid, "Anzeige"],
    index=None,
    placeholder="Name oder Ort eintippen …",
    key="aehnlich_haus",
)

st.caption("Die Filter links begrenzen, welche Häuser zur Auswahl stehen und verglichen werden.")

if auswahl is None:
    st.info(
        "Bitte oben ein Haus auswählen.",
        icon="👆",
    )
    st.stop()

haus = pool.loc[auswahl]


# ---------- Steckbrief ----------
st.subheader(haus["Anzeige"])

spalte_1, spalte_2, spalte_3, spalte_4 = st.columns(4)

spalte_1.metric(
    "Betten",
    zahl(haus["betten"]),
)

spalte_2.metric(
    "Trägerart",
    haus["traeger_art"],
)

spalte_3.metric(
    "Auffälligkeitsquote",
    "–" if haus["quote_auffaellig"] != haus["quote_auffaellig"] else prozent(haus["quote_auffaellig"]),
    help="Anteil auffälliger QI (H, A, U) an allen bewertbaren QI",
)

# kurz, damit es in die Spalte passt
kurz = {0: "wenige", 1: "viele"}

spalte_4.metric(
    "Probleme",
    "–" if haus["ueber_median"] != haus["ueber_median"] else kurz[int(haus["ueber_median"])],
    help="viele = Quote über dem Median von 5,7 % (Label 1)",
)


def oder_strich(wert):
    return "–" if wert != wert else komma(wert)


st.caption(
    f"{haus['bundesland']} · {haus['stadt_land']} · {UNI_TEXT[int(haus['uni'])]} · "
    f"Ärzte pro Bett {oder_strich(haus['aerzte_pro_bett'])} · "
    f"Pflegekräfte pro Bett {oder_strich(haus['pflege_pro_bett'])}"
)


# ---------- Einstellungen ----------
links, rechts = st.columns([3, 1])

gleich = links.pills(
    "Muss gleich sein wie beim gewählten Haus",
    options=list(GLEICH_OPTIONEN),
    format_func=lambda spalte: GLEICH_OPTIONEN[spalte],
    selection_mode="multi",
    key="aehnlich_gleich",
)

anzahl = rechts.slider(
    "Anzahl ähnlicher Häuser",
    min_value=5,
    max_value=20,
    value=10,
    key="aehnlich_anzahl",
)


# ---------- Ähnliche Häuser suchen ----------
# nur Häuser mit Label – sonst kein Vergleich möglich
kandidaten = pool[pool["ziel_belastbar"] & (pool["SO.QBID"] != auswahl)].copy()

for spalte in gleich:
    kandidaten = kandidaten[kandidaten[spalte] == haus[spalte]]

if kandidaten.empty:
    st.warning(
        "Keine passenden Häuser – weniger Merkmale auf „gleich“ setzen oder Filter lockern.",
        icon="⚠️",
    )
    st.stop()

# Betten logarithmiert
kandidaten["betten_log"] = np.log1p(kandidaten["betten"])
haus_werte = haus.copy()
haus_werte["betten_log"] = np.log1p(haus["betten"])

# fehlende Werte mit Median auffüllen – nur für den Abstand
mediane = kandidaten[ABSTAND_MERKMALE].median()
werte = kandidaten[ABSTAND_MERKMALE].fillna(mediane)
ziel = haus_werte[ABSTAND_MERKMALE].astype(float).fillna(mediane)

# Merkmale vergleichbar machen (z-Werte), dann Abstand
mittel = werte.mean()
streuung = werte.std().replace(0, 1)

abstand = (((werte - mittel) / streuung - (ziel - mittel) / streuung) ** 2).sum(axis=1) ** 0.5

aehnlich = kandidaten.assign(abstand=abstand).nsmallest(anzahl, "abstand")
aehnlich["Gruppe"] = aehnlich["ueber_median"].map(gruppe)


# ---------- Ergebnis ----------
st.subheader("Wie schneiden ähnliche Häuser ab?")

viele = int(aehnlich["ueber_median"].sum())

spalte_1, spalte_2, spalte_3 = st.columns(3)

spalte_1.metric(
    "davon viele Probleme",
    f"{viele} von {len(aehnlich)}",
)

spalte_2.metric(
    "Median Quote ähnliche Häuser",
    prozent(aehnlich["quote_auffaellig"].median()),
)

spalte_3.metric(
    "Quote gewähltes Haus",
    "–" if haus["quote_auffaellig"] != haus["quote_auffaellig"] else prozent(haus["quote_auffaellig"]),
)


# Balken: gewähltes Haus + ähnliche Häuser
balken_daten = aehnlich[["Anzeige", "quote_auffaellig", "Gruppe"]].copy()

haus_zeile = {
    "Anzeige": "▶ " + haus["Anzeige"],
    "quote_auffaellig": haus["quote_auffaellig"],
    "Gruppe": "gewähltes Haus",
}

balken_daten.loc[-1] = haus_zeile
balken_daten["Quote"] = balken_daten["quote_auffaellig"] * 100
balken_daten = balken_daten.sort_values("Quote")

balken = px.bar(
    balken_daten,
    x="Quote",
    y="Anzeige",
    orientation="h",
    color="Gruppe",
    color_discrete_map={
        LABEL_NAMEN[0]: LABEL_FARBEN[0],
        LABEL_NAMEN[1]: LABEL_FARBEN[1],
        "gewähltes Haus": AKZENT,
        OHNE_LABEL: GRAU,
    },
    category_orders={"Anzeige": balken_daten["Anzeige"].tolist()},
    labels={
        "Quote": "Auffälligkeitsquote (%)",
        "Anzeige": "",
    },
    height=max(320, 34 * len(balken_daten) + 120),
)

balken.add_vline(
    x=MEDIAN_SCHWELLE * 100,
    line_dash="dash",
    line_color=AKZENT,
    annotation_text="Median 5,7 %",
    annotation_position="top",
)

balken.update_layout(
    legend={"title": None, "orientation": "h", "yanchor": "top", "y": -0.12, "x": 0},
)

st.plotly_chart(
    balken,
    width="stretch",
)

st.caption("Rechts der gestrichelten Linie = viele Probleme (Label 1).")


# Tabelle zum Nachlesen
tabelle = aehnlich.copy()

spalten = {
    "Anzeige": "Haus",
    "bundesland": "Bundesland",
    "traeger_art": "Trägerart",
    "betten": "Betten",
    "aerzte_pro_bett": "Ärzte/Bett",
    "pflege_pro_bett": "Pflege/Bett",
    "quote_auffaellig": "Quote",
    "Gruppe": "Gruppe",
}

# deutsche Zahlenformate – unabhängig von der Browsersprache
tabelle_format = (
    tabelle[list(spalten)]
    .rename(columns=spalten)
    .style.format(
        {
            "Betten": zahl,
            "Ärzte/Bett": komma,
            "Pflege/Bett": komma,
            "Quote": prozent,
        },
        na_rep="–",
    )
)

st.dataframe(
    tabelle_format,
    hide_index=True,
    width="stretch",
)


# Karte: wo liegen die ähnlichen Häuser?
with st.expander("Auf der Karte zeigen"):
    karte_daten = aehnlich[["Anzeige", "latitude", "longitude", "Gruppe"]].copy()
    karte_daten.loc[-1] = {
        "Anzeige": haus["Anzeige"],
        "latitude": haus["latitude"],
        "longitude": haus["longitude"],
        "Gruppe": "gewähltes Haus",
    }

    karte = px.scatter_map(
        karte_daten,
        lat="latitude",
        lon="longitude",
        color="Gruppe",
        color_discrete_map={
            LABEL_NAMEN[0]: LABEL_FARBEN[0],
            LABEL_NAMEN[1]: LABEL_FARBEN[1],
            "gewähltes Haus": KOENIGSBLAU,
        },
        hover_name="Anzeige",
        hover_data={
            "latitude": False,
            "longitude": False,
            "Gruppe": False,
        },
        center={"lat": 51.2, "lon": 10.4},
        zoom=4.8,
        height=500,
        map_style="carto-darkmatter" if dunkel else "carto-positron",
    )

    karte.update_traces(marker={"size": 12, "opacity": 0.9})

    karte.update_layout(
        margin={"l": 0, "r": 0, "t": 0, "b": 0},
        legend={"title": None, "orientation": "h", "y": 1.02, "x": 0},
    )

    st.plotly_chart(
        karte,
        width="stretch",
    )


st.info(
    "„Ähnlich“ heißt hier: ähnliche Bettenzahl, Ärzte und Pflegekräfte pro Bett "
    "(plus die oben gewählten gleichen Merkmale). Ein Vergleich, keine Bewertung des Hauses.",
    icon="ℹ️",
)
