import streamlit as st

from hilfen.daten import gefilterte_daten


daten = gefilterte_daten()

st.title("🏥 Qualitäts-Muster-Finder")

st.markdown(
    "**Leitfrage:** Welche Merkmale eines Krankenhauses hängen damit zusammen, "
    "dass es überdurchschnittlich viele Qualitätsprobleme hat?"
)

st.markdown(
    "Datengrundlage: Qualitätsberichte der Krankenhäuser (G-BA), Berichtsjahr 2023. "
    "Eine Zeile pro Krankenhaus-Standort."
)


# Kennzahlen zur aktuellen Auswahl
spalte_1, spalte_2, spalte_3 = st.columns(3)

spalte_1.metric(
    "Standorte in der Auswahl",
    f"{len(daten):,}".replace(",", "."),
)

spalte_2.metric(
    "viele Probleme (Label 1)",
    f"{(daten['ueber_median'] == 1).sum():,}".replace(",", "."),
)

spalte_3.metric(
    "wenige Probleme (Label 0)",
    f"{(daten['ueber_median'] == 0).sum():,}".replace(",", "."),
)


st.subheader("Was zeigt die App?")

st.markdown(
    "- **Übersicht:** Karte, Kennzahlen und Verteilung der Auffälligkeitsquote\n"
    "- **Vergleiche:** Häuser mit vielen und wenigen Problemen nach einem Merkmal gegenüberstellen\n"
    "- **Ähnliche Häuser:** vergleichbare Häuser zu Betten, Region und Träger finden\n"
    "- **Risiko-Rechner:** Einschätzung durch den Entscheidungsbaum"
)

st.info(
    "Ein Zusammenhang heißt nicht, dass ein Merkmal die Ursache ist.",
    icon="ℹ️",
)
