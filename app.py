from flask import Flask, request, jsonify, session
from flask import render_template
#https://python-adv-web-apps.readthedocs.io/en/latest/flask.html

#https://www.emqx.com/en/blog/how-to-use-mqtt-in-flask

#Pour une page de presentation du service  : https://python-adv-web-apps.readthedocs.io/en/latest/flask.html
import csv
import config 
import services 

#%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
# Initialisation :  Flask service

def create_app(config, users_collection=None, mqtt_publisher=None):
    app = Flask(__name__)
    # Notion de session ! .. to share between routes !
    # https://flask-session.readthedocs.io/en/latest/quickstart.html
    # https://testdriven.io/blog/flask-sessions/
    # https://www.fullstackpython.com/flask-globals-session-examples.html
    # https://stackoverflow.com/questions/49664010/using-variables-across-flask-routes


    # Configuration
    """
    Chaque application Flask possède un OBJET CONFIG qui contient ses paramètres de configuration.
    Il se comporte essentiellement comme un dictionnaire Python :
    cf print(app.config["TESTING"])

    La methode from_object() permet de charger les attributs d'un objet Python dans app.config

    Ex :

    class DevelopmentConfig:
       TESTING = False
       SECRET_KEY = "development"
       MQTT_BROKER_URL = "localhost"
       MQTT_BROKER_PORT = 1883

    app = create_app(config=DevelopmentConfig)

    Pourquoi cette approche est intéressante ?

    Elle permet de conserver exactement les mêmes routes Flask, mais de changer leur environnement d'exécution.
    
    C'est le principe de l'***injection de dépendances par configuration.***
    
    On peut représenter cela ainsi :

                   create_app()
                             |
                 Quelle configuration ?
                             |
      +----------------+-------------------+
       |                      |                          |
 Production  Development           Test
       |                      |                          |
 MongoDB       MongoDB        FakeMongo
    Atlas              local               FakeMQTT
       |                      |                         |
      +----------------+-------------------+
                              |
                      Routes Flask

    
    Les routes ne savent pas si elles travaillent avec une vraie base MongoDB ou une simulation.

    C'est précisément ce qui rend cette architecture intéressante pour les tests.
    
    """
    
    app.config.from_object(config ) # or ProductionConfig) # Par défaut/Absence => Production !

    # -----------------------------------------
    # Initialisation des services

    if app.config["TESTING"]:
        # En mode test, les services Fake sont injectés par les paramètres
        if users_collection is None or mqtt_publisher is None:
            raise ValueError("Services de test manquants")
    else: # En production ou en guest, connexions réelles
        # à MongodB
        users_collection = services.create_mongodb(app)

        # Au broker Mqtt
        mqtt_client = services.create_mqtt(app)
        mqtt_publisher = mqtt_client
        topicname = "uca/iot/piscine"
        
        # Callback MQTT -----------------
        @mqtt_client.on_connect()
        def handle_connect(client, userdata, flags, rc):
            if rc == 0:
                print("Connected successfully")
                mqtt_client.subscribe(topicname) # subscribe topic
            else:
                print("Bad connection:", rc)

        @mqtt_client.on_message()
        def handle_message(client, userdata, msg):
            
            print("Received:", msg.topic, msg.payload)
            global topicname
    
            print(f'Received message on topic: {msg.topic}') 
    
            if (msg.topic == topicname) : # cf https://stackoverflow.com/questions/63580034/paho-updating-userdata-from-on-message-callback
                decoded_message =str(msg.payload.decode("utf-8"))
                #print("\ndecoded message received = {}".format(decoded_message))
                dic =json.loads(decoded_message) # from string to dict
                print("\n Dictionnary  received = {}".format(dic))

                who = dic["info"]["ident"] # Qui a publié ?
                t = dic["status"]["temperature"] # Quelle température ?
                
    # -----------------------------------------
    # Routes Flask

    @app.route("/")
    def hello_world():
        #return "WaterBnB Flask service OK"
        return render_template('index.html')
    #Test with =>  curl https://waterbnbf.onrender.com/

    @app.route("/open", methods=["GET", "POST"])
    def openthedoor():
        idu = request.args.get("idu")# idu : clientid of the service
        idswp = request.args.get("idswp")#idswp : id of the swimming pool
        session["idu"] = idu
        session["idswp"] = idswp
        print("\n Peer = {}".format(idu))

        # ip addresses of the machine asking for opening
        ip_addr = request.environ.get('HTTP_X_FORWARDED_FOR', request.remote_addr)
    
        user = users_collection.find_one({"name": idu})
        granted = "YES" if user is not None else "NO"

        return jsonify({
            "idu": idu,
            "idswp": idswp,
            "granted": granted
        }), 200
    # Test with => curl -X POST https://waterbnbf.onrender.com/open?who=gillou
    # Test with => curl https://waterbnbf.onrender.com/open?who=gillou

    @app.route("/reloadusers")
    def reload_users_indb() : #Only possible if you connect DB as  ADMIN
        users_collection.delete_many({})  # empty collection
        excel = csv.reader(open("usersM1_2027.csv", encoding="utf-8-sig")) # list of authorized users
        # parametre encoding pour supprimer le BOM (Byte Order Mark), c'est-à-dire une marque d'encodage Unicode.
        for l in excel : #import in mongodb
            ls = (l[0].split(';'))
            #print(ls)        
            if users_collection.find_one({"name" : ls[0]}) ==  None :
                users_collection.insert_one({"name": ls[0], "num": ls[1]})
        return  jsonify({'Status' : "Reload Done !"}), 200
            
    @app.route("/users")
    def lists_users():
        all_users = users_collection.find()

        return jsonify([(u["name"], u["num"]) for u in all_users ])

    @app.route("/publish", methods=["POST"])
    def publish_message():
        """
        mosquitto_sub -h test.mosquitto.org -t gillou
        mosquitto_pub -h test.mosquitto.org -t gillou -m tutu
        curl -X POST -H Content-Type:application/json -d "{\"topic\":\"gillou\",\"msg\":\"hello\"}"  https://waterbnbf.onrender.com/publish
        curl -H 'Content-Type: application/json' -d '{ "topic":"gillou","msg":"gillou"}'  -X POST       https://waterbnbf.onrender.com/publish
        """
        content_type = request.headers.get('Content-Type')
        print("\n Content type = {}".format(content_type))
        
        data = request.get_json()
        if not data or "topic" not in data or "msg" not in data:
            return jsonify({"error": "topic et msg obligatoires"}), 400

        msg_fromreq =  data['msg']
        topic_fromreq = data['topic']
        print(f"\n Now we will publish msg = {msg_fromreq} \n on topic = {topic_fromreq}\n")

    
        result = mqtt_publisher.publish(
            data["topic"],
            data["msg"],
            qos=2
        )

        return jsonify({"code": result[0]})

    return app


# -----------------------------------------
# Démarrage direct cette en mode production (avec les vrais services Mongo et Mqtt)

if __name__ == "__main__":
    # on peut lancer en local  uv run python app.py
    # on peut aussi deployer sur render
    # -----------------------------------------
    app = create_app(config=config.GuestConfig) # => on utilise visitor/doliprane dans config.py
    #app = create_app(config=config.ProductionConfig) # => on utilise les secrets dans Render

    app.run(debug=False, port=10000) #The default value of PORT is 10000 for all Render web services

    # only en local .. pour tester
    #app.run(host='127.0.0.1', port=5000)
