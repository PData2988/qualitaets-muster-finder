# Befund: Deskriptive Analyse (Qualitätsbericht 2023)

Autor: Philipp · Stand: 12.11.2026 · Abbildungen: `reports/abbildungen/`

## 1. Kurzfassung

- **Es gibt keinen starken Zusammenhang** zwischen den Merkmalen eines Hauses und der Zahl seiner auffälligen Qualitätsindikatoren (QI). Betten, Ärzte pro Bett, Pflege pro Bett, Fortbildungsquote und Stadt/Land zeigen praktisch keinen Zusammenhang.
- **Zwei schwache Signale:** Unikliniken fallen etwas häufiger auf (68 % gegenüber 49 %). Auch das Bundesland hängt mit dem Ergebnis zusammen.
- **Beide Signale sind mit Vorsicht zu lesen.** Sie sagen nicht, dass dort schlechter behandelt wird (siehe 4.).
- **Das Land-Signal hängt zu einem Teil an der Codevergabe im Strukturierten Dialog** (Code H wird nur in 6 von 16 Ländern vergeben). Wir haben H im Team bewusst in der Zielgröße behalten, der Hinweis bleibt als Einschränkung stehen.

## 2. Worum es geht

**Frage:** Unterscheiden sich Häuser mit vielen Auffälligkeiten von Häusern mit wenigen? Hängt das mit Größe, Personal, Fortbildung, Trägerart, Uni-Status oder Region zusammen?

**Zielgröße:** Anteil der auffälligen QI an allen bewertbaren QI eines Standorts (Codes H, A und U zählen als auffällig, N zählt nicht als bewertbar). Es werden nur Standorte mit mindestens 5 bewertbaren QI betrachtet.

**Gruppen:** „Viele Probleme" (Label 1) heißt: Quote liegt über dem Median von 5,7 %. „Wenige Probleme" (Label 0) liegt darunter oder gleich.

**Datenbasis:** 1.416 Standorte (704 mit Label 1, 712 mit Label 0). Von den 2.310 Standorten insgesamt erfüllen die übrigen die Bedingung nicht (489 ohne Zielgröße, 405 mit zu wenigen bewertbaren QI).

## 3. Ergebnisse

| Merkmal | Ergebnis | Abbildung |
|---|---|---|
| Quote insgesamt | Die meisten Häuser liegen bei 0 bis 10 %. Median 5,7 %. | 1, 2 |
| Betten | Kein Zusammenhang (Spearman 0,005) | 3, 9 |
| Ärzte pro Bett | Kein Zusammenhang (0,037) | 4a |
| Pflege pro Bett | Kein Zusammenhang (0,008) | 4b |
| Fortbildungsquote | Kein Zusammenhang (−0,035) | 5 |
| Stadt / Land | Kein relevanter Unterschied (0,029) | 8a |
| Trägerart | Öffentliche Häuser etwas öfter in Label 1 (53 %, freigemeinnützig 48 %, privat 48 %). Statistisch nicht gesichert (p = 0,15). | 6 |
| Uniklinik | **Unikliniken 68 %, andere 49 % in Label 1** (p = 0,001). Zusammenhang schwach (0,065, p = 0,014). | 7 |
| Bundesland | **Anteil Label 1 je Land zwischen 25 % und 67 %** (p < 0,001) | 8b |
| Alle Merkmale untereinander | Siehe Heatmap (Spearman) | 10 |

Spearman-Werte nahe 0 heißen: kein Zusammenhang. Alle Werte hier liegen unter 0,07. Die p-Werte sind mit SciPy berechnet (Chi-Quadrat-Test für Gruppenvergleiche, Spearman-Test für Zusammenhänge). Bei 10 Tests gleichzeitig zählt strenger als 0,05: Die Schwelle liegt dann bei etwa 0,005 (Bonferroni). Diese Hürde schaffen nur der Uni-Gruppenvergleich (p = 0,0014) und das Bundesland (p = 0,0001). Der Spearman-Wert der Uniklinik (p = 0,014) schafft sie nicht.

**Personal erklärt den Uni-Effekt nicht.** Unikliniken haben mehr Ärzte und Pflege pro Bett. Beides hängt aber selbst nicht mit der Quote zusammen. Ärzte und Pflege pro Bett hängen untereinander zusammen (0,59), sie messen teilweise dasselbe.

## 4. Zwei Signale genauer angesehen

### Uniklinik

- Unikliniken haben mehr bewertbare QI (Median 90 gegenüber 51) und damit mehr Möglichkeiten aufzufallen. Die absolute Zahl auffälliger QI ist etwa doppelt so hoch (Median 5 gegenüber 3).
- Auch die **Quote** ist leicht höher (Median 7,0 % gegenüber 5,6 %). Der Effekt bleibt also, ist aber klein. Er wirkt beim Label größer, weil die Schwelle in der dichtesten Stelle der Verteilung liegt.
- Es sind nur 78 Unikliniken. **Das heißt nicht, dass dort schlechter behandelt wird.** Plausibel ist, dass breitere Leistungsspektren und schwierigere Fälle mehr Angriffsfläche bieten (Vermutung, nicht belegt).

### Bundesland

- In 10 von 16 Ländern wird der Code H **nie** vergeben. Er kommt nur in Rheinland-Pfalz, Mecklenburg-Vorpommern, NRW, Hessen, Baden-Württemberg und Bayern vor.
- Rechnet man das Label testweise ohne H neu, **wechseln 217 von 1.416 Häusern (15 %) die Gruppe.**
- In den H-Ländern sinkt dabei der Anteil Label 1 oder bleibt gleich (z. B. Hessen 49 % → 33 %). In allen Ländern ohne H steigt er (z. B. Berlin 41 % → 61 %).
- Die Länder-Rangfolge bleibt nur teilweise erhalten (Spearman 0,55).
- Das spricht dafür, dass ein Teil der Länderunterschiede aus der **Vergabepraxis im Strukturierten Dialog** kommt und nicht aus der Qualität (Vermutung, mit den Daten nicht abschließend belegbar).
- Bremen (12 Häuser) und das Saarland (16) sind für Einzelaussagen zu klein.

## 5. Einschränkungen

1. **Nur ein Teil der Häuser.** Standorte mit genug bewertbaren QI sind deutlich größer (Median 230 Betten gegenüber 36 bei allen). Die Ergebnisse gelten für mittlere und große Häuser, nicht für kleine.
2. **Die Trennlinie liegt mitten in der Verteilung.** Der Median liegt im dichtesten Bereich. Kleine Unterschiede in der Quote können ein Haus in die andere Gruppe schieben.
3. **Kleine Nenner.** Bei Häusern mit genau 5 bewertbaren QI springt die Quote in 20-%-Schritten (Spitzen bei 20/40/60/80 %). 78 Häuser (11 %) liegen in Label 1, weil genau ein einziger QI auffällig war.
4. **Auffällig heißt nicht schlecht.** Ein Code bedeutet, dass der Strukturierte Dialog eine Auffälligkeit festgestellt hat, nicht dass die Versorgung mangelhaft ist.
5. **Mehrere Vergleiche gleichzeitig.** Bei so vielen Tests tauchen zufällig einzelne Treffer auf. Uni und Bundesland sollten deshalb als Hinweise gelten, nicht als Beweise.
6. **Fehlende Werte:** 46 der Standorte haben keine Fortbildungsquote (nicht im Datensatz angegeben). Die Behandlung im späteren Modell ist noch offen.

## 6. Fazit

Mit den vorhandenen Merkmalen lassen sich Häuser mit vielen und wenigen Auffälligkeiten **kaum auseinanderhalten**. Das ist ein gültiges Ergebnis. Die Merkmale tragen für ein Vorhersagemodell wenig, am ehesten noch Uniklinik und Bundesland, und beide sind mit Vorsicht zu behandeln.

## 7. Offene Punkte

- **H-Code:** Das Team hat entschieden, H in der Zielgröße zu behalten (Betreuung lässt freie Hand). Die Auswirkung (Abschnitt 4) bleibt als bekannte Einschränkung dokumentiert.
- Prüfen, ob die Ergebnisse bei den anderen Gruppenmitgliedern ähnlich aussehen.
- Umgang mit fehlender Fortbildungsquote für die Modellierung festlegen.
