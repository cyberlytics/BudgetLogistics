import s3bucket
import client
from pathlib import Path

# STS-CLient
s3_client = client.run_s3_client()

# Ermittel den Ordner
SCRIPT_DIR = Path(__file__).parent
file_name = "upload_test.txt"

# Absoluter Pfad
local_file_path = str(SCRIPT_DIR / file_name)

# Vorhandene Buckets abrufen
buckets_dict = s3bucket.list_existing_buckets(s3_client)

if buckets_dict['Buckets']:
    # Holt sich automatisch 'budgetlogistics-data-2025'
    first_bucket_name = buckets_dict['Buckets'][0]['Name']
    print(f"\nWähle automatisch das Bucket: {first_bucket_name}")
    
    # Upload mit dem korrekten lokalen Pfad ausführen
    s3bucket.uploading_file(
        s3_client=s3_client, 
        file_name=local_file_path,  # Absoluter Pfad auf dem PC
        bucket=first_bucket_name, 
        object_name="raw/" + file_name  # Zielpfad im S3-Bucket
    )
else:
    print("\nKeine Buckets im AWS-Konto gefunden.")