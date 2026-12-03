"""
C'est ici que l'on initialise les connexions externes.
les connexions sont créées séparément des routes Flask.
"""
from pymongo import MongoClient
from pymongo.errors import PyMongoError, ServerSelectionTimeoutError
from flask_mqtt import Mqtt


def create_mongodbtest(app):
    client = MongoClient("mongodb+srv://visitor:doliprane@cluster0.x0zyf.mongodb.net/?retryWrites=true&w=majority", serverSelectionTimeoutMS=5000)
    client.admin.command("ping") 
    print("MongoDB connection OK \n")
     
def create_mongodb(app):
    """
    Initialisation :  Mongo DataBase
    """

    """PyMongo ne cherche pas nécessairement à établir immédiatement une connexion avec MongoDB.

    Il :
    - construit l'objet MongoClient ;
    - analyse la chaîne de connexion ;
    - initialise ses mécanismes internes ;
    - prépare les connexions qui seront nécessaires.
    
    La connexion réseau effective est généralement établie lorsqu'une
    première opération nécessite de communiquer avec MongoDB.
    
    Ainsi, ce code qui suit peut s'exécuter sans erreur MEME si MongDB
    est inaccessible !

    """
    print(app.config["MONGO_URI"])
    #client = MongoClient(app.config["MONGO_URI"],serverSelectionTimeoutMS=5000)
#old    client = MongoClient("mongodb+srv://visitor:doliprane@cluster0.x0zyf.mongodb.net/?retryWrites=true&w=majority", serverSelectionTimeoutMS=5000)
    client = MongoClient("mongodb://visitor:doliprane@cluster0-shard-00-00.x0zyf.mongodb.net:27017,cluster0-shard-00-01.x0zyf.mongodb.net:27017,cluster0-shard-00-02.x0zyf.mongodb.net:27017/?ssl=true&replicaSet=Cluster0-shard-0&authSource=admin", serverSelectionTimeoutMS=5000)

    try:
        """
        Du coup vérification effective de la connexion :
        X.X.X.("ping") est une commande MongoDB qui permet de vérifier que le serveur répond.

        Elle présente plusieurs avantages :
        - Elle vérifie réellement la connectivité.
        - Elle ne nécessite pas de droits d'administration sur les bases.
        - Elle évite de confondre création du client et connexion effective.
        """
        client.admin.command("ping") 
        print("MongoDB connection OK")

        # Vérification de la base=  Looking for "WaterBnB" database in the cluster
        #https://stackoverflow.com/questions/32438661/check-database-exists-in-mongodb-using-pymongo
        dbname = "WaterBnB"
        dbnames = client.list_database_names() # ne crée pas la base si elle n'existe pas

        """
        list_database_names() nécessite des permissions
        supplémentaires (listDatabases). Un utilisateur MongoDB peut
        avoir le droit d'accéder à WaterBnB.users sans avoir le droit
        de lister toutes les bases.

        Dans ce cas, le ping fonctionnera alors que list_database_names() échouera.
        """
        if dbname in dbnames:
            print(f"{dbname} is there!")
        else:
            print(f"YOU HAVE to CREATE the db: {dbname} !")
        
        db = client[dbname]
        
        # -----------------------------------------
        # Looking for "users" collection in the WaterBnB database
        collname = "users"
        collnames = db.list_collection_names()

        if collname not in collnames:
            raise RuntimeError(
                f"MongoDB collection '{collname}' does not exist!"
            )

        userscollection = db[collname]
        return userscollection

    except PyMongoError as e:
        print(f"MongoDB connection error: {e}")
        raise


def create_mqtt(app):
    app.config["MQTT_BROKER_URL"] = \
        app.config["MQTT_BROKER_URL"]

    app.config["MQTT_BROKER_PORT"] = \
        app.config["MQTT_BROKER_PORT"]

    app.config["MQTT_TLS_ENABLED"] = False

    return Mqtt(app)
