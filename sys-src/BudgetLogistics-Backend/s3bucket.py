import logging
from botocore.exceptions import ClientError
from boto3.s3.transfer import TransferConfig
from pathlib import Path

def list_existing_buckets(s3):
    """Listet alle existierenden Buckets auf."""
    response = s3.list_buckets()
    print('Existing buckets:')
    for bucket in response['Buckets']:
        print(f'  {bucket["Name"]}')
    return response

def uploading_file(s3_client, file_name, bucket, object_name=None):
    """Lädt eine Datei direkt in das angegebene S3-Bucket hoch."""
    
    if object_name is None:
        object_name = Path(file_name).name

    # Konfiguration
    GB = 1024 ** 3
    threads = 5
    config = TransferConfig(multipart_threshold=5 * GB, max_concurrency=threads)
    
    
    try:
        print(f"Lade '{file_name}' hoch in Bucket '{bucket}' unter Pfad '{object_name}'...")
        s3_client.upload_file(file_name, bucket, object_name, Config=config)
        print(" UPLOAD ERFOLGREICH!")
        return True
    except ClientError as e:
        logging.error(e)
        return False