import pandas as pd
import random

CARRIERS = ["Maersk", "MSC", "CMA CGM", "Hapag-Lloyd", "OOCL",
            "Evergreen", "Yang Ming", "ONE", "PIL", "ZIM"]

ROUTES = ["Hamburg → Kopenhagen", "Rotterdam → Oslo", "Kiel → Göteborg",
          "Bremerhaven → Helsinki", "Antwerpen → Stockholm"]


def carrier_summary() -> pd.DataFrame:
    """Gibt eine Zusammenfassung der Carrier-Performance zurück.

    Enthält pro Carrier die durchschnittliche Verspätung,
    Pünktlichkeitsquote und Anzahl der Fahrten.
    """
    return pd.DataFrame({
        "carrier":       CARRIERS,
        "avg_delay_min": [12, 34, 8, 52, 20, 15, 41, 27, 9, 60],
        "on_time_pct":   [94, 78, 97, 65, 88, 92, 73, 83, 96, 55],
        "trips":         [340, 280, 410, 190, 260, 310, 220, 270, 380, 150],
    })


def carrier_timeseries() -> pd.DataFrame:
    """Gibt monatliche Verspätungswerte pro Carrier zurück.

    Simuliert einen Zeitraum von 12 Monaten für jeden Carrier,
    um Trends über Zeit sichtbar zu machen.
    """
    random.seed(42)
    rows = []
    for carrier in CARRIERS:
        base = random.randint(5, 55)
        for month in range(1, 13):
            rows.append({
                "carrier": carrier,
                "month":   month,
                "delay":   max(0, base + random.randint(-10, 10)),
            })
    return pd.DataFrame(rows)


def carrier_delay_distribution() -> pd.DataFrame:
    """Gibt die Verteilung der Verspätungen pro Carrier zurück.

    Jede Zeile repräsentiert eine einzelne Fahrt mit der
    tatsächlichen Verspätung in Minuten.
    """
    random.seed(7)
    rows = []
    for carrier in CARRIERS:
        base = random.randint(5, 55)
        for _ in range(100):
            rows.append({
                "carrier": carrier,
                "delay":   max(0, base + random.randint(-20, 40)),
            })
    return pd.DataFrame(rows)


def carrier_routes() -> pd.DataFrame:
    """Gibt Verspätungen aufgeschlüsselt nach Route und Carrier zurück.

    Ermöglicht die Identifikation von Problemrouten pro Carrier.
    """
    random.seed(3)
    rows = []
    for carrier in CARRIERS:
        for route in ROUTES:
            rows.append({
                "carrier":     carrier,
                "route":       route,
                "avg_delay":   random.randint(0, 80),
                "trips":       random.randint(10, 100),
            })
    return pd.DataFrame(rows)


def ship_positions() -> pd.DataFrame:
    """Gibt simulierte AIS-Schiffspositionen in der Nordsee zurück.

    Enthält Koordinaten, Geschwindigkeit und Schiffsname
    für die kartografische Darstellung.
    """
    random.seed(42)
    return pd.DataFrame([
        {
            "lat":    55 + random.uniform(-3, 5),
            "lon":    8  + random.uniform(-5, 10),
            "speed":  round(random.uniform(0, 22), 1),
            "vessel": f"Vessel-{i:03d}",
        }
        for i in range(80)
    ])


def raw_ais_records() -> pd.DataFrame:
    """Gibt rohe AIS-Datensätze zurück.

    Simuliert den unverarbeiteten Zustand der Daten aus S3,
    inklusive Carrier, Route, Zeiten und berechneter Verspätung.
    """
    random.seed(99)
    rows = []
    for i in range(200):
        carrier  = random.choice(CARRIERS)
        route    = random.choice(ROUTES)
        delay    = random.randint(-5, 120)
        rows.append({
            "fahrt_id":        f"V{i:04d}",
            "carrier":         carrier,
            "route":           route,
            "geplant_ankunft": f"2024-{random.randint(1,12):02d}-{random.randint(1,28):02d} 08:00",
            "actual_ankunft":  f"2024-{random.randint(1,12):02d}-{random.randint(1,28):02d} 08:00",
            "delay_min":       delay,
            "status":          "Pünktlich" if delay <= 10 else "Verspätet",
        })
    return pd.DataFrame(rows) 