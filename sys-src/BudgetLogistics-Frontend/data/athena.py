import boto3
import streamlit as st
import time
import pandas as pd
import numpy as np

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

if __name__ == "__main__":
    print("Teste die neue Frontend-Funktion...")
    
    # Test: Dynamisches Anfordern von 500 Zeilen
    test_df = get_real_carrier_summary(row_limit=500)
    print("\nKPIs für das Carrier-Dashboard:")
    print(test_df)