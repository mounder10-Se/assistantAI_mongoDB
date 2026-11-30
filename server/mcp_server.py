from mcp.server.fastmcp import FastMCP  # serevr_mcp
from langchain_tavily import (
    TavilySearch,
)  # une agent pré défini qui fait des recherche sur  le Web

from dotenv import load_dotenv
import os  #

from database.mongoDB import (
    collection_etudiants,
)  # la collection étudiant qu'on a crée sur MongoDB-Compass
from pymongo.errors import PyMongoError
import pymongo

from bson import ObjectId
from bson.errors import InvalidId
from bson.json_util import dumps
import re
import json

load_dotenv(override=True)

mcp = FastMCP(host="0.0.0.0", port=8080, name="assistant_mongoDB")

web_searche_client = TavilySearch()


def serialize_data(data):
    return json.loads(dumps(data))


@mcp.tool()
def get_N_students(limit: int = 5):
    """Retourne les N premier étudiants
         Args:
    limit: Nombre entier d'étudiants à retourner.
           Par défaut 10. Toujours fournir un entier.
    """
    try:
        students = collection_etudiants.find().limit(
            limit
        )  # selection les N premier du notre collection students
        return students
    except PyMongoError as e:
        print(f"Erreur MonDB : {e}")


@mcp.tool()
def get_students_by_name(nom: str):
    """Retourne l'étudiant selon son nom"""
    try:
        St = collection_etudiants.find_one({"nom": nom}, {})
        return St
    except PyMongoError as e:
        print(f"Erreur MonDB : {e}")


@mcp.tool()
def get_top_students(limit: int = 4):
    """Retourne les meilleurs étudiants selon leur moyenne.
        Args:
    order: "asc" pour croissant ou "desc" pour décroissant.
    limit: Nombre entier d'étudiants à retourner.
           Par défaut 10. Toujours fournir un entier.
    """
    try:
        students = collection_etudiants.find().sort("moyenne", -1).limit(limit)
        return students
    except PyMongoError as e:
        print(f"Erreur MonDB : {e}")


@mcp.tool()
def count_students():
    """Retourne le nombre total des étudiants"""
    try:
        nmbr_students = collection_etudiants.count_documents({})
        return nmbr_students
    except PyMongoError as e:
        print(f"Erreur MonDB : {e}")


# 1. Rechercher des étudiants par nom (recherche partielle)
@mcp.tool()
def search_students_by_name(nom: str, limit: int = 10):
    """Recherche les étudiants dont le nom contient le texte fourni.
        Args:
    order: "asc" pour croissant ou "desc" pour décroissant.
    limit: Nombre entier d'étudiants à retourner.
           Par défaut 10. Toujours fournir un entier.
    """
    try:
        students = collection_etudiants.find(
            {"nom": {"$regex": re.escape(nom), "$options": "i"}}
        ).limit(limit)

        return serialize_data(list(students))

    except PyMongoError as e:
        return f"Erreur MongoDB : {str(e)}"


# 2. Récupérer les étudiants d'une classe
@mcp.tool()
def get_students_by_class(classe: str):
    """Retourne tous les étudiants appartenant à une classe donnée."""
    try:
        students = collection_etudiants.find({"classe": classe})
        return serialize_data(list(students))

    except PyMongoError as e:
        return f"Erreur MongoDB : {str(e)}"


# 3. Rechercher les étudiants selon une plage de moyennes
@mcp.tool()
def get_students_by_average_range(min_moyenne: float, max_moyenne: float):
    """Retourne les étudiants dont la moyenne est comprise entre deux valeurs."""
    try:
        students = collection_etudiants.find(
            {"moyenne": {"$gte": min_moyenne, "$lte": max_moyenne}}
        )

        return serialize_data(list(students))

    except PyMongoError as e:
        return f"Erreur MongoDB : {str(e)}"


# 4. Récupérer les étudiants ayant une moyenne inférieure à un seuil
@mcp.tool()
def get_students_below_average(seuil: float = 10):
    """Retourne les étudiants ayant une moyenne inférieure au seuil."""
    try:
        students = collection_etudiants.find({"moyenne": {"$lt": seuil}}).sort(
            "moyenne", 1
        )

        return serialize_data(list(students))

    except PyMongoError as e:
        return f"Erreur MongoDB : {str(e)}"


# 5. Récupérer les étudiants ayant les plus faibles moyennes
@mcp.tool()
def get_lowest_students(limit: int = 5):
    """Retourne les étudiants ayant les moyennes les plus faibles.
        Args:
    order: "asc" pour croissant(1) ou "desc" pour décroissant(-1).
    limit: Nombre entier d'étudiants à retourner.
           Par défaut 10. Toujours fournir un entier.
    """
    try:
        students = collection_etudiants.find().sort("moyenne", 1).limit(limit)

        return serialize_data(list(students))

    except PyMongoError as e:
        return f"Erreur MongoDB : {str(e)}"


# 6. Trier les étudiants par ordre alphabétique
@mcp.tool()
def get_students_sorted_by_name(order: str = "asc", limit: int = 10):
    """Retourne les étudiants triés par nom, asc ou desc.
                     Args:
    order: "asc" pour croissant(1) ou "desc" pour décroissant(-1).
    limit: Nombre entier d'étudiants à retourner.
           Par défaut 10. Toujours fournir un entier.
    """
    try:
        if order.lower() not in ["asc", "desc"]:
            return "Ordre invalide. Utilisez asc ou desc."

        direction = 1 if order.lower() == "asc" else -1

        students = collection_etudiants.find().sort("nom", direction).limit(limit)

        return serialize_data(list(students))

    except PyMongoError as e:
        return f"Erreur MongoDB : {str(e)}"


# 7. Rechercher un étudiant par son identifiant MongoDB
@mcp.tool()
def get_student_by_id(student_id: str):
    """Recherche un étudiant à partir de son identifiant MongoDB."""
    try:
        student = collection_etudiants.find_one({"_id": ObjectId(student_id)})

        if student is None:
            return "Aucun étudiant trouvé avec cet identifiant."

        return serialize_data(student)

    except InvalidId:
        return "Identifiant MongoDB invalide."

    except PyMongoError as e:
        return f"Erreur MongoDB : {str(e)}"


# 8. Calculer les statistiques des étudiants
@mcp.tool()
def get_student_statistics():
    """Retourne le nombre d'étudiants, la moyenne générale,
    la meilleure et la plus faible moyenne."""
    try:
        result = list(
            collection_etudiants.aggregate(
                [
                    {
                        "$group": {
                            "_id": None,
                            "nombre_etudiants": {"$sum": 1},
                            "moyenne_generale": {"$avg": "$moyenne"},
                            "meilleure_moyenne": {"$max": "$moyenne"},
                            "plus_faible_moyenne": {"$min": "$moyenne"},
                        }
                    }
                ]
            )
        )

        if not result:
            return "Aucun étudiant dans la collection."

        result[0].pop("_id", None)

        return serialize_data(result[0])

    except PyMongoError as e:
        return f"Erreur MongoDB : {str(e)}"


# 9. Récupérer les différentes classes disponibles
@mcp.tool()
def get_distinct_classes():
    """Retourne la liste des classes sans doublons."""
    try:
        classes = collection_etudiants.distinct("classe")
        return serialize_data(classes)

    except PyMongoError as e:
        return f"Erreur MongoDB : {str(e)}"


# 10. Modifier la moyenne d'un étudiant
@mcp.tool()
def update_student_average(nom: str, nouvelle_moyenne: float):
    """Modifie la moyenne d'un étudiant identifié par son nom."""
    try:
        if not 0 <= nouvelle_moyenne <= 20:
            return "La moyenne doit être comprise entre 0 et 20."

        result = collection_etudiants.update_one(
            {"nom": nom}, {"$set": {"moyenne": nouvelle_moyenne}}
        )

        if result.matched_count == 0:
            return "Aucun étudiant trouvé avec ce nom."

        if result.modified_count == 0:
            return "La moyenne est déjà égale à cette valeur."

        return f"Moyenne de {nom} mise à jour avec succès : {nouvelle_moyenne}/20."

    except PyMongoError as e:
        return f"Erreur MongoDB : {str(e)}"


if __name__ == "__main__":
    mcp.run(transport="sse")
