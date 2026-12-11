"""TP7 activite 1 : verifie que le modele charge par l'alias donne les scores enregistres."""
import mlflow
from sklearn.metrics import confusion_matrix, f1_score, precision_score, recall_score, roc_auc_score

from xai_commun import CAS, NOM, REF, SEUIL, VERSION, Xte, m, yte

run = mlflow.get_run(VERSION.run_id)                                # le run qui a produit le modele
proba = m.predict_proba(Xte)[:, 1]
pred = (proba >= SEUIL).astype(int)
print("modele     :", NOM, "version", VERSION.version, "| run", VERSION.run_id[:8],
      "|", run.info.run_name, "| source", VERSION.source)
print("classe     :", type(m).__name__, "|",
      {k: run.data.params.get(f"cfg_{k}") for k in ["n_estimators", "num_leaves", "learning_rate"]})
print("AUC        :", round(roc_auc_score(yte, proba), 4), "| AUC enregistree :", run.data.metrics["auc"])
print("F1 (s=0.3) :", round(f1_score(yte, pred), 4), "| F1 enregistre  :", run.data.metrics["f1"])
print("precision  :", round(precision_score(yte, pred), 4), "| rappel :", round(recall_score(yte, pred), 4))
print("matrice    :", confusion_matrix(yte, pred).tolist())
print("client de reference (ligne", REF["ligne_test_csv"], ") : P(defaut) =",
      round(float(m.predict_proba(CAS)[0, 1]), 4))
