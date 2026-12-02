# Befund: Fachbereich und Zielgröße (Zusatzanalyse)

Autor: Philipp · Stand: 24.11.2026 · Notebooks: `analyse/philipp/03_fachbereich.ipynb`, `analyse/philipp/04_fachbereich_modell.ipynb` · Abbildung: `reports/abbildungen/11_quote_je_leistungsbereich.html`

## 1. Kurzfassung

- Die Quote auffälliger Qualitätsindikatoren (QI) unterscheidet sich **stark nach Leistungsbereich**: von 1,7 % bis 12,7 %. Das gilt für einzelne QI.
- **Auf Hausebene ist der Effekt deutlich kleiner.** Nur ein Bereich (Hüft-Erstimplantation) trennt die Häuser klar. Der Indikatoren-Mix eines Hauses erklärt insgesamt nur etwa 2 % der Unterschiede zwischen den Häusern, bei Häusern mit mindestens 20 QI gibt es einen schwachen, gesicherten Zusammenhang (Spearman 0,14).
- **Rechnet man den Fachmix heraus, bleiben die Unterschiede nach Bundesland und Uniklinik bestehen.** Sie sind also kein Nebeneffekt des Leistungsspektrums.
- Als Merkmale im Modell **verbessern Leistungsbereich und Indikatoren-Mix die Vorhersage höchstens minimal** (AUC +0,02, im Bereich der Schwankung).
- Ein früheres, sehr gutes Modellergebnis (AUC 0,60) war ein **Rechenfehler** (Datenleck). Es ist in dieser Auswertung nicht enthalten, siehe Abschnitt 4.

## 2. Frage und Vorgehen

**Frage (Anregung des Betreuers):** Hängt die Zielgröße davon ab, welche Fachrichtung bzw. welche Leistungsbereiche ein Haus hat, etwa weil dort andere oder strengere Qualitätsanforderungen gelten?

**Was ein „auffälliger" QI ist:** Ein QI ist eine Messzahl mit Referenzbereich. Liegt das Ergebnis außerhalb, ist es rechnerisch auffällig, danach folgt der Strukturierte Dialog. Wir zählen die Codes H, A und U als auffällig (Zielgröße unverändert). Die QI sind zum großen Teil Prozess- und Ergebnisindikatoren, zum Beispiel schwere Druckgeschwüre, Messung der Atemfrequenz bei Aufnahme, lange Wartezeit vor der Operation, Komplikationen nach Hüft-OP. Es geht nicht um Ausstattung oder Sauberkeit.

**Vorgehen:**
1. Quote auffälliger QI je Leistungsbereich (einzelne QI als Einheit).
2. Auf Hausebene: Hat ein Haus einen bestimmten Leistungsbereich, und liegt es dann häufiger im Label 1?
3. „Erwartete Quote" je Haus: Für jeden QI des Hauses die Quote der **übrigen** Häuser bei genau diesem Indikator, gemittelt. Sie beschreibt, wie viele Auffälligkeiten der Indikatoren-Mix allein erwarten lässt.
4. Abweichung vom Erwarteten (tatsächlich minus erwartet) und ihr Zusammenhang mit den bisherigen Merkmalen.
5. Modell (Baum und Random Forest) mit den neuen Merkmalen, Kreuzvalidierung.

Datenbasis: die 1.416 Standorte mit Label, 76.695 bewertbare QI, 30 Leistungsbereiche, 190 Indikatoren. Die gemeinsame Analysetabelle und die Pipeline bleiben unverändert.

## 3. Ergebnisse

### 3.1 Quote je Leistungsbereich (Abbildung 11)

Gesamtquote (alle QI gepoolt): 6,4 %.

| Bereich | Quote | Häuser |
|---|---|---|
| Dekubitus (DEK) | 12,7 % | 1.391 |
| Brust-Operationen (MC) | 8,2 % | 586 |
| Früh- und Neugeborene (PM-NEO) | 8,2 % | 444 |
| Gynäkologische Operationen (GYN-OP) | 7,9 % | 962 |
| Karotis (KAROTIS) | 7,5 % | 591 |
| Lungenentzündung (CAP) | 7,2 % | 1.280 |
| Hüft-Erstimplantation / Hüftbruch (HGV-HEP / -OSFRAK) | je 7,1 % | 1.113 / 1.000 |
| Gallenblase (CHE) | 4,6 % | 1.049 |
| Knie-Endoprothesen (KEP) | 3,8 % | 968 |
| Herzkatheter (PCI) | 3,4 % | 968 |

- Die Spanne reicht von 1,7 % (Nierenlebendspende, sehr wenige QI) bis 12,7 %. Der Chi-Quadrat-Test über 25 Bereiche mit mindestens 200 QI ist hochsignifikant, der p-Wert ist aber zu optimistisch, weil die QI eines Hauses nicht unabhängig sind. Aussagekräftiger ist die Größe der Unterschiede.
- Seltene Bereiche (Transplantationen, unter 100 QI) schwanken zufällig und werden nicht gedeutet.

### 3.2 Leistungsbereich je Haus

Für 16 Bereiche mit jeweils mindestens 100 Häusern mit und ohne den Bereich wurde der Anteil Label 1 verglichen. Wegen der 16 Tests gilt die strengere Schwelle p < 0,003.

| Bereich | Label 1 mit / ohne | Differenz | p |
|---|---|---|---|
| Hüft-Erstimplantation (HGV-HEP) | 51,9 % / 41,6 % | +10,3 | 0,002 (gesichert) |
| Hüftbruch (HGV-OSFRAK) | 51,9 % / 44,5 % | +7,4 | 0,013 |
| Gynäkologische Operationen | 51,6 % / 45,8 % | +5,7 | 0,050 |
| Herzkatheter (PCI) | 49,4 % / 50,4 % | −1,1 | 0,75 |

- Nur die Hüft-Erstimplantation erreicht die strenge Schwelle. Die übrigen Bereiche zeigen höchstens Richtungen.
- Herzkatheter (niedrige QI-Quote) zeigt auf Hausebene keinen Zusammenhang, obwohl man ihn erwarten könnte. Häuser mit vielen Bereichen gleichen die Unterschiede untereinander aus.
- Offen bleibt, was „hat Hüft-Erstimplantation" misst. Häuser ohne diesen Bereich sind vermutlich andere Hausarten (spezialisiert oder kleiner).

### 3.3 Indikatoren-Mix (erwartete Quote)

- Die erwartete Quote streut kaum (Standardabweichung 0,011 gegenüber 0,072 bei der tatsächlichen Quote). Rechnerisch erklärt der Mix damit nur etwa 2 % der Streuung zwischen den Häusern.
- Über alle 1.416 Häuser ist kein Zusammenhang erkennbar (Spearman −0,001). Einzelne Häuser mit kleinen Nennern und extrem hoher Quote ziehen die Mittelwerte, der Median zeigt kein Muster.
- **Bei Häusern mit mindestens 20 bewertbaren QI (1.114 Häuser) gibt es einen Zusammenhang: Spearman 0,14 (p = 3 · 10⁻⁶).** Der Anteil Label 1 steigt über fünf gleich große Klassen der erwarteten Quote von 47,5 % auf 58,3 %.
- Die Grenze von 20 QI war eine vorher festgelegte Zusatzprüfung, weil bei wenigen QI der Zufall dominiert.
- Als alleiniges Merkmal trennt die erwartete Quote bei Häusern mit 20 bis 49 QI mit AUC 0,57 und bei 50 und mehr QI mit 0,55 (0,5 = Raten).

### 3.4 Abweichung vom Erwarteten

Betrachtet werden die 1.114 Häuser mit mindestens 20 QI. Die Abweichung ist tatsächliche minus erwartete Quote (positiv = mehr Auffälligkeiten, als der Mix erwarten lässt).

- **Uniklinik:** Median der Abweichung +0,8 Punkte gegenüber −0,5 Punkten bei den übrigen Häusern (70 Unikliniken). Der Zusammenhang wird mit der Abweichung nicht kleiner (Spearman 0,056 mit der Quote, 0,071 mit der Abweichung, p = 0,018). Der Uni-Effekt ist also nicht durch den Fachmix erklärt, bleibt bei der kleinen Gruppe aber ein Hinweis.
- **Bundesland:** Die Rangfolge ähnelt der aus der deskriptiven Analyse (Abbildung 8b). Oben Rheinland-Pfalz, Brandenburg, Mecklenburg-Vorpommern und Sachsen-Anhalt (Median +1,4 bis +1,6 Punkte über dem Erwarteten), unten Thüringen (−2,7), Bremen (−2,0), Hamburg, Sachsen, Schleswig-Holstein und Bayern (−1,1 bis −1,6). Kruskal-Test p < 0,00001. Der Unterschied zwischen den Ländern beträgt etwa 4 Prozentpunkte der Quote (Median der Quote: 5,7 %). Der Länderunterschied ist damit **kein** Fachmix-Artefakt. Er passt weiter zur Vermutung unterschiedlicher Praxis im Strukturierten Dialog (siehe `befund.md`, Abschnitt 4).
- **Größe und Personal:** Bei Häusern mit mindestens 20 QI hängt die Bettenzahl leicht negativ mit der Quote zusammen (Spearman −0,096, p = 0,001), Ärzte und Pflege pro Bett ebenfalls leicht negativ (−0,061 und −0,070). Bei den zehn Tests dieser Auswertung erreicht nur die Bettenzahl die strenge Schwelle von etwa 0,005. Betten, Ärzte und Pflege hängen untereinander zusammen, es sind keine drei unabhängigen Belege. Über alle Häuser gerechnet (Abschnitt 3 des Befunds zur deskriptiven Analyse) war der Zusammenhang praktisch null.

### 3.5 Modell mit Fachprofil-Merkmalen

Kreuzvalidierung (5-fach, dreimal wiederholt), Random Forest, AUC (0,5 = Raten):

| Merkmale | alle Häuser | mindestens 20 QI |
|---|---|---|
| Basislinie | 0,500 | 0,500 |
| bisherige Merkmale | 0,538 | 0,542 |
| + erwartete Quote | 0,538 | 0,545 |
| + Leistungsbereiche | 0,557 | 0,550 |
| + beides | 0,553 | 0,553 |

- Die Streuung zwischen den Durchläufen liegt bei etwa ±0,03. Der Gewinn durch die neuen Merkmale (höchstens +0,02) liegt innerhalb dieser Streuung.
- Beste Variante: Accuracy 0,546 gegenüber 0,503 bei der Basislinie (alle Häuser). Das ist schwach.
- Der Entscheidungsbaum (Tiefe 3) liegt bei AUC 0,50 bis 0,53 und damit auf Zufallsniveau.

## 4. Methodenhinweis: Warum die erste Modellauswertung verworfen wurde

Die erwartete Quote wurde zunächst „leave-one-out" berechnet (das eigene Haus wird aus der Vergleichsquote herausgerechnet). Für die Korrelationsanalysen ist das in Ordnung. Im Modell erzeugt es aber ein **Datenleck**: Ein Haus mit auffälligem QI bekommt immer eine minimal niedrigere erwartete Quote als ein Haus mit denselben Indikatoren ohne Auffälligkeit, und das Modell kann diesen Unterschied lesen. Es zeigte sich als AUC von 0,947 bei Häusern mit 5 bis 9 QI und als AUC der Quote allein von 0,265 (umgekehrt) in derselben Gruppe. Ohne leave-one-out liegt sie dort bei 0,49.

Im korrigierten Notebook wird die Vergleichsquote in jedem Kreuzvalidierungs-Durchlauf nur aus den Trainingshäusern berechnet, die Testhäuser gehen nie ein. Alle Modellwerte in diesem Befund stammen aus dieser Fassung.

## 5. Einschränkungen

1. **Die erwartete Quote ist kein unabhängiges Merkmal des Hauses.** Sie wird aus den Indikatoren abgeleitet, aus denen auch das Ziel entsteht. Sie beschreibt, wie das Ziel zustande kommt, und taugt nicht als Merkmal für eine Vorhersage von außen.
2. **Zusatzprüfungen mit Häusern ab 20 QI** sind eine Auswahl. Die Ergebnisse gelten für Häuser mit größerem Spektrum.
3. **Mehrere Tests.** Nur Hüft-Erstimplantation, Bundesland und die Bettenzahl in der Teilgruppe erreichen strenge Schwellen. Alles andere sind Hinweise.
4. **Uniklinik:** nur 70 bis 78 Häuser.
5. **Kleine Nenner und Rauschen im Label** (siehe `befund.md`) begrenzen jedes Modell.
6. **Fachabteilungen** (`FA.csv` und `Abt301.csv`) wurden nicht gesondert ausgewertet. Die Leistungsbereiche der Qualitätssicherung sind das genauere Maß, hängen aber eng damit zusammen.
7. **Referenzbereiche:** Ein Teil der Indikatoren hat einen relativen Bereich (z. B. 95. Perzentil), bei dem nur der auffällige Rand der Verteilung außerhalb liegt. Auffällig heißt dort „am schlechtesten Ende", nicht „verfehlt einen festen Standard". Die Zahl dieser Indikatoren wurde noch nicht ausgezählt.

## 6. Fazit

Der Hinweis des Betreuers trifft inhaltlich zu: Die Auffälligkeitsquote hängt vom Leistungsprofil ab, zum Teil stark. Auf Hausebene und in der Vorhersage bleibt der Effekt klein. Als Erklärung für die Unterschiede zwischen den Häusern reicht er nicht. **Bundesland und Uniklinik** bleiben die deutlichsten Unterschiede, auch nach Herausrechnen des Fachmixes.

## 7. Offene Punkte

- Anzahl der Indikatoren mit Perzentil-Bereich auszählen und im Befund ergänzen.
- Optional: AUC je einzelnem Merkmal als kurze Tabelle.
- Optional: Fachabteilungen aus `FA.csv` als Gruppen gegenüberstellen.
- Entscheidungslog: Zusatzanalyse Fachbereich (ohne Änderung der Pipeline) eintragen.
- Mit dem Team klären, ob die Ergebnisse (Bundesland und Uni nach Mix-Bereinigung) für den Abgleich relevant sind.
