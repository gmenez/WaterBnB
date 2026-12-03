import app
from config import TestConfig

# -----------------------------------------
# Faux MongoDB
class FakeMongo:
    def __init__(self):
        self.users = [
            {"name": "gillou", "num": "123"},
            {"name": "alice", "num": "456"}
        ]

    def find_one(self, query):
        for user in self.users:
            if user["name"] == query["name"]:
                return user
        return None

    def find(self):
        return self.users

# -----------------------------------------
# Faux MQTT
class FakeMQTT:

    def publish(self, topic, msg, qos=0):
        print(f"FAKE MQTT: {topic} -> {msg}")
        return (0, 1)


# -----------------------------------------
# Création de l'application de test
# -----------------------------------------

mongo = FakeMongo()
mqtt = FakeMQTT()

# Pour les tests on utilise l'app simulée
app_test = app.create_app(
    config=TestConfig,
    users_collection=mongo,
    mqtt_publisher=mqtt
)

client = app_test.test_client() 

"""
Tests :
uv run pytest -v
====================================================================================================== test session starts =======================================================================================================
platform linux -- Python 3.14.7, pytest-9.2.0, pluggy-1.7.0 -- /home/menez/EnseignementsCurrent/IoT_Cours/LeCours/Step5.0_IoT_App/Render/flask_WaterBnB/.venv/bin/python
cachedir: .pytest_cache
rootdir: /home/menez/EnseignementsCurrent/IoT_Cours/LeCours/Step5.0_IoT_App/Render/flask_WaterBnB
configfile: pyproject.toml
testpaths: tests
collected 5 items

tests/test_app.py::test_home PASSED                                       [ 20%]
tests/test_app.py::test_open_authorized PASSED                     [ 40%]
tests/test_app.py::test_open_unauthorized PASSED                 [ 60%]
tests/test_app.py::test_users PASSED                                       [ 80%]
tests/test_app.py::test_publish PASSED                                    [ 100%]
"""

def test_home():
    response = client.get("/")
    assert response.status_code == 200

def test_open_authorized():
    response = client.get(
        "/open?idu=gillou&idswp=123"
    )
    assert response.json["granted"] == "YES"


def test_open_unauthorized():
    response = client.get(
        "/open?idu=unknown&idswp=123"
    )
    assert response.json["granted"] == "NO"


def test_users():
    response = client.get("/users")
    assert response.status_code == 200
    assert len(response.json) == 2

def test_publish():
    response = client.post(
        "/publish",
        json={
            "topic": "gillou",
            "msg": "hello"
        }
    )
    assert response.status_code == 200
    assert response.json["code"] == 0
