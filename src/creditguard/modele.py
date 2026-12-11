"""Construction du modele et calcul des metriques."""
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score, roc_auc_score

# Familles essayees par FLAML. lrl1/lrl2 sont exclues : FLAML 2.8 leur passe n_jobs,
# parametre retire de LogisticRegression dans scikit-learn 1.10 (TypeError).
FAMILLES_FLAML = ["lgbm", "xgboost", "xgb_limitdepth", "rf", "extra_tree", "sgd"]


def construire_modele(p):
    """Foret aleatoire a partir de la section 'entrainement' de params.yaml."""
    return RandomForestClassifier(n_estimators=p["n_estimators"], max_depth=p["max_depth"],
                                  min_samples_leaf=p.get("min_samples_leaf", 1),
                                  random_state=p["random_state"], n_jobs=-1)


def predire_classe(proba, seuil=0.5):
    """Defaut predit si la probabilite atteint le seuil de decision."""
    return (proba >= seuil).astype(int)


def calculer_metriques(y, proba, seuil=0.5):
    pred = predire_classe(proba, seuil)
    return {"auc": round(float(roc_auc_score(y, proba)), 4),
            "f1": round(float(f1_score(y, pred)), 4),
            "recall": round(float(recall_score(y, pred)), 4),
            "precision": round(float(precision_score(y, pred, zero_division=0)), 4),
            "accuracy": round(float(accuracy_score(y, pred)), 4)}
