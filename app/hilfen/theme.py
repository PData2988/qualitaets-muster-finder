import json

import streamlit as st


# Seiten-Pfade aus app.py (Startseite = "")
SEITEN = [
    "uebersicht",
    "vergleiche",
    "aehnliche_haeuser",
    "risiko_rechner",
]


# JavaScript:
# - Streamlit merkt sich das Theme im Browser (localStorage), je Seite getrennt
# - hier: Wert für alle Seiten gleich setzen
# - nichts gewählt oder "System" → hell als Standard
# - nach Änderung Seite neu laden, damit das Theme greift
_JS = """
<script>
(() => {
    const ziel = __ZIEL__;
    const seiten = __SEITEN__;
    const ls = window.localStorage;

    let basis = window.location.pathname.replace(/\\/$/, "");
    for (const s of seiten) {
        if (basis.endsWith("/" + s)) {
            basis = basis.slice(0, -s.length - 1);
        }
    }
    const pfade = [basis + "/"].concat(seiten.map(s => basis + "/" + s));
    const schluessel = p => "stActiveTheme-" + p + "-v2";

    const jetzt = ls.getItem(schluessel(window.location.pathname));
    const hell = JSON.stringify("Light");
    const offen = jetzt === null || jetzt === JSON.stringify("System");
    const wert = ziel ? JSON.stringify(ziel) : (offen ? hell : jetzt);

    pfade.forEach(p => ls.setItem(schluessel(p), wert));

    if (wert !== jetzt) {
        window.location.reload();
    }
})();
</script>
"""


def _merke_wechsel():
    st.session_state["theme_ziel"] = "Dark" if st.session_state["theme_dunkel"] else "Light"


def zeige_theme_schalter():
    # aktuelles Theme vom Browser
    dunkel_aktiv = st.context.theme.type == "dark"

    if "theme_dunkel" not in st.session_state:
        st.session_state["theme_dunkel"] = dunkel_aktiv

    # Schalter oben rechts
    _, rechts = st.columns([4, 1])

    rechts.toggle(
        "🌙 Dunkelmodus",
        key="theme_dunkel",
        on_change=_merke_wechsel,
    )

    # Ziel nur nach Klick gesetzt, sonst nur abgleichen
    ziel = st.session_state.pop("theme_ziel", None)

    js = _JS.replace("__ZIEL__", json.dumps(ziel))
    js = js.replace("__SEITEN__", json.dumps(SEITEN))

    rechts.html(
        js,
        unsafe_allow_javascript=True,
    )
