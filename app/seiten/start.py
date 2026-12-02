import streamlit as st

from hilfen.daten import gefilterte_daten
from hilfen.format import zahl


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
    zahl(len(daten)),
)

spalte_2.metric(
    "viele Probleme (Label 1)",
    zahl((daten["ueber_median"] == 1).sum()),
)

spalte_3.metric(
    "wenige Probleme (Label 0)",
    zahl((daten["ueber_median"] == 0).sum()),
)


st.subheader("Wie liest man die App?")

st.markdown(
    "- **Auffälligkeitsquote:** Anteil der auffälligen Qualitätsindikatoren (Bewertung H, A oder U) "
    "an allen bewertbaren Indikatoren eines Standorts\n"
    "- **viele Probleme (Label 1):** Quote über dem Median von 5,7 %\n"
    "- **wenige Probleme (Label 0):** Quote beim Median oder darunter\n"
    "- **belastbar:** mindestens 5 bewertbare Indikatoren – nur diese Häuser haben ein Label\n"
    "- Die **Filter links** gelten für alle Seiten"
)


st.subheader("Was zeigt die App?")

st.markdown(
    "- **Übersicht:** Karte, Kennzahlen und Verteilung der Auffälligkeitsquote\n"
    "- **Vergleiche:** Häuser mit vielen und wenigen Problemen nach einem Merkmal gegenüberstellen\n"
    "- **Ähnliche Häuser:** vergleichbare Häuser nach Größe und Personal finden, auf Wunsch mit gleicher Region oder Trägerart\n"
    "- **Risiko-Rechner:** Einschätzung durch den Entscheidungsbaum (folgt)"
)

st.info(
    "Ein Zusammenhang heißt nicht, dass ein Merkmal die Ursache ist.",
    icon="ℹ️",
)
