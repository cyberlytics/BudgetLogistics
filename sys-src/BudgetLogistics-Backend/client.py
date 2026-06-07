import credentials
import boto3

def run_s3_client():
    access_key, secret_key, session_token = credentials.get_credentials_iam("upload")

    return boto3.client('s3',
        aws_access_key_id=access_key,
        aws_secret_access_key=secret_key,
        aws_session_token=session_token)