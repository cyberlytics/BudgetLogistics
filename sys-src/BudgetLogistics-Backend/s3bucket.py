import logging
import boto3
from botocore.exceptions import ClientError
from boto3.s3.transfer import TransferConfig
from pathlib import Path


def creating_bucket(bucket_name, region='eu-north-1'):#funktion von dokumentation
    """Create an S3 bucket in a specified region

    If a region is not specified, the bucket is created in the S3 default
    region (eu-north-1).

    :param bucket_name: Bucket to create
    :param region: String region to create bucket in, e.g., 'us-west-2'
    :return: True if bucket created, else False
    """

    # Create bucket
    try:
        bucket_config = {}
        s3_client = boto3.client('s3', region_name=region)
        if region != 'eu-north-1':
            bucket_config['CreateBucketConfiguration'] = {'LocationConstraint': region}

        s3_client.create_bucket(Bucket=bucket_name, **bucket_config)
    except ClientError as e:
        logging.error(e)
        return False
    return True


def list_existing_buckets(s3):
    # Retrieve the list of existing buckets
    response = s3.list_buckets()

    # Output the bucket names
    print('Existing buckets:')
    for bucket in response['Buckets']:
        print(f'  {bucket["Name"]}')

    return response

def create_key(bucket,key):
    i = 0

def delete_key():
    j = 0

def rename_key():
    j = 0

def transfer_data():
    j = 0

#downloade_file hat die gleichen parameter
def uploading_file(s3_client, file_name, bucket=None, object_name=None):#funktion von documentation kopiert
    """Upload a file to an S3 bucket

        :param file_name: File to upload
        :param bucket: Bucket to upload to
        :param object_name: S3 object name. If not specified then file_name is used
        :return: True if file was uploaded, else False
        """

    bucket = creating_bucket(input("Hier Bucketnamen eingeben:"))


    # If S3 object_name was not specified, use file_name
    if object_name is None:
        object_name = Path(file_name).name

    # für besseren data upload durch splits
    # hier wird größe gewählt ab wann gesplittet wird
    GB = 1024 ** 3

    # hier wird threadanzahl an bandbreite beim download angepasst(unter 5 schlechtes internet, bis 10 normal, bis 20 gutes)
    # To consume less downstream bandwidth, decrease the maximum concurrency
    threads = 5

    config = TransferConfig(multipart_threshold=5*GB,max_concurrency=threads)
    # Upload the file
    try:
        response = s3_client.upload_file(file_name, bucket, object_name,Config=config)
    except ClientError as e:
        logging.error(e)
        return False
    return True