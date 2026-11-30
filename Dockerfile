# TODO 1 : image de base Python légère, même version de Python que votre venv (python --version)
FROM python:3.11-slim

WORKDIR /app

# On copie d'abord requirements.txt : Docker réutilise le cache tant que ce fichier ne change pas
COPY requirements.txt .
# TODO 2 : installer les dépendances listées dans requirements.txt (sans garder le cache pip)
RUN pip install --no-cache-dir -r requirements.txt

# Code de l'API et artefacts du modèle
COPY api.py .
COPY model.joblib expected_columns.joblib best_run.json ./

# La version est fournie au moment du build (--build-arg) et lue par l'API
ARG APP_VERSION=dev
# TODO 3 : rendre la version disponible dans le conteneur, sous forme de variable d'environnement
ENV APP_VERSION=$APP_VERSION

# TODO 4 : port sur lequel l'API écoute
EXPOSE 8000

# TODO 5 : lancer uvicorn en écoutant sur toutes les interfaces (obligatoire dans un conteneur)
CMD ["uvicorn", "api:app", "--host", "0.0.0.0", "--port", "8000"]
