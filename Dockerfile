# 1. Image de depart : Python 3.13 (meme version que l'entrainement), variante legere
FROM python:3.13-slim
# 2. LightGBM a besoin de la bibliotheque OpenMP (libgomp1)
RUN apt-get update && apt-get install -y --no-install-recommends libgomp1 && rm -rf /var/lib/apt/lists/*
# 3. Dossier de travail
WORKDIR /app
# 4. Les bibliotheques d'abord (elles changent rarement : couche mise en cache)
COPY requirements-api.txt .
RUN pip install --no-cache-dir -r requirements-api.txt
# 5. Puis le code et le modele (ils changent souvent)
COPY api/__init__.py api/main.py api/client_k8s.py ./api/
COPY models/model_production.pkl models/model_production.json ./models/
COPY configs/client_reference.json ./configs/
# 6. PRATIQUE 7 : un utilisateur sans privileges, jamais root
RUN useradd --create-home --uid 10001 app
# numero et non nom : Kubernetes (runAsNonRoot) ne sait verifier qu'un UID
USER 10001
# 7. Version du service (changee pour les mises a jour progressives)
ARG VERSION_SERVICE=1.0
ENV VERSION_SERVICE=${VERSION_SERVICE} PYTHONUNBUFFERED=1
EXPOSE 8000
# PRATIQUE 3 : aucune cle dans l'image, API_KEY est fournie au lancement (--env-file .env ou Secret k8s)
CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000"]
