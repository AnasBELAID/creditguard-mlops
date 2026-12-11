# Comparatif des approches - CreditGuard (TP04)

Donnees v2 (29 965 clients), meme decoupage stratifie (test = 5 993 clients), seuil de decision 0.3.
Metrique optimisee et comparee : AUC sur le jeu de test.

| Approche                 | AUC test | F1 test | Temps humain        | Temps machine        | Cout estime                      | Explicabilite          | Export / reversibilite |
|--------------------------|----------|---------|---------------------|----------------------|----------------------------------|------------------------|------------------------|
| Logistique (reference)   | 0.7160   | 0.4979  | 10 min              | 0.3 s                | 0 (poste local)                  | Maximale (coefficients)| Totale                 |
| Manuel RF 500/12/10 (TP2)| 0.7733   | 0.5256  | ~2 h (essais TP2)   | 7.8 s par essai      | 0 (poste local)                  | Bonne (importances, SHAP) | Totale              |
| FLAML 10 s               | 0.7735   | 0.5315  | 5 min               | 10.6 s               | 0 (poste local)                  | Moyenne (lgbm, SHAP)   | Totale                 |
| FLAML 60 s               | 0.7718   | 0.5306  | 5 min               | 61 s                 | 0 (poste local)                  | Moyenne (lgbm, SHAP)   | Totale                 |
| FLAML 120 s              | 0.7718   | 0.5306  | 5 min               | 842 s (depassement)  | 0 (poste local)                  | Moyenne (lgbm, SHAP)   | Totale                 |
| Vertex AI AutoML         | non mesure | non mesure | ...             | >= 1 h de noeud      | a relever sur la page tarifaire (date) | Bonne (rapports)  | Faible (verrouillage)  |
| SageMaker Autopilot      | non mesure | non mesure | ...             | ...                  | a relever sur la page tarifaire (date) | Bonne (notebooks generes) | Moyenne          |
| Azure Automated ML       | non mesure | non mesure | ...             | ...                  | a relever sur la page tarifaire (date) | Bonne (explications) | Moyenne (ONNX)       |

Observations :
- FLAML retient LightGBM a tous les budgets. L'AUC de test ne progresse plus apres 10 s :
  0.7735 (10 s), 0.7716 (30 s), 0.7718 (60 s et 120 s). L'ecart avec la foret reglee a la main
  (0.7733) est de l'ordre du bruit du jeu de test.
- Le budget de 120 s a dure 842 s : un essai xgboost a pris 784 s a lui seul. Le budget est
  verifie entre deux essais, pas pendant un essai.
- L'AUC de validation interne de FLAML (0.80) est plus haute que l'AUC de test (0.77) :
  le meilleur essai est choisi sur la validation, il est donc un peu optimiste.
- Fuite (src/fuite.py) : avec la colonne nb_relances_recouvrement, AUC test = 1.0 ; en production
  (colonne a 0) AUC = 0.5 et recall = 0. FLAML ne l'a pas detecte, il a juste utilise la colonne.

## Commentaire (5 lignes)
1. Logistique : modele de reference a garder pour justifier toute complexite supplementaire.
2. Reglage manuel : utile quand on connait le domaine et qu'on veut maitriser chaque reglage.
3. FLAML local : donne en 10 s un modele aussi bon que des heures d'essais manuels, sans cout.
4. Plateformes cloud : interessantes pour une equipe sans infrastructure, mais payantes et peu reversibles.
5. Dans tous les cas, verifier les variables (fuite) et les biais reste a la charge du data scientist.
