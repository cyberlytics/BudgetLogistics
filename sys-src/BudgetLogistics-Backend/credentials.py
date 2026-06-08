import boto3

#AKIA und ASIA sind verschiedene Session. Bei aws_session_token einfach ENTER drücken


def get_credentials_iam(session_name):
    aws_id = input("aws_access_key_id: ")
    aws_secret = input("aws_secret_access_key: ")
    aws_token = input("aws_session_token (Optional - bei ASIA): ")
    
    # AISA Filter
    if not aws_token or aws_token.strip() == "":
        aws_token = None

    # Verbindung zu STS aufbauen
    sts = boto3.client("sts",
        aws_access_key_id=aws_id,
        aws_secret_access_key=aws_secret,
        aws_session_token=aws_token
    )

    # Rolle abfragen und annehmen
    # Rolle der ARN nehmen und nicht der Benutzer!!!!
    role_arn = input("Hier bitte das Arn der zuständigen IAM Rolle eingeben: ")
    
    creds = sts.assume_role(
        RoleArn=role_arn,
        RoleSessionName=session_name
    )

    # Die temporären Keys der ROLLE extrahieren
    access_key = creds["Credentials"]["AccessKeyId"]
    secret_key = creds["Credentials"]["SecretAccessKey"]
    session_token = creds["Credentials"]["SessionToken"]

    return access_key, secret_key, session_token