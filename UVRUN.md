# Utilisez UV  !!!

1. Préparer l'environnement avec uv

Dans le répertoire contenant app.py :
uv init --bare

Puis installe les dépendances :
uv add flask flask-mqtt flask-pymongo pymongo 
uv add gunicorn
uv add --dev pytest

Tu peux vérifier les dépendances avec :
uv tree

2. Lancer Flask en local

Ton code contient déjà :
if __name__ == '__main__':
    app.run(debug=False)

Tu peux donc simplement lancer :

uv run python app.py

Par défaut, Flask écoute sur :
http://127.0.0.1:5000

Pour rendre le service accessible depuis d'autres machines de ton réseau local :
app.run(host="0.0.0.0", port=5000, debug=True)

3. Tester les routes

Tu peux utiliser curl depuis un autre terminal.

Tester la page d'accueil :

curl http://127.0.0.1:5000/


# UV et render

Avec uv, tu n'as plus besoin de maintenir manuellement un
requirements.txt. Tu peux utiliser directement le fichier
pyproject.toml comme source de dépendances.

Cependant, Render utilise traditionnellement requirements.txt pour
installer les dépendances Python.

Tu as donc deux possibilités.

Solution 1 — Conserver requirements.txt pour Render (recommandé)

À partir de ton projet local, génère automatiquement le fichier :

uv export --format requirements.txt --no-dev --output-file requirements.txt

Tu obtiendras un requirements.txt contenant les dépendances et leurs versions verrouillées.

## Dans Render, conserve :
- Build Command :
  pip install -r requirements.txt
- Start Command :
  gunicorn app:app
  
  Dans render/WaterBnb/Settings
