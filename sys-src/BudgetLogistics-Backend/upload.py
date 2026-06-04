import s3bucket
import client

s3_client = client.run_s3_client()

processingstep = ["raw/","processed/","athena-results/"]

file = "upload_test.txt"

buckets = s3bucket.list_existing_buckets(s3_client)

s3bucket.uploading_file(s3_client,file,buckets[0],"test/uploadtest/"+file)#object name benötigt um pfad zu identifizieren

