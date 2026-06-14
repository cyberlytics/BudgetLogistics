Die Upload_Role in AWS braucht separat Rechte, da der S3-Bucket und der Glue-Crawler sich gegenseitig vertrauen("Trust") müssen.
Deshalb braucht die BudgetLogistics_Upload-Role auch Berechtigungen.
Dabei sind alle Rechte von AWS vorgeben, außer folgende:

-Crawler_und_S3_Verbinden

Außerdem muss die Vertrauensbeziehung angepasst werden. Siehe dafür Datei "Vertrauenbeziehung.txt".