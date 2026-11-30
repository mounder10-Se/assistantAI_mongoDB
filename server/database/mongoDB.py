from pymongo import MongoClient
from pymongo.errors import ConnectionFailure

try:
    client = MongoClient("mongodb://localhost:27017/", serverSelectionTimeoutMS=3000)

    # Vérifier la connexion
    client.admin.command("ping")
    print("Connection avec succès !")

    db = client["hr_etudiants"]
    
    collection_etudiants = db["students"]

except ConnectionFailure:
    print("Échec de connexion à MongoDB")
    raise