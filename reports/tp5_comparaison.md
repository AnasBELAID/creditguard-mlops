# TP5 - Comparaison AutoML / modele manuel

Donnees : version v2 (29 965 lignes, test de 5 993 lignes). Seuil de decision 0.3.

| Axe | AutoML FLAML (lgbm) | Manuel (RandomForest 500/12/10) |
|---|---|---|
| AUC test | 0.7718 | 0.7733 |
| F1 au seuil 0.3 | 0.5306 | 0.5256 |
| Temps d'obtention | 90 s de recherche | 4.7 s d'entrainement (+ reglage manuel au TP2) |
| Taille du fichier | 0.06 Mo | 44.52 Mo |
| Latence /invocations (mediane / p95, 200 appels) | 24.6 / 31.1 ms | 118.7 / 183.7 ms |
| Registre MLflow | creditguard-automl v1 (@production) | creditguard-manuel v1 (@production) |

Configuration retenue par FLAML : LGBMClassifier, n_estimators 97, num_leaves 4,
learning_rate 0.329, colsample_bytree 0.873, min_child_samples 10, max_bin 63,
reg_alpha 0.060, reg_lambda 0.155.

Controle de l'export : les probabilites de l'objet FLAML et du modele exporte sont identiques
sur tout le test (np.allclose = True).

Requete invalide (colonne manquante) : les deux services la refusent avec une erreur de schema,
grace a la signature MLflow.

## Decision

On garde le modele AutoML (LightGBM).
L'ecart d'AUC (0.0015) est tres faible : au TP4 deux budgets FLAML differents variaient deja de 0.002.
Il repond environ 4 fois plus vite et le fichier est environ 700 fois plus petit.
Un petit modele, c'est une image Docker plus legere et un demarrage de pod plus rapide (TP8).
Ce modele devient creditguard-model@production et sert l'API a partir du TP9.
