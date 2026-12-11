# Model Card - creditguard-model (version servie par l'alias production)

## Modele
Nom et version dans le registre MLflow : creditguard-model, version 6, alias production.
Famille et reglages : LightGBM (LGBMClassifier) trouve par FLAML en 90 s ; 97 arbres, 4 feuilles par arbre,
learning_rate 0.329, colsample_bytree 0.873, min_child_samples 10, max_bin 63, reg_alpha 0.060, reg_lambda 0.155.
Run d'origine (MLflow) : automl-90s, run 99332530 (experience creditguard-automl-deploiement), copie de creditguard-automl v1.
Seuil de decision : 0.3 (un client est signale si P(defaut) >= 0.3).

## Objectif et usage prevu
Estimer la probabilite qu'un titulaire de carte de credit soit en defaut de paiement le mois suivant.
Le score sert a prioriser un contact preventif (rappel, proposition d'echeancier) par un conseiller.

## Usages exclus
Refuser ou resilier un credit automatiquement, sans revue humaine : 47 % des clients signales ne font pas defaut (precision 0.528).
Decider sur un groupe de la variable EDUCATION "autre" : 90 clients seulement dans le test, AUC 0.43 (pas mieux que le hasard).
Utiliser le modele sur une autre population (autre pays, autre epoque) sans le reevaluer.

## Donnees
Fichier : data/raw/credit_default.csv, version DVC v2 (md5 bb669904c381471d0d5818548fce079d), 29 965 lignes, 23 variables,
6 630 defauts (22.1 %). Decoupage stratifie 80/20 (random_state 42) : 23 972 lignes d'entrainement, 5 993 de test (1 326 defauts).
Origine : donnees reelles, UCI id 350 "Default of Credit Card Clients", Taiwan, avril a septembre 2005.
Nettoyage v2 : 35 doublons retires ; EDUCATION 0/5/6 -> 4 ; MARRIAGE 0 -> 3 (codes absents de la documentation).

## Performances (jeu de test, 5 993 clients, seuil 0.3)
AUC : 0.7718   F1 : 0.5306   precision : 0.528   rappel : 0.533   matrice [[4035, 632], [619, 707]].
Reference : foret aleatoire reglee a la main AUC 0.7733 ; logistique AUC 0.716. Latence mediane 25 ms, fichier 0.06 Mo.

## Methodes d'explicabilite
Globale : importance par permutation (perte d'AUC, 10 melanges) et SHAP TreeExplainer en probabilite (400 clients, fond de 100).
Locale : SHAP waterfall (base + somme des contributions = prediction, verifie a 4 decimales) et LIME (2 000 voisins).
Variables les plus influentes : PAY_0 (retard du dernier mois) tres loin devant, puis LIMIT_BAL, BILL_AMT1, PAY_2.
Client de reference (ligne 1891 du test) : P = 0.6502 ; PAY_0 = 2 apporte +0.31, PAY_2..PAY_5 = 2 environ +0.16 au total.
LIME donne les memes causes principales ; ses poids changent d'un tirage a l'autre (PAY_0 entre +0.19 et +0.24 a 500 voisins).

## Equite (biais) - jeu de test, seuil 0.3
SEX : rappel identique (0.532 femmes, 0.534 hommes) ; faux positifs plus eleves chez les hommes (0.166 contre 0.117).
AGE : rappel de 0.49 (30-39 ans) a 0.63 (50 ans et plus) ; faux positifs de 0.117 a 0.159 ; AUC de 0.766 a 0.783.
EDUCATION : AUC 0.75 a 0.78 sur les trois grands groupes ; groupe "autre" trop petit pour conclure (90 clients, 5 defauts).
SEX, AGE et EDUCATION sont des entrees du modele mais pesent peu (permutation <= 0.0014 d'AUC, SHAP moyen <= 0.006).

## Comparaison avec un modele interpretable
Logistique avec log1p des montants : AUC 0.7376, 681 defauts detectes sur 1 326 (LightGBM : 707). Cote x 1.6 par mois de retard.
Arbre de profondeur 3 (8 regles) : AUC 0.7234, 607 defauts detectes ; regle principale "PAY_0 > 1.5".
Ecart de 0.03 a 0.05 d'AUC : LightGBM garde l'avantage, avec SHAP pour expliquer chaque decision.

## Limites et risques connus
Donnees de 2005 a Taiwan : le comportement des clients et la monnaie (NT$) ne sont pas ceux d'aujourd'hui.
Le modele s'appuie surtout sur l'historique de retards : un nouveau client sans historique est mal evalue.
SHAP et LIME decrivent le modele, pas une causalite. LIME est instable : ne jamais communiquer un seul tirage.
Variables protegees (SEX, AGE) presentes en entree : leur effet est faible mais doit etre surveille.

## Recommandations d'utilisation et de surveillance
Toujours une revue humaine avant toute action negative pour le client ; donner la phrase d'explication SHAP au conseiller.
Surveiller chaque semaine (workflow Prefect) : AUC >= 0.76, sinon le modele n'est pas promu.
Surveiller tous les mois l'ecart de faux positifs entre hommes et femmes (actuellement 0.049) et entre classes d'age.
Reentrainer si la distribution de PAY_0 ou LIMIT_BAL change nettement.

## Tracabilite
Run des explications (experience creditguard-explicabilite) : xai-creditguard-model-v6, run 1bab62e5.
Tags du run : modele_version, modele_run_id, donnees_md5, commit git. Tag de la version du registre : explications_run.
Auteurs : equipe projet CreditGuard (5IASD, EMSI).   Date : 2026-12-11.   Prochaine revue : 2027-03-11 ou a chaque nouvelle version.
