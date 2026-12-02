import plotly.express as px
import streamlit as st

from hilfen.daten import gefilterte_daten
from hilfen.farben import KOENIGSBLAU, LABEL_FARBEN, LABEL_NAMEN
from hilfen.format import komma, prozent, zahl
from hilfen.merkmale import ERKLAERUNG, GRUPPEN, UNI_TEXT, ZAHLEN


# Kleine Gruppen – Werte schwanken stark
MIN_HAEUSER = 20

daten = gefilterte_daten()
dunkel = st.context.theme.type == "dark"

# Hilfslinien: im Dunkelmodus weiß, sonst Königsblau
LINIEN_FARBE = "#FFFFFF" if dunkel else KOENIGSBLAU

# Reihenfolge: wenige zuerst, dann viele
GRUPPEN_REIHENFOLGE = [LABEL_NAMEN[0], LABEL_NAMEN[1]]

GRUPPEN_FARBEN = {
    LABEL_NAMEN[0]: LABEL_FARBEN[0],
    LABEL_NAMEN[1]: LABEL_FARBEN[1],
}


st.title("⚖️ Vergleiche")

st.markdown(
    "Unterscheiden sich Häuser mit **vielen** und **wenigen** Problemen in einem Merkmal? "
    "Merkmal auswählen – die Filter links gelten auch hier."
)


# nur Häuser mit Label vergleichbar
belastbar = daten[daten["ziel_belastbar"]].copy()

if belastbar.empty:
    st.warning(
        "Keine belastbaren Häuser in der Auswahl – bitte Filter anpassen.",
        icon="⚠️",
    )
    st.stop()

belastbar["Gruppe"] = belastbar["ueber_median"].map(LABEL_NAMEN)
belastbar["Quote"] = belastbar["quote_auffaellig"] * 100


# ---------- Merkmal wählen ----------
alle_merkmale = ZAHLEN | GRUPPEN

merkmal = st.selectbox(
    "Merkmal",
    options=list(alle_merkmale),
    format_func=lambda spalte: alle_merkmale[spalte],
    key="vergleich_merkmal",
)

name = alle_merkmale[merkmal]

st.caption(ERKLAERUNG[merkmal])


# ---------- Zahlen-Merkmal ----------
if merkmal in ZAHLEN:
    mit_wert = belastbar.dropna(subset=[merkmal])
    fehlend = len(belastbar) - len(mit_wert)

    median_wenig = mit_wert.loc[mit_wert["ueber_median"] == 0, merkmal].median()
    median_viel = mit_wert.loc[mit_wert["ueber_median"] == 1, merkmal].median()

    # Betten ganze Zahl, Rest mit Komma
    def wert_text(wert):
        if wert != wert:
            return "–"
        if merkmal == "betten":
            return zahl(wert)
        if merkmal == "fb_quote_nachweis":
            return prozent(wert)
        return komma(wert)

    spalte_1, spalte_2, spalte_3 = st.columns(3)

    spalte_1.metric(
        f"Median – {LABEL_NAMEN[0]}",
        wert_text(median_wenig),
    )

    spalte_2.metric(
        f"Median – {LABEL_NAMEN[1]}",
        wert_text(median_viel),
    )

    spalte_3.metric(
        "Häuser ohne Wert",
        zahl(fehlend),
        help="Fehlende Werte werden in den Diagrammen weggelassen.",
    )

    # Betten sehr schief verteilt → Log-Achse anbieten
    log_achse = False

    if merkmal == "betten":
        log_achse = st.toggle(
            "Log-Achse für Betten",
            value=True,
            help="Wenige sehr große Häuser drücken sonst alle anderen zusammen.",
            key="vergleich_log",
        )

    ansicht_box, ansicht_streu = st.tabs(["📦 Boxplot", "🔵 Streudiagramm"])

    with ansicht_box:
        box = px.box(
            mit_wert,
            x="Gruppe",
            y=merkmal,
            color="Gruppe",
            color_discrete_map=GRUPPEN_FARBEN,
            category_orders={"Gruppe": GRUPPEN_REIHENFOLGE},
            points="outliers",
            log_y=log_achse,
            labels={
                merkmal: name,
                "Gruppe": "",
            },
            height=460,
        )

        box.update_layout(showlegend=False)

        # Fortbildung als Prozent
        if merkmal == "fb_quote_nachweis":
            box.update_yaxes(tickformat=".0%")

        st.plotly_chart(
            box,
            width="stretch",
        )

        st.caption(
            "Box = mittlere Hälfte der Häuser, Strich in der Box = Median, Punkte = Ausreißer. "
            "Liegen die Boxen fast gleich, unterscheiden sich die Gruppen kaum."
        )

    with ansicht_streu:
        streu = px.scatter(
            mit_wert,
            x=merkmal,
            y="Quote",
            color="Gruppe",
            color_discrete_map=GRUPPEN_FARBEN,
            category_orders={"Gruppe": GRUPPEN_REIHENFOLGE},
            hover_name="SO.Name" if "SO.Name" in mit_wert else None,
            opacity=0.7,
            log_x=log_achse,
            labels={
                merkmal: name,
                "Quote": "Auffälligkeitsquote (%)",
            },
            height=460,
        )

        streu.update_layout(
            yaxis_range=[0, 40],
            legend={"title": None, "orientation": "h", "y": 1.08, "x": 0},
        )

        if merkmal == "fb_quote_nachweis":
            streu.update_xaxes(tickformat=".0%")

        st.plotly_chart(
            streu,
            width="stretch",
        )

        st.caption(
            "Ein Punkt = ein Haus. Ausschnitt bis 40 % Quote (Doppelklick zeigt alles). "
            "Kein Muster = kein Zusammenhang."
        )


# ---------- Gruppen-Merkmal ----------
else:
    gruppen_daten = belastbar.copy()

    # Uni als Text
    if merkmal == "uni":
        gruppen_daten["uni"] = gruppen_daten["uni"].map(UNI_TEXT)

    tabelle = (
        gruppen_daten
        .groupby(merkmal)
        .agg(
            haeuser=("ueber_median", "size"),
            viele=("ueber_median", "sum"),
            anteil=("ueber_median", "mean"),
        )
        .reset_index()
        .sort_values("anteil")
    )

    tabelle["Anteil"] = tabelle["anteil"] * 100

    # Anteil über alle Häuser der Auswahl – Vergleichslinie
    anteil_gesamt = belastbar["ueber_median"].mean()

    balken = px.bar(
        tabelle,
        x="Anteil",
        y=merkmal,
        orientation="h",
        text=tabelle["haeuser"].map(lambda n: f"{zahl(n)} Häuser"),
        hover_data={
            "haeuser": True,
            "Anteil": ":.1f",
            merkmal: False,
        },
        labels={
            "Anteil": "Anteil viele Probleme (%)",
            merkmal: "",
            "haeuser": "Häuser",
        },
        height=max(300, 45 * len(tabelle) + 120),
    )

    balken.update_traces(
        marker_color=LABEL_FARBEN[1],
        textposition="inside",
        insidetextanchor="start",
    )

    balken.add_vline(
        x=anteil_gesamt * 100,
        line_dash="dash",
        line_color=LINIEN_FARBE,
        annotation_text=f"alle: {prozent(anteil_gesamt)}",
        annotation_position="top",
    )

    balken.update_layout(
        xaxis_range=[0, 100],
        xaxis_dtick=25,
    )

    st.subheader(f"Anteil „viele Probleme“ nach {name}")

    st.plotly_chart(
        balken,
        width="stretch",
    )

    st.caption(
        "Gestrichelte Linie = Anteil über alle Häuser der Auswahl. "
        "Weit weg von der Linie = Gruppe fällt öfter oder seltener auf."
    )

    # Hinweis auf kleine Gruppen
    klein = tabelle[tabelle["haeuser"] < MIN_HAEUSER][merkmal].tolist()

    if klein:
        st.warning(
            f"Weniger als {MIN_HAEUSER} Häuser: {', '.join(klein)} – dort schwanken die Werte stark.",
            icon="⚠️",
        )

    # Tabelle zum Nachlesen
    with st.expander("Tabelle anzeigen"):
        anzeige = tabelle.sort_values("anteil", ascending=False)

        st.dataframe(
            anzeige[[merkmal, "haeuser", "viele", "anteil"]],
            column_config={
                merkmal: name,
                "haeuser": st.column_config.NumberColumn("Häuser"),
                "viele": st.column_config.NumberColumn("davon viele Probleme"),
                "anteil": st.column_config.ProgressColumn(
                    "Anteil viele Probleme",
                    format="percent",
                    min_value=0,
                    max_value=1,
                ),
            },
            hide_index=True,
            width="stretch",
        )


st.info(
    "Ein Unterschied zwischen den Gruppen heißt nicht, dass das Merkmal die Ursache ist. "
    "Die Einordnung steht im Befund des Teams (reports/befund.md).",
    icon="ℹ️",
)
