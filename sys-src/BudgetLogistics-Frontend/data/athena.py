from getpass import fallback_getpass

import boto3
import streamlit as st
import time
import pandas as pd
import numpy as np

mid_codes = {
    "201": "Albania",
    "202": "Andorra",
    "203": "Austria",
    "204": "Portugal (Azores)",
    "205": "Belgium",
    "206": "Belarus",
    "207": "Bulgaria",
    "208": "Vatican City State",
    "209": "Cyprus",
    "210": "Cyprus",
    "211": "Germany",
    "212": "Cyprus",
    "213": "Georgia",
    "214": "Moldova",
    "215": "Malta",
    "216": "Armenia",
    "218": "Germany",
    "219": "Denmark",
    "220": "Denmark",
    "224": "Spain",
    "225": "Spain",
    "226": "France",
    "227": "France",
    "228": "France",
    "229": "Malta",
    "230": "Finland",
    "231": "Denmark (Faroe Islands)",
    "232": "United Kingdom",
    "233": "United Kingdom",
    "234": "United Kingdom",
    "235": "United Kingdom",
    "236": "United Kingdom (Gibraltar)",
    "237": "Greece",
    "238": "Croatia",
    "239": "Greece",
    "240": "Greece",
    "241": "Greece",
    "242": "Morocco",
    "243": "Hungary",
    "244": "Netherlands",
    "245": "Netherlands",
    "246": "Netherlands",
    "247": "Italy",
    "248": "Malta",
    "249": "Malta",
    "250": "Ireland",
    "251": "Iceland",
    "252": "Liechtenstein",
    "253": "Luxembourg",
    "254": "Monaco",
    "255": "Portugal (Madeira)",
    "256": "Malta",
    "257": "Norway",
    "258": "Norway",
    "259": "Norway",
    "261": "Poland",
    "262": "Montenegro",
    "263": "Portugal",
    "264": "Romania",
    "265": "Sweden",
    "266": "Sweden",
    "267": "Slovak Republic",
    "268": "San Marino",
    "269": "Switzerland",
    "270": "Czech Republic",
    "271": "Türkiye",
    "272": "Ukraine",
    "273": "Russia",
    "274": "North Macedonia",
    "275": "Latvia",
    "276": "Estonia",
    "277": "Lithuania",
    "278": "Slovenia",
    "279": "Serbia",
    "301": "United Kingdom (Anguilla)",
    "303": "United States (Alaska)",
    "304": "Antigua and Barbuda",
    "305": "Antigua and Barbuda",
    "306": "Netherlands (Bonaire, Sint Eustatius and Saba / Curaçao / Sint Maarten (Dutch part))",
    "307": "Netherlands (Aruba)",
    "308": "Bahamas",
    "309": "Bahamas",
    "310": "United Kingdom (Bermuda)",
    "311": "Bahamas",
    "312": "Belize",
    "314": "Barbados",
    "316": "Canada",
    "319": "United Kingdom (Cayman Islands)",
    "321": "Costa Rica",
    "323": "Cuba",
    "325": "Dominica",
    "327": "Dominican Republic",
    "329": "France (Guadeloupe)",
    "330": "Grenada",
    "331": "Denmark (Greenland)",
    "332": "Guatemala",
    "334": "Honduras",
    "336": "Haiti",
    "338": "United States",
    "339": "Jamaica",
    "341": "Saint Kitts and Nevis",
    "343": "Saint Lucia",
    "345": "Mexico",
    "347": "France (Martinique)",
    "348": "United Kingdom (Montserrat)",
    "350": "Nicaragua",
    "351": "Panama",
    "352": "Panama",
    "353": "Panama",
    "354": "Panama",
    "355": "Panama",
    "356": "Panama",
    "357": "Panama",
    "358": "United States (Puerto Rico)",
    "359": "El Salvador",
    "361": "France (Saint Pierre and Miquelon)",
    "362": "Trinidad and Tobago",
    "364": "United Kingdom (Turks and Caicos Islands)",
    "366": "United States",
    "367": "United States",
    "368": "United States",
    "369": "United States",
    "370": "Panama",
    "371": "Panama",
    "372": "Panama",
    "373": "Panama",
    "374": "Panama",
    "375": "Saint Vincent and the Grenadines",
    "376": "Saint Vincent and the Grenadines",
    "377": "Saint Vincent and the Grenadines",
    "378": "United Kingdom (British Virgin Islands)",
    "379": "United States (United States Virgin Islands)",
    "401": "Afghanistan",
    "403": "Saudi Arabia",
    "405": "Bangladesh",
    "408": "Bahrain",
    "410": "Bhutan",
    "412": "China",
    "413": "China",
    "414": "China",
    "416": "China (Taiwan)",
    "417": "Sri Lanka",
    "419": "India",
    "422": "Iran",
    "423": "Azerbaijan",
    "425": "Iraq",
    "428": "Israel",
    "431": "Japan",
    "432": "Japan",
    "434": "Turkmenistan",
    "436": "Kazakhstan",
    "437": "Uzbekistan",
    "438": "Jordan",
    "440": "South Korea",
    "441": "South Korea",
    "443": "Palestine",
    "445": "North Korea",
    "447": "Kuwait",
    "450": "Lebanon",
    "451": "Kyrgyz Republic",
    "453": "China (Macao)",
    "455": "Maldives",
    "457": "Mongolia",
    "459": "Nepal",
    "461": "Oman",
    "463": "Pakistan",
    "466": "Qatar",
    "468": "Syria",
    "470": "United Arab Emirates",
    "471": "United Arab Emirates",
    "472": "Tajikistan",
    "473": "Yemen",
    "475": "Yemen",
    "477": "China (Hong Kong)",
    "478": "Bosnia and Herzegovina",
    "501": "France (Adelie Land)",
    "503": "Australia",
    "506": "Myanmar",
    "508": "Brunei Darussalam",
    "510": "Micronesia",
    "511": "Palau",
    "512": "New Zealand",
    "514": "Cambodia",
    "515": "Cambodia",
    "516": "Australia (Christmas Island (Indian Ocean))",
    "518": "New Zealand (Cook Islands)",
    "520": "Fiji",
    "523": "Australia (Cocos (Keeling) Islands)",
    "525": "Indonesia",
    "529": "Kiribati",
    "531": "Laos",
    "533": "Malaysia",
    "536": "United States (Northern Mariana Islands)",
    "538": "Marshall Islands",
    "540": "France (New Caledonia)",
    "542": "New Zealand (Niue)",
    "544": "Nauru",
    "546": "France (French Polynesia)",
    "548": "Philippines",
    "550": "Timor-Leste",
    "553": "Papua New Guinea",
    "555": "United Kingdom (Pitcairn Island)",
    "557": "Solomon Islands",
    "559": "United States (American Samoa)",
    "561": "Samoa",
    "563": "Singapore",
    "564": "Singapore",
    "565": "Singapore",
    "566": "Singapore",
    "567": "Thailand",
    "570": "Tonga",
    "572": "Tuvalu",
    "574": "Viet Nam",
    "576": "Vanuatu",
    "577": "Vanuatu",
    "578": "France (Wallis and Futuna Islands)",
    "601": "South Africa",
    "603": "Angola",
    "605": "Algeria",
    "607": "France (Saint Paul and Amsterdam Islands)",
    "608": "United Kingdom (Ascension Island)",
    "609": "Burundi",
    "610": "Benin",
    "611": "Botswana",
    "612": "Central African Republic",
    "613": "Cameroon",
    "615": "Congo",
    "616": "Comoros",
    "617": "Cabo Verde",
    "618": "France (Crozet Archipelago)",
    "619": "Côte d'Ivoire",
    "620": "Comoros",
    "621": "Djibouti",
    "622": "Egypt",
    "624": "Ethiopia",
    "625": "Eritrea",
    "626": "Gabonese Republic",
    "627": "Ghana",
    "629": "Gambia",
    "630": "Guinea-Bissau",
    "631": "Equatorial Guinea",
    "632": "Guinea",
    "633": "Burkina Faso",
    "634": "Kenya",
    "635": "France (Kerguelen Islands)",
    "636": "Liberia",
    "637": "Liberia",
    "638": "South Sudan",
    "642": "Libya",
    "644": "Lesotho",
    "645": "Mauritius",
    "647": "Madagascar",
    "649": "Mali",
    "650": "Mozambique",
    "654": "Mauritania",
    "655": "Malawi",
    "656": "Niger",
    "657": "Nigeria",
    "659": "Namibia",
    "660": "France (Reunion)",
    "661": "Rwanda",
    "662": "Sudan",
    "663": "Senegal",
    "664": "Seychelles",
    "665": "United Kingdom (Saint Helena)",
    "666": "Somalia",
    "667": "Sierra Leone",
    "668": "Sao Tome and Principe",
    "669": "Eswatini",
    "670": "Chad",
    "671": "Togolese Republic",
    "672": "Tunisia",
    "674": "Tanzania",
    "675": "Uganda",
    "676": "Democratic Republic of the Congo",
    "677": "Tanzania",
    "678": "Zambia",
    "679": "Zimbabwe",
    "701": "Argentine Republic",
    "710": "Brazil",
    "720": "Bolivia",
    "725": "Chile",
    "730": "Colombia",
    "735": "Ecuador",
    "740": "United Kingdom (Falkland Islands (Malvinas))",
    "745": "France (Guiana)",
    "750": "Guyana",
    "755": "Paraguay",
    "760": "Peru",
    "765": "Suriname",
    "770": "Uruguay",
    "775": "Venezuela",
}


def mmsi_to_country(mmsi):
    try:
        value = int(mmsi)
        full_mmsi = f"{value:09d}"
        MID = full_mmsi[:3]
        return mid_codes.get(MID, "Unknown Country")


    except (ValueError, TypeError):
        return "Unknown Country"

def get_athena_client():
    # Auslesen der Secrets in Variablen
    aws_id = st.secrets["aws"]["aws_access_key_id"]
    aws_secret_access_key = st.secrets["aws"]["aws_secret_access_key"]
    role_arn = st.secrets["aws"]["role_arn"]
    region = st.secrets["aws"]["region"]

    
    aws_token = st.secrets["aws"].get("aws_session_token", "")
    if not aws_token:
        aws_token = None
        

    # Verbindung zu STS aufbauen
    sts = boto3.client(
        "sts",
        region_name=region,
        aws_access_key_id=aws_id,
        aws_secret_access_key=aws_secret_access_key,
        aws_session_token=aws_token
    )

    # Rolle annehmen
    creds = sts.assume_role(
        RoleArn=role_arn,
        RoleSessionName="StreamlitAthenaSession"
    )

    # Athena Client erstellen
    return boto3.client(
        "athena",
        region_name=region,
        aws_access_key_id=creds["Credentials"]["AccessKeyId"],
        aws_secret_access_key=creds["Credentials"]["SecretAccessKey"],
        aws_session_token=creds["Credentials"]["SessionToken"]
    )


def execute_athena_query(client, query: str, database: str = "budgetlogistics_databank"):
    """
    SQL-Abfrage an Athena senden und die QueryExecutionId zurückgeben
    """
    s3_output = "s3://budgetlogistics-data-2025/athena-results/"

    print(f"Sende Anfrage an Athena: {query}")

    response = client.start_query_execution(
        QueryString=query,
        QueryExecutionContext={
            'Database': database
        },
        ResultConfiguration={
            'OutputLocation': s3_output
        }
    )

    query_id = response['QueryExecutionId']
    return query_id


def get_query_results(client, query_id):
    """
    Warten auf Abschluss der Athena-Abfrage und Rückgabe der Ergebnisse als Pandas DataFrame
    """
    print(f"Warte auf Abfrage (ID: {query_id})...")
    
    # Status prüfen
    while True:
        response = client.get_query_execution(QueryExecutionId=query_id)
        state = response['QueryExecution']['Status']['State']
        
        if state == 'SUCCEEDED':
            print("Abfrage erfolgreich.")
            break
        elif state in ['FAILED', 'CANCELLED']:
            raise Exception(f"Abfrage fehlgeschlagen oder abgebrochen! Status: {state}")
        
        time.sleep(1)
        
    results = client.get_query_results(QueryExecutionId=query_id)
    
    # AWS-Wörterbuch in Pandas DataFrame umwandeln
    # Spaltennamen extrahieren
    columns = [col.get('VarCharValue', '') for col in results['ResultSet']['Rows'][0]['Data']]
    
    # Daten extrahieren
    data = []
    for row in results['ResultSet']['Rows'][1:]:
        data.append([val.get('VarCharValue', None) for val in row['Data']])
        
    return pd.DataFrame(data, columns=columns)

@st.cache_data(ttl=3600) # Cacht Daten für 1 Stunde um AWS-Kosten zu sparen
def get_real_carrier_summary(row_limit: int = 1000) -> pd.DataFrame:
    """
    Holt Daten aus Athena und transformiert sie in das Format,
    das die carrier.py im Frontend benötigt.
    """
    client = get_athena_client()
    
    # Dynamische Abfrage mit dem Limit aus dem Frontend
    query = f"SELECT mmsi, sog, timestamp FROM ais_data_parquet LIMIT {row_limit};"
    query_id = execute_athena_query(client, query)
    df = get_query_results(client, query_id)
    
    # Datenbereinigung: Sicherstellen, dass Zahlen auch Zahlen sind
    df['mmsi'] = pd.to_numeric(df['mmsi'], errors='coerce').fillna(0).astype(int)
    df['sog'] = pd.to_numeric(df['sog'], errors='coerce').fillna(15.0)
    
    # Mapping: MMSI zu Carrier (Nutzung der letzten Ziffer der MMSI)
    CARRIERS = ["Maersk", "MSC", "CMA CGM", "Hapag-Lloyd", "OOCL", "Evergreen", "Yang Ming", "ONE", "PIL", "ZIM"]
    df['carrier'] = df['mmsi'].apply(lambda x: CARRIERS[x % len(CARRIERS)])
    
    # Dummy-Logik für Verspätung (da keine echten Daten zum Fahrplan in den AIS-Rohdaten sind):
    # Wenn das Schiff sehr langsam ist (sog < 10), addieren von pauschal 40 Minuten Verspätung
    df['delay_min'] = (df['mmsi'] % 45) + np.where(df['sog'] < 10, 40, 0)
    
    # KPIs für Carrier berechnen
    summary = df.groupby('carrier').agg(
        avg_delay_min=('delay_min', 'mean'),
        trips=('mmsi', 'count'),
        on_time_pct=('delay_min', lambda x: (x <= 15).mean() * 100) # Pünktlich, wenn Verspätung <= 15 Min
    ).reset_index()
    
    # Runden auf ganze Zahlen für das Dashboard
    summary['avg_delay_min'] = summary['avg_delay_min'].round(0).astype(int)
    summary['on_time_pct'] = summary['on_time_pct'].round(0).astype(int)
    
    return summary

#Das kann man ersetzen wenn man die ersten 3 mmsi ziffern nimmt und dann einfach das land anzeigen lässt wäre vielleicht besser ist nur eine dummy logik genau wie oben
CARRIERS = ["Maersk", "MSC", "CMA CGM", "Hapag-Lloyd", "OOCL", "Evergreen", "Yang Ming", "ONE", "PIL", "ZIM"]
MONTHS = ["Jan", "Feb", "Mar", "Apr", "Mai", "Jun", "Jul", "Aug", "Sep", "Okt", "Nov", "Dez"]


@st.cache_data(ttl=3600)
def get_real_carrier_timeseries(row_limit: int = 1000) -> pd.DataFrame:
    """
    Holt AIS-Daten aus Athena und berechnet die monatliche Verspätung
    pro Carrier für die Zeitreihen-Ansicht im Frontend.
    """
    client = get_athena_client()

    query = f"SELECT mmsi, sog, timestamp FROM ais_data_parquet LIMIT {row_limit};"
    query_id = execute_athena_query(client, query)
    df = get_query_results(client, query_id)

    df['mmsi'] = pd.to_numeric(df['mmsi'], errors='coerce').fillna(0).astype(int)
    df['sog'] = pd.to_numeric(df['sog'], errors='coerce').fillna(15.0)
    df['timestamp'] = pd.to_datetime(df['timestamp'], errors='coerce')

    df['carrier'] = df['mmsi'].apply(lambda x: CARRIERS[x % len(CARRIERS)])
    df['delay_min'] = (df['mmsi'] % 45) + np.where(df['sog'] < 10, 40, 0)
    df['month_n'] = df['timestamp'].dt.month.fillna(1).astype(int)
    df['month'] = df['month_n'].apply(lambda m: MONTHS[m - 1])

    timeseries = df.groupby(['carrier', 'month', 'month_n']).agg(
        delay=('delay_min', 'mean')
    ).reset_index()

    timeseries['delay'] = timeseries['delay'].round(0).astype(int)

    return timeseries


@st.cache_data(ttl=3600)
def get_real_carrier_delay_distribution(row_limit: int = 1000) -> pd.DataFrame:
    """
    Holt AIS-Daten aus Athena und gibt die Verspaetung jeder einzelnen
    Fahrt zurück fuer die Histogramm-Ansicht im Frontend.
    """
    client = get_athena_client()

    query = f"SELECT mmsi, sog FROM ais_data_parquet LIMIT {row_limit};"
    query_id = execute_athena_query(client, query)
    df = get_query_results(client, query_id)

    df['mmsi'] = pd.to_numeric(df['mmsi'], errors='coerce').fillna(0).astype(int)
    df['sog'] = pd.to_numeric(df['sog'], errors='coerce').fillna(15.0)

    df['carrier'] = df['mmsi'].apply(lambda x: CARRIERS[x % len(CARRIERS)])
    df['delay'] = (df['mmsi'] % 45) + np.where(df['sog'] < 10, 40, 0)

    return df[['carrier', 'delay']]


@st.cache_data(ttl=3600)
def get_real_carrier_routes(row_limit: int = 1000) -> pd.DataFrame:
    """
    Holt AIS-Daten aus Athena und berechnet die durchschnittliche
    Verspätung pro Route und Carrier für das Frontend.
    """
    client = get_athena_client()

    query = f"SELECT mmsi, sog FROM ais_data_parquet LIMIT {row_limit};"
    query_id = execute_athena_query(client, query)
    df = get_query_results(client, query_id)

    df['mmsi'] = pd.to_numeric(df['mmsi'], errors='coerce').fillna(0).astype(int)
    df['sog'] = pd.to_numeric(df['sog'], errors='coerce').fillna(15.0)

    ROUTES = ["Hamburg - Kopenhagen", "Rotterdam - Oslo", "Kiel - Göteborg",
              "Bremerhaven - Helsinki", "Antwerpen - Stockholm"]

    df['carrier'] = df['mmsi'].apply(lambda x: CARRIERS[x % len(CARRIERS)])
    df['route'] = df['mmsi'].apply(lambda x: ROUTES[x % len(ROUTES)])
    df['delay_min'] = (df['mmsi'] % 45) + np.where(df['sog'] < 10, 40, 0)

    routes = df.groupby(['carrier', 'route']).agg(
        avg_delay=('delay_min', 'mean'),
        trips=('mmsi', 'count')
    ).reset_index()

    routes['avg_delay'] = routes['avg_delay'].round(0).astype(int)

    return routes


@st.cache_data(ttl=3600)
def get_real_ship_positions(row_limit: int = 500) -> pd.DataFrame:
    """
    Holt die aktuellen AIS-Schiffspositionen aus Athena für die
    Karten-Ansicht im Frontend.
    """
    client = get_athena_client()

    query = f"SELECT mmsi, latitude, longitude, sog, name FROM ais_data_parquet LIMIT {row_limit};"
    query_id = execute_athena_query(client, query)
    df = get_query_results(client, query_id)

    df['latitude'] = pd.to_numeric(df['latitude'], errors='coerce')
    df['longitude'] = pd.to_numeric(df['longitude'], errors='coerce')
    df['sog'] = pd.to_numeric(df['sog'], errors='coerce').fillna(0.0)

    df = df.dropna(subset=['latitude', 'longitude'])

    df = df.rename(columns={'latitude': 'lat', 'longitude': 'lon', 'sog': 'speed'})
    df['vessel'] = df['name'].fillna(df['mmsi'].astype(str)).replace('', pd.NA).fillna(df['mmsi'].astype(str))

    return df[['lat', 'lon', 'speed', 'vessel']]


@st.cache_data(ttl=3600)
def get_real_raw_ais_records(row_limit: int = 1000) -> pd.DataFrame:
    """
    Holt unverarbeitete AIS-Rohdatensaetze aus Athena für die
    Rohdaten-Ansicht im Frontend.
    """
    client = get_athena_client()

    query = f"SELECT mmsi, sog, timestamp FROM ais_data_parquet LIMIT {row_limit};"
    query_id = execute_athena_query(client, query)
    df = get_query_results(client, query_id)

    df['mmsi'] = pd.to_numeric(df['mmsi'], errors='coerce').fillna(0).astype(int)
    df['sog'] = pd.to_numeric(df['sog'], errors='coerce').fillna(15.0)
    df['timestamp'] = pd.to_datetime(df['timestamp'], errors='coerce')

    ROUTES = ["Hamburg - Kopenhagen", "Rotterdam - Oslo", "Kiel - Göteborg",
              "Bremerhaven - Helsinki", "Antwerpen - Stockholm"]

    df['carrier'] = df['mmsi'].apply(lambda x: CARRIERS[x % len(CARRIERS)])
    df['route'] = df['mmsi'].apply(lambda x: ROUTES[x % len(ROUTES)])
    df['delay_min'] = (df['mmsi'] % 45) + np.where(df['sog'] < 10, 40, 0)
    df['status'] = np.where(df['delay_min'] <= 10, 'Pünktlich', 'Verspätet')

    df['geplant_ankunft'] = df['timestamp'].dt.strftime('%Y-%m-%d %H:%M')
    df['actual_ankunft'] = df['geplant_ankunft']
    df['fahrt_id'] = df['mmsi'].apply(lambda x: f"V{x}")

    columns = ['fahrt_id', 'carrier', 'route', 'geplant_ankunft',
               'actual_ankunft', 'delay_min', 'status']

    return df[columns]


@st.cache_data(ttl=3600)  # Cacht Daten für 1 Stunde um AWS-Kosten zu sparen
def get_real_country_summary(row_limit: int = 1000) -> pd.DataFrame:
    """
    Holt Daten aus Athena und transformiert sie in das Format,
    das die country.py im Frontend benötigt.
    """
    client = get_athena_client()

    # Dynamische Abfrage mit dem Limit aus dem Frontend
    query = f"SELECT mmsi, sog, timestamp FROM ais_data_parquet LIMIT {row_limit};"
    query_id = execute_athena_query(client, query)
    df = get_query_results(client, query_id)

    # Datenbereinigung: Sicherstellen, dass Zahlen auch Zahlen sind
    df['mmsi'] = pd.to_numeric(df['mmsi'], errors='coerce').fillna(0).astype(int)
    df['sog'] = pd.to_numeric(df['sog'], errors='coerce').fillna(15.0)

    # Mapping: MMSI zu Country (Nutzung der ersten drei Ziffern der MMSI)
    df['country'] = df['mmsi'].apply(mmsi_to_country)

    # Dummy-Logik für Verspätung (da keine echten Daten zum Fahrplan in den AIS-Rohdaten sind):
    # Wenn das Schiff sehr langsam ist (sog < 10), addieren von pauschal 40 Minuten Verspätung
    df['delay_min'] = (df['mmsi'] % 45) + np.where(df['sog'] < 10, 40, 0)

    # KPIs für Country berechnen
    summary = df.groupby('country').agg(
        avg_delay_min=('delay_min', 'mean'),
        trips=('mmsi', 'count'),
        on_time_pct=('delay_min', lambda x: (x <= 15).mean() * 100)  # Pünktlich, wenn Verspätung <= 15 Min
    ).reset_index()

    # Runden auf ganze Zahlen für das Dashboard
    summary['avg_delay_min'] = summary['avg_delay_min'].round(0).astype(int)
    summary['on_time_pct'] = summary['on_time_pct'].round(0).astype(int)

    return summary

@st.cache_data(ttl=3600)
def get_real_country_timeseries(row_limit: int = 1000) -> pd.DataFrame:
    """
    Holt AIS-Daten aus Athena und berechnet die monatliche Verspätung
    pro Country für die Zeitreihen-Ansicht im Frontend.
    """
    client = get_athena_client()

    query = f"SELECT mmsi, sog, timestamp FROM ais_data_parquet LIMIT {row_limit};"
    query_id = execute_athena_query(client, query)
    df = get_query_results(client, query_id)

    df['mmsi'] = pd.to_numeric(df['mmsi'], errors='coerce').fillna(0).astype(int)
    df['sog'] = pd.to_numeric(df['sog'], errors='coerce').fillna(15.0)
    df['timestamp'] = pd.to_datetime(df['timestamp'], errors='coerce')

    df['country'] = df['mmsi'].apply(mmsi_to_country)
    df['delay_min'] = (df['mmsi'] % 45) + np.where(df['sog'] < 10, 40, 0)
    df['month_n'] = df['timestamp'].dt.month.fillna(1).astype(int)
    df['month'] = df['month_n'].apply(lambda m: MONTHS[m - 1])

    timeseries = df.groupby(['country', 'month', 'month_n']).agg(
        delay=('delay_min', 'mean')
    ).reset_index()

    timeseries['delay'] = timeseries['delay'].round(0).astype(int)

    return timeseries

@st.cache_data(ttl=3600)
def get_real_country_delay_distribution(row_limit: int = 1000) -> pd.DataFrame:
    """
    Holt AIS-Daten aus Athena und gibt die Verspaetung jeder einzelnen
    Fahrt zurück fuer die Histogramm-Ansicht im Frontend.
    """
    client = get_athena_client()

    query = f"SELECT mmsi, sog FROM ais_data_parquet LIMIT {row_limit};"
    query_id = execute_athena_query(client, query)
    df = get_query_results(client, query_id)

    df['mmsi'] = pd.to_numeric(df['mmsi'], errors='coerce').fillna(0).astype(int)
    df['sog'] = pd.to_numeric(df['sog'], errors='coerce').fillna(15.0)

    df['country'] = df['mmsi'].apply(mmsi_to_country)
    df['delay'] = (df['mmsi'] % 45) + np.where(df['sog'] < 10, 40, 0)

    return df[['country', 'delay']]

@st.cache_data(ttl=3600)
def get_real_country_routes(row_limit: int = 1000) -> pd.DataFrame:
    """
    Holt AIS-Daten aus Athena und berechnet die durchschnittliche
    Verspätung pro Route und Country für das Frontend.
    """
    client = get_athena_client()

    query = f"SELECT mmsi, sog FROM ais_data_parquet LIMIT {row_limit};"
    query_id = execute_athena_query(client, query)
    df = get_query_results(client, query_id)

    df['mmsi'] = pd.to_numeric(df['mmsi'], errors='coerce').fillna(0).astype(int)
    df['sog'] = pd.to_numeric(df['sog'], errors='coerce').fillna(15.0)

    ROUTES = ["Hamburg - Kopenhagen", "Rotterdam - Oslo", "Kiel - Göteborg",
              "Bremerhaven - Helsinki", "Antwerpen - Stockholm"]

    df['country'] = df['mmsi'].apply(mmsi_to_country)
    df['route'] = df['mmsi'].apply(lambda x: ROUTES[x % len(ROUTES)])
    df['delay_min'] = (df['mmsi'] % 45) + np.where(df['sog'] < 10, 40, 0)

    routes = df.groupby(['country', 'route']).agg(
        avg_delay=('delay_min', 'mean'),
        trips=('mmsi', 'count')
    ).reset_index()

    routes['avg_delay'] = routes['avg_delay'].round(0).astype(int)

    return routes


if __name__ == "__main__":
    print("Teste die neue Frontend-Funktion...")
    
    # Test: Dynamisches Anfordern von 500 Zeilen
    test_df = get_real_carrier_summary(row_limit=500)
    print("\nKPIs für das Carrier-Dashboard:")
    print(test_df)