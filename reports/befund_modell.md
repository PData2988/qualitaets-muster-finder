# Befund: Entscheidungsbaum (Bonus-Teil)

Autor: Philipp · Stand: 19.11.2026 · Notebook: `analyse/philipp/02_entscheidungsbaum.ipynb`

## 1. Kurzfassung

- **Mit den vorhandenen Merkmalen lässt sich „viele Probleme" kaum besser vorhersagen als durch Raten.**
- Auf dem Testteil des Teams erreicht der Baum 55,6 % Accuracy bei einer Basislinie von 52,9 %. Die Kreuzvalidierung zeigt das genauere Bild: Baum 51,6 %, Basislinie 50,3 %, Random Forest 51,3 %. Alle drei liegen innerhalb der Schwankung.
- Das passt zur deskriptiven Analyse (kaum Zusammenhänge). Es bestätigt dasselbe Ergebnis aus einer zweiten Richtung.
- Ein Risikorechner auf dieser Grundlage wäre **nicht belastbar** und sollte nicht als Vorhersage auftreten.

## 2. Worum es geht

**Aufgabe:** Ein flacher Entscheidungsbaum (Tiefe 3) soll anhand der Merkmale eines Hauses vorhersagen, ob es zu den Häusern mit „vielen Problemen" gehört (Label 1: Anteil auffälliger QI über dem Median) oder zu den Häusern mit „wenigen Problemen" (Label 0).

**Merkmale:** Betten, Ärzte pro Bett, Pflege pro Bett, Fortbildungsquote, Uniklinik, Stadt/Land, Trägerart und Bundesland (als 0/1-Spalten, insgesamt 26 Spalten). Nichts aus der Zielberechnung (keine Quote, keine Zahl bewertbarer QI).

**Daten und Aufteilung:** 1.416 Standorte mit Label. Wir verwenden die Aufteilung der Kollegin aus Power BI: **295 Teststandorte**, die übrigen **1.121** zum Lernen. Im Testteil liegen 47,1 % im Label 1. Wer immer „Label 0" rät, hat dort 52,9 % richtig (Basislinie).

**Fehlende Fortbildungsquote:** 46 Standorte haben keine Quote (keine nachweispflichtigen Personen). Wir lassen sie leer, der Baum geht damit um (E20). Ein Test mit eingesetztem Median und Kennzeichen ergab dieselbe Genauigkeit.

## 3. Ergebnisse

### Testteil des Teams (295 Häuser)

| Kennzahl | Wert | zum Vergleich |
|---|---|---|
| Accuracy | 55,6 % | Basislinie 52,9 % |
| AUC | 0,535 | Raten = 0,5 |
| Precision (Label 1) | 65,4 % | |
| Recall (Label 1) | 12,2 % | |
| F1 (Label 1) | 20,6 % | |

- Der Baum sagt nur bei **26 von 295 Häusern** „viele Probleme" voraus (9 %). Davon stimmen 17. 122 Häuser mit vielen Problemen übersieht er.
- Die hohe Precision beruht auf diesen wenigen Fällen und ist daher unsicher (Schwankung etwa ±18 Punkte).
- Training 54,8 %, Test 55,6 %: Der Baum ist nicht überangepasst, er findet einfach wenig.

### Schwelle

Der Baum hat nur wenige Endknoten und damit wenige verschiedene Wahrscheinlichkeiten. Senkt man die Schwelle auf 0,45, sagt er bei 92 % der Häuser „1". Dann ist die Accuracy 48,1 % (unter der Basislinie) und die Precision 47,4 %, das entspricht dem Anteil Label 1 im Test. Das Modell weiß dann nichts. Der F1 von 0,63 sieht gut aus, doch wer **alle** Häuser als „1" markiert, erreicht ebenfalls F1 = 0,64.

### Kreuzvalidierung (5-fach, alle 1.416 Standorte)

| Modell | Accuracy | AUC |
|---|---|---|
| Basislinie (immer Label 0) | 50,3 % (±0,1) | 0,500 |
| Entscheidungsbaum Tiefe 3 | 51,6 % (±1,5) | 0,513 (±0,016) |
| Random Forest | 51,3 % (±3,1) | 0,534 (±0,031) |

- Die 55,6 % vom Testteil des Teams liegen etwa 4 Punkte über dem Mittel der Kreuzvalidierung. Aussagekräftiger ist die Kreuzvalidierung, weil sie über fünf Aufteilungen mittelt.
- Der Random Forest ist nicht besser. Die Grenze liegt also in den Daten, nicht in der Modellwahl.
- Wie stark ein einzelner Testteil schwankt, zeigt auch unsere erste eigene 80/20-Aufteilung: Dasselbe Modell kam dort auf Accuracy 54,2 % und Recall 33 %, auf dem Team-Testteil auf 55,6 % und Recall 12 %.

### Regeln des Baums

- Der Baum fragt zuerst nach der **Uniklinik**. Danach folgen je nach Aufteilung Bundesland, Betten, Ärzte pro Bett oder Fortbildungsquote.
- **Die Regeln wechseln mit der Aufteilung.** Auf der ersten eigenen Aufteilung standen Nordrhein-Westfalen und Rheinland-Pfalz oben, auf der Team-Aufteilung Fortbildungsquote und Betten. Das ist bei so schwachem Signal zu erwarten: Der Baum sucht Trennstellen, die vor allem vom Zufall abhängen.
- Die Teilungen weiter unten betreffen sehr wenige Häuser (z. B. weniger als 8,5 Betten) und sollten nicht gedeutet werden. Beständig ist nur die erste Frage nach der Uniklinik, was zur deskriptiven Analyse passt.

## 4. Vergleich mit dem DAX-Modell der Kollegin

Ihr Modell ist ein regelbasierter Risikowert in Power BI und nicht aus den Daten gelernt. Es nutzt 5 Merkmale (Betten, Ärzte pro Bett, Pflege pro Bett, Trägerschaft, Bundesland), derselbe Testteil.

| | Baum (8 Merkmale) | DAX-Modell (5 Merkmale) |
|---|---|---|
| Accuracy | 55,6 % | 58,6 % |
| Precision | 65,4 % | 54,5 % |
| Recall | 12,2 % | 74,8 % |
| F1 | 20,6 % | 63,0 % |
| markiert als „1" | 9 % | etwa 65 % (aus ihren Werten zurückgerechnet) |

- Der Hauptunterschied liegt in der **Schwelle**: Sie markiert viel mehr Häuser, dadurch hoher Recall und niedrigere Precision. Precision, Recall und F1 sind deshalb nicht direkt vergleichbar.
- Beim F1 ist die Messlatte „alle markieren" (0,64) zu beachten, ihr Wert liegt etwa dort.
- Ihre Accuracy liegt etwa 5,7 Punkte über der Basislinie (unser Baum: 2,7). Beide Abstände liegen im Bereich der Schwankung bei knapp 300 Häusern (etwa ±6).
- **Offen:** Ihr Modell hat keine gelernten Werte. Sie kann die Kennzahlen deshalb auch auf allen 1.416 Standorten berechnen, das wäre ein stabilerer Vergleich. Voraussetzung ist, dass die Regeln nicht an den Testhäusern abgestimmt wurden.

## 5. Einschränkungen

1. **Kleiner Testteil.** Bei 295 Häusern schwanken Kennzahlen um etwa ±6 Prozentpunkte. Einzelne Zahlen sollten nicht überbewertet werden.
2. **Zielgröße teilweise künstlich.** Das Label teilt am Median, mitten in der dichtesten Stelle der Verteilung. Dazu kommen kleine Nenner (siehe Befund der deskriptiven Analyse). Das Label enthält dadurch viel Zufall und ist für jedes Modell schwer zu treffen.
3. **Code H** wird nur in 6 von 16 Ländern vergeben (siehe `befund.md`). Das beeinflusst Label und Bundesland-Merkmal gleichzeitig.
4. **Nur diese Merkmale.** Andere Eigenschaften der Häuser (Fachabteilungen, Fallzahlen, Leistungsspektrum) sind nicht enthalten, und es kann sein, dass dort mehr Information liegt.
5. **Selektion:** Nur Häuser mit mindestens 5 bewertbaren QI (mittelgroße und große Häuser) sind enthalten.

## 6. Fazit

Der Entscheidungsbaum bestätigt den Befund der deskriptiven Analyse: **Die erfassten Merkmale tragen kaum etwas zur Unterscheidung von Häusern mit vielen und wenigen Auffälligkeiten bei.** Weder ein flacher Baum noch ein Random Forest kommen über das Niveau des Zufalls hinaus. Das ist ein gültiges Ergebnis und kein Fehler der Methode. Ein Risikorechner würde mehr versprechen, als die Daten hergeben, und sollte deshalb nur als Demonstration mit klarem Hinweis gezeigt werden.

## 7. Offene Punkte

- Kollegin bitten, ihre Kennzahlen auch auf allen 1.416 Standorten zu berechnen (und ob die Regeln vor dem Blick auf die Testhäuser festgelegt wurden).
- Optional: Permutationswichtigkeit (welche Merkmale tragen überhaupt etwas) und Abbildung des Baums für die Präsentation.
- Dem Streamlit-Kollegen mitteilen, dass ein Risikorechner kaum Vorhersagekraft hat.
- Entscheidungslog: E20 (Fortbildungsquote) eintragen, Team-Aufteilung als Entscheidung dokumentieren.
