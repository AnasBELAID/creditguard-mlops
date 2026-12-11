# TP7 - Explicabilite : resultats a reprendre dans le rapport

Modele explique : creditguard-model v6 (@production), LightGBM. Client de reference : ligne 1891 du test, P = 0.6502.

## SHAP / LIME pour le client de reference

| Variable (valeur) | SHAP (probabilite) | LIME, 2 000 voisins, graine 0 | Stable sur 5 graines ? |
|---|---|---|---|
| PAY_0 = 2 | +0.306 | +0.228 | oui : +0.212 a +0.228 |
| PAY_2 = 2 | +0.057 | +0.066 | oui : +0.062 a +0.080 |
| LIMIT_BAL = 30000 | +0.042 | +0.057 | oui : +0.057 a +0.073 |
| BILL_AMT1 = 29412 | -0.041 | absent du top 8 | non : absent (graine 0) ou -0.025 a -0.034 |
| PAY_4 = 2 | +0.038 | +0.040 | oui : +0.031 a +0.047 |
| PAY_3 = 2 | +0.034 | +0.049 | oui : +0.038 a +0.054 |

Efficacite SHAP : base 0.2113 + somme des contributions = 0.6502 = prediction.
Les nombres SHAP et LIME ne se comparent pas directement : SHAP part de la moyenne de la population,
LIME est le coefficient d'une regle ("PAY_0 > 0") dans un modele lineaire local.

## Phrase pour le client

"Votre score est eleve surtout parce que vos paiements ont deux mois de retard depuis plusieurs mois,
avec un plafond de credit bas ; le montant de votre facture, lui, ne joue pas contre vous."

## Compromis performance / lisibilite (test, seuil 0.3, 1 326 defauts)

| Modele | AUC | F1 | Defauts detectes | Explicable sans outil ? |
|---|---|---|---|---|
| LightGBM (production) | 0.7718 | 0.5306 | 707 | non, il faut SHAP |
| Logistique, montants bruts | 0.7160 | 0.4979 | 596 | oui (coefficients) |
| Logistique, log1p(montants) | 0.7376 | 0.5145 | 681 | oui : cote x 1.6 par mois de retard |
| Arbre profondeur 3 (8 feuilles) | 0.7234 | 0.5067 | 607 | oui : 3 questions |
| Arbre profondeur 6 (45 feuilles) | 0.7476 | 0.5059 | 619 | difficilement |

Chemin du client dans l'arbre de profondeur 3 : PAY_0 > 1.5, puis BILL_AMT1 > 2207.5, puis PAY_6 <= 1.0 -> feuille 13, P = 0.677.

## Points pour les questions

- Permutation et coupures LightGBM : AGE fait 6.2 % des coupures mais sa permutation ne coute rien (-0.0003 d'AUC).
  Les coupures comptent l'usage pendant l'entrainement, la permutation mesure l'effet reel sur le test.
- Beeswarm : PAY_0 eleve pousse vers le defaut (jusqu'a +0.43) ; LIMIT_BAL eleve tire vers le non-defaut.
- BILL_AMT1 tire vers le bas pour le client de reference (grosse facture, compte actif) et pousse vers le haut
  pour le client de test le plus risque (ligne 3214, facture figee a 2 400, aucun paiement, P = 0.8958, vrai defaut).
- Biais : rappel identique entre femmes et hommes (0.53) mais faux positifs plus eleves chez les hommes (0.166 contre 0.117).
