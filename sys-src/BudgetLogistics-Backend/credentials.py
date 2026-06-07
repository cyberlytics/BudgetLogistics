import boto3


#https://docs.aws.amazon.com/boto3/latest/reference/services/sts.html
def get_credentials_iam(session_name):
        sts = boto3.client("sts",
        aws_access_key_id=input("aws_access_key_id:"),
        aws_secret_access_key=input("aws_secret_acces_key"),
        aws_session_token=input("aws_session_token"))

        creds = sts.assume_role(
        RoleArn = input("Hier bitte das Arn der zuständigen IAM Rolle eingeben:"),#hier muss der nutzer einen roleARN eingeben
        RoleSessionName=session_name
        )

        access_key = creds["Credentials"]["AccessKeyId"]
        secret_key = creds["Credentials"]["SecretAccessKey"]
        session_token = creds["Credentials"]["SessionToken"]

        return access_key,secret_key,session_token
