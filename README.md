# SmartDB Assistant — Assistant IA en langage naturel pour MongoDB

SmartDB Assistant est un **chatbot en console** qui permet d'interroger et de modifier une base de données MongoDB d'étudiants en langage naturel (français). Il associe un agent LangChain, un modèle local exécuté avec Ollama (Qwen 2.5) et un serveur MCP (Model Context Protocol) qui expose les opérations MongoDB sous forme d'outils.

L'utilisateur pose une question comme « Quels sont les trois meilleurs étudiants ? ». L'agent choisit lui-même l'outil adapté, interroge MongoDB, puis reformule le résultat en une réponse claire.

## 🎯 Objectifs

- Interroger une base MongoDB sans écrire de requêtes manuellement.
- Illustrer l'architecture **Agent IA + MCP + base de données** avec un modèle exécuté en local.
- Exposer les opérations de la base sous forme d'outils réutilisables par n'importe quel client MCP.
- Fournir une interface console claire et agréable grâce à `rich`.

## 📱 Fonctionnalités principales

- **Consultation :** premiers étudiants, recherche par nom exact ou partiel, par identifiant MongoDB ou par classe.
- **Classements :** meilleurs étudiants, étudiants ayant les moyennes les plus faibles, tri alphabétique.
- **Filtres :** étudiants dans une plage de moyennes, étudiants sous un seuil donné.
- **Statistiques :** nombre d'étudiants, moyenne générale, meilleure et plus faible moyenne.
- **Modification :** mise à jour de la moyenne d'un étudiant, avec validation de la plage 0-20.
- **Réponses en français**, sans invention de données (règle imposée dans le prompt système).

## 🧰 Outils MCP exposés (14)

| Outil | Description |
|---|---|
| `get_N_students` | Retourne les N premiers étudiants |
| `get_students_by_name` | Retourne un étudiant selon son nom |
| `get_top_students` | Retourne les meilleurs étudiants selon leur moyenne |
| `count_students` | Retourne le nombre total d'étudiants |
| `search_students_by_name` | Recherche partielle (insensible à la casse) par nom |
| `get_students_by_class` | Retourne les étudiants d'une classe |
| `get_students_by_average_range` | Étudiants dont la moyenne est comprise entre deux valeurs |
| `get_students_below_average` | Étudiants dont la moyenne est inférieure à un seuil |
| `get_lowest_students` | Étudiants ayant les moyennes les plus faibles |
| `get_students_sorted_by_name` | Étudiants triés par nom (`asc` / `desc`) |
| `get_student_by_id` | Recherche par identifiant MongoDB (`ObjectId`) |
| `get_student_statistics` | Statistiques globales (effectif, moyenne, max, min) |
| `get_distinct_classes` | Liste des classes sans doublons |
| `update_student_average` | Modifie la moyenne d'un étudiant |

## 🔄 Fonctionnement

1. L'utilisateur pose une question en langage naturel dans la console.
2. L'interface transmet la demande à **LangChain**.
3. LangChain charge le modèle **Ollama (Qwen 2.5)**.
4. L'agent IA comprend la demande et choisit les outils nécessaires.
5. Les outils MCP interagissent avec **MongoDB** via PyMongo.
6. Les résultats (JSON) sont renvoyés à l'agent.
7. L'agent génère une réponse claire et naturelle.

![Architecture](Architecture_chatbot_LangChain_MongoDB.png)

## 🖼️ Exemple d'utilisation

**Question :** « je veux savoir l'étudiant qui a obtenu la moyenne la plus bas. »

**Réponse :** « Le nom de l'étudiant ayant la moyenne la plus basse est Gherbi. Sa moyenne est de 5.96. »

La réponse de l'assistant correspond bien à la requête exécutée directement dans MongoDB :

```js
db.students.find({}).sort({moyenne:1}).limit(1)
```

| Console de l'assistant | Vérification dans mongosh |
|---|---|
| ![Résultat](result1.png) | ![Test](test_1.png) |

## 🛠️ Technologies utilisées

### IA et agent
- LangChain (`langchain`, `create_agent`)
- Ollama avec le modèle `qwen2.5:3b` (`langchain-ollama`)
- `langchain-mcp-adapters` pour charger les outils MCP

### Serveur et données
- Python 3.13
- MCP (`mcp[cli,client]`) avec `FastMCP` et transport SSE
- MongoDB et PyMongo
- Tavily (`langchain-tavily`) pour la recherche web

### Interface et outils
- `rich` pour l'interface console
- `uv` pour la gestion des dépendances
- MongoDB Compass / mongosh · VS Code · Git

## 📁 Structure du projet

```text
smartdb-assistant/
├── server/
│   ├── database/
│   │   ├── mongoDB.py                       ← Connexion MongoDB (hr_etudiants.students)
│   │   └── students_7000_modules_notes.json ← Jeu de données des étudiants
│   ├── mcp_server.py                        ← Serveur MCP : les 14 outils MongoDB
│   ├── assistant.py                         ← Chatbot console (agent LangChain + Ollama)
│   └── assistant.ipynb                      ← Notebook d'essais
├── src/smartdb_assistant/                   ← Package Python
├── pyproject.toml                           ← Dépendances
├── uv.lock
├── .python-version                          ← Python 3.13
├── .env                                     ← Variables d'environnement (non versionné)
└── README.md
```

## 🗃️ Modèle de données

Base `hr_etudiants`, collection `students` :

```json
{
  "_id": "ObjectId(...)",
  "nom": "Gherbi",
  "prenom": "Meriem",
  "age": 26,
  "moyenne": 5.96,
  "modules": [
    { "nom": "Web Development", "note": 5.18 },
    { "nom": "Distributed Systems", "note": 5.03 },
    { "nom": "Software Engineering", "note": 6.87 },
    { "nom": "Machine Learning", "note": 6.06 },
    { "nom": "Internet of Things", "note": 6.65 }
  ]
}
```

## ⚙️ Installation

### Prérequis
- Python 3.13 et [uv](https://docs.astral.sh/uv/)
- MongoDB en cours d'exécution sur `mongodb://localhost:27017/`
- [Ollama](https://ollama.com/) installé

### Étapes

```bash
# 1. Cloner le projet et installer les dépendances
git clone <url-du-depot>
cd smartdb-assistant
uv sync

# 2. Télécharger le modèle
ollama pull qwen2.5:3b

# 3. Importer les données (base hr_etudiants, collection students)
mongoimport --db hr_etudiants --collection students \
  --jsonArray --file server/database/students_7000_modules_notes.json
```

### Variables d'environnement

Créer un fichier `.env` à la racine :

```env
TAVILY_API_KEY=votre_clé_tavily
```

## ▶️ Lancement

Ouvrir **deux terminaux** dans le dossier `server/` :

```bash
# Terminal 1 — démarrer le serveur MCP (SSE sur localhost:8080)
python mcp_server.py

# Terminal 2 — démarrer l'assistant
python assistant.py
```

Posez ensuite vos questions, par exemple :

- « Combien y a-t-il d'étudiants dans la base ? »
- « Donne-moi les trois meilleurs étudiants. »
- « Quels étudiants ont une moyenne inférieure à 8 ? »
- « Donne-moi les statistiques générales. »
- « Mets la moyenne de Gherbi à 12. »

Tapez `exite` pour quitter la session.
## 👤 Auteur

mounder10-Se — Université Constantine 2