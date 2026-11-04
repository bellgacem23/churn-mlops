# TP4 MLOps – Corrigé enseignant

## Réponses TODO
**Dockerfile** : 1 → `3.11` (= version du venv) · 2 → `requirements.txt` · 3 → `$APP_VERSION` · 4 → `8000` · 5 → `0.0.0.0`
**ci.yml** : 1 → `push` · 2 → `"3.11"` (identique au Dockerfile) · 3 → `requirements-dev.txt` · 4 → `pytest` (ou `pytest -v`) · 5 → `test` · 6 → `8000:8000`
**requirements.txt** : numéros relevés par `pip freeze` ; l'important est la cohérence avec l'environnement d'entraînement du TP3.

## Questions
**Q1.** Les versions exactes (`==`) rendent l'environnement reproductible : même code + mêmes bibliothèques = même comportement. Un modèle joblib/pickle sérialise des objets scikit-learn dont la structure interne dépend de la version : charger avec une autre version peut donner un avertissement `InconsistentVersionWarning`, une erreur au chargement/à la prédiction, ou pire, des prédictions silencieusement différentes ou fausses.

**Q2.** Une *image* est la recette figée (couches en lecture seule) construite à partir du Dockerfile ; un *conteneur* est une instance de cette image en cours d'exécution (on peut en lancer plusieurs). On copie `requirements.txt` et on installe les dépendances avant `api.py` pour exploiter le cache par couches : tant que `requirements.txt` ne change pas, l'installation (longue) est réutilisée ; si seul le code change, seules les dernières couches sont reconstruites.

**Q3.** Dans un conteneur, `127.0.0.1` désigne le conteneur lui-même (loopback interne). Le trafic redirigé par `-p 8000:8000` arrive par l'interface réseau du conteneur : si uvicorn n'écoute que sur 127.0.0.1, il ne le reçoit pas → connexion refusée / réinitialisée depuis l'hôte. `0.0.0.0` = toutes les interfaces.

**Q4.** Un tag de version (ou SHA de commit) identifie précisément ce qui tourne : traçabilité, reproductibilité, retour arrière simple (relancer `1.0.0`), coexistence de plusieurs versions. `latest` est un tag mobile : on ne sait pas quelle version il désigne, il change sous les pieds, et un rollback est ambigu.

**Q5.** Non : `needs: test` fait que le job `docker` n'est pas lancé (il est ignoré/« skipped ») si `test` échoue. Intérêt : fail fast, on n'utilise pas de temps de calcul à construire une image cassée, et on ne produit/publie jamais d'image dont le code n'est pas validé.

**Q6.** Attendu : après le push de `test-rouge`, l'exécution apparaît avec une croix rouge ; le job `test` est en échec et `docker` est grisé/non lancé. Dans les logs de l'étape `pytest`, on trouve la ligne `FAILED test_model.py::test_... ` et l'assertion du type `assert f1 >= MIN_F1` (valeur obtenue < 0.95). Après correction (`MIN_F1 = 0.40`), nouvelle exécution : `test` puis `docker` verts.

## Barème indicatif (/20)
- Dockerfile complété et image qui tourne (docker ps + /health avec version) : 5
- requirements pinned + compression joblib : 2
- ci.yml correct, CI verte (jobs test + docker) : 5
- Expérience rouge/vert avec captures : 3
- Réponses aux 6 questions : 4
- Dépôt propre (sans venv/mlruns) : 1

## Points de vigilance
- Version de Python incohérente entre venv, Dockerfile et ci.yml (cause n°1 d'échec).
- `0.0.0.0` oublié ; indentation YAML ; `churn.csv`/artefacts non commités (tests rouges en CI).
- Fichiers cachés (.github, .dockerignore, .gitignore) oubliés lors de la copie.
- Port 8000 occupé par l'ancien uvicorn du TP3.
- `.dockerignore` exclut `test_*.py` et `churn.csv` : normal, l'image n'en a pas besoin.
