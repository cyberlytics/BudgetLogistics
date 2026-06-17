import os
import datetime
import pandas as pd
from pathlib import Path
import client
import s3bucket

def upload_raw_data(local_csv_path, table_name="ship_routes"):
    print("Starte die Daten-Ingestion fuer AWS S3")
    
    # Pruefe auf CSV-Datei
    if not os.path.exists(local_csv_path):
        print("Fehler: Die Datei " + local_csv_path + " wurde nicht gefunden.")
        return
        
    print("Lese CSV-Datei")
    
    # Versuche die CSV-Datei mit Pandas zu laden
    try:
        df = pd.read_csv(local_csv_path)
        print("CSV-Datei erfolgreich geladen. Zeilen: " + str(len(df)))
    except Exception as e:
        print("Fehler beim Lesen der CSV-Datei:")
        print(e)
        return "read_csv Exception thrown"

    print("Konvertiere Daten in das Parquet-Format")
    
    # Name fuer Parquet
    temp_parquet_file = "temp_data.parquet"
    
    # Konvertiere das Dataframe
    try:
        df.to_parquet(temp_parquet_file, compression="snappy", index=False)
        print("Lokale Konvertierung nach Parquet erfolgreich.")
    except Exception as e:
        print("Fehler bei der Parquet-Konvertierung:")
        print(e)
        return "to_parquet Exception thrown"

    print("Oeffne die AWS-Verbindung...")
    print("Bitte gib jetzt deine Keys und die Rollen-ARN im Terminal ein.")
    
    # Rufe STS-Client
    try:
        s3_client = client.run_s3_client()
        
        # Liste der Bucks
        buckets_dict = s3bucket.list_existing_buckets(s3_client)
        
        # Pruefe auf Bucket (Sollte existieren, aber lieber drei mal sicher gehen)
        if not buckets_dict["Buckets"]:
            print("Fehler: Keine S3-Buckets in eurem AWS-Konto gefunden.")
            return
            
        # Waehle automatisch das erste gefundene S3-Bucket aus
        bucket_name = buckets_dict["Buckets"][0]["Name"]
        print("Ziel-Bucket erkannt: " + bucket_name)
        
        # Datum anpassen
        now = datetime.datetime.now()
        year = now.strftime("%Y")
        month = now.strftime("%m")
        day = now.strftime("%d")
        time_str = now.strftime("%H%M%S")
        
        #  table/year/month/day/
        s3_object_name = "raw/" + table_name + "/" + year + "/" + month + "/" + day + "/data_" + time_str + ".parquet"
        print("S3-Zielpfad: s3://" + bucket_name + "/" + s3_object_name)
        
        print("Uebertrage die partitionierte Parquet-Datei an AWS S3...")
        
        # Upload s3bucket.py 
        success = s3bucket.uploading_file(
            s3_client=s3_client,
            file_name=temp_parquet_file,
            bucket=bucket_name,
            object_name=s3_object_name
        )
        
        # Pruefe ob der Upload erfolgreich war
        if success:
            print("Status: Ingestion erfolgreich abgeschlossen.")
            print("Die Daten liegen nun konvertiert und partitioniert in S3.")
        else:
            print("Fehler: Der Upload zu S3 ist fehlgeschlagen.")
            
    except Exception as e:
        print("Ein Fehler ist bei der AWS-Kommunikation aufgetreten:")
        print(e)
        
    finally:
        # Loesche Parquet
        if os.path.exists(temp_parquet_file):
            os.remove(temp_parquet_file)

if __name__ == "__main__":
    # Standard-Pfad 
    test_datei = "meine_logistik_daten.csv"
    
    # Erstelle automatisch eine kleine Test-CSV, da die echten Daten noch nicht hochgeladen wurden
    if not os.path.exists(test_datei):
        beispiel_daten = {
            "Timestamp": ["2026-06-14 14:00:00", "2026-06-14 14:05:00"],
            "MMSI": [219000001, 219000002],
            "Latitude": [55.6761, 56.1567],
            "Longitude": [12.5683, 10.2108]
        }
        df_test = pd.DataFrame(beispiel_daten)
        df_test.to_csv(test_datei, index=False)
        print("Hinweis: Es wurde eine Beispiel-Datei '" + test_datei + "' erstellt.")
        
    # Starte den gesamten Prozess mit der Datei
    # Namen der echten Datei hier einfügen
    upload_raw_data(test_datei)