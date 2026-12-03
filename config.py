import os

"""
On définit plusieurs configurations possibles : Production/Guest/Test

Les informations sensibles ne sont plus inscrites dans le code.
"""

#------------------------------------------------------------------------------------------
class ProductionConfig:
    """
    ll faudra définir dans les variables d'environnement Render :
    - MONGO_URI
    - SECRET_KEY
    """
    TESTING = False
    SECRET_KEY = os.getenv("SECRET_KEY")
    MONGO_URI = os.getenv("MONGO_URI")
    """
    if not SECRET_KEY:
        raise RuntimeError("La variable SECRET_KEY n'est pas définie")
    if not MONGO_URI:
        raise RuntimeError("La variable MONGO_URI n'est pas définie")
    """
    
    MQTT_BROKER_URL = "test.mosquitto.org"
    MQTT_BROKER_PORT = 1883
    #MQTT_USERNAME = ''  # Set this item when you need to verify username and password
    #MQTT_PASSWORD = ''  # Set this item when you need to verify username and password
    #MQTT_KEEPALIVE = 5  # Set KeepAlive time in seconds
    #MQTT_TLS_ENABLED = False  # If your broker supports TLS, set it True

#------------------------------------------------------------------------------------------    
class GuestConfig:
    TESTING = False
    SECRET_KEY = "doliprane"
    MONGO_URI = "mongodb+srv://visitor:doliprane@cluster0.x0zyf.mongodb.net/?retryWrites=true&w=majority"
    MQTT_BROKER_URL = "test.mosquitto.org"
    MQTT_BROKER_PORT = 1883

#------------------------------------------------------------------------------------------
class TestConfig:
    TESTING = True
    SECRET_KEY = "test-secret"

