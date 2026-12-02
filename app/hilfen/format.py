# Deutsche Zahlenformate für Anzeigen


def zahl(wert):
    # 1416 -> 1.416
    return f"{wert:,.0f}".replace(",", ".")


def komma(wert, stellen=2):
    # 0.33 -> 0,33
    return f"{wert:.{stellen}f}".replace(".", ",")


def prozent(wert, stellen=1):
    # 0.497 -> 49,7 %
    return f"{wert * 100:.{stellen}f} %".replace(".", ",")
