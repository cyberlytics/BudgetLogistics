import time
import boto3
import credentials

# STARTET DEN CRAWLER NICHT ZU OFT, AB HIER KOSTET ER GELD!!!

def start_and_monitor_crawler(crawler_name):
    print("Starte Steuerung fuer den AWS Glue Crawler: " + crawler_name)
    
    # AWS DAten des STS-Client
    access_key, secret_key, session_token = credentials.get_credentials_iam("upload")
    
    # Erstelle den AWS Glue Client mit den erhaltenen Keys
    try:
        glue_client = boto3.client(
            "glue",
            aws_access_key_id=access_key,
            aws_secret_access_key=secret_key,
            aws_session_token=session_token
        )
        print("Verbindung zu AWS Glue erfolgreich aufgebaut.")
    except Exception as e:
        print("Fehler beim Erstellen des Glue-Clients:")
        print(e)
        return

    # Versuche den Glue Crawler ueber die AWS-API zu starten
    try:
        print("Sende Start-Signal an den Crawler...")
        glue_client.start_crawler(Name=crawler_name)
        print("Crawler wurde erfolgreich gestartet.")
    except Exception as e:
        print("Hinweis/Fehler beim Starten des Crawlers:")
        print(e)

    # Sicherheitsbremse (Geld Gruende)
    print("Ueberwache den Fortschritt...")
    
    # Soll so wenig Geld ziehen wie möglich
    versuch = 0
    maximale_versuche = 30 
    
    while versuch < maximale_versuche:
        versuch += 1
        try:
            # Rufe die aktuellen Informationen des Crawlers ab
            response = glue_client.get_crawler(Name=crawler_name)
            status = response["Crawler"]["State"]
            
            print("Aktueller Crawler-Status (Versuch " + str(versuch) + "): " + status)
            
            # Ready wenn fertig
            if status == "READY":
                print("Der Crawler hat die Arbeit beendet!")
                print("Die Metadaten wurden erfasst und die Tabelle existiert jetzt.")
                break
                
        except Exception as e:
            print("Fehler beim Abfragen des Status: " + str(e))
            break
            
        # Warte 15 Sekunden vor der naechsten Statusabfrage
        time.sleep(15)
        
    else:
        # Limit
        print("Sicherheitsabbruch: Der Crawler braucht laenger als 7,5 Minuten oder reagiert nicht.")
        return "Sicherheitsabbruch nach maximaler Versuchsanzahl"

if __name__ == "__main__":
    # Name des Crawlers
    mein_crawler = "budgetlogistics_crawler"
    
    # Starte den gesamten Prozess
    start_and_monitor_crawler(mein_crawler)