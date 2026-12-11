# CreditGuard MLOps : prediction du defaut de paiement

Projet de fin de module "Deploiement d'IA", EMSI, 5IASD, 2026-2027.

## 1. Contexte

Une banque veut savoir quels clients risquent de ne pas payer leur carte de credit le mois prochain.
Si elle le sait a temps, un conseiller peut appeler le client et lui proposer un echeancier.

Notre modele donne une probabilite de defaut. A partir de 0.3, on signale le client. On a pris 0.3 et pas 0.5
car rater un vrai defaut coute plus cher a la banque qu'un appel pour rien.

On a repris la demarche du fil rouge "fraude" des TP et on l'a appliquee au credit. On suit aussi un client de
reference, la ligne 1891 du jeu de test. Son score est 0.6502. On le verifie a chaque etape : s'il change,
c'est qu'on a casse quelque chose.

## 2. Donnees (TP1)

Les donnees viennent de UCI (id 350). Ce sont 30 000 clients d'une banque de Taiwan, d'avril a septembre 2005.
Il y a 23 variables :

- le plafond de credit (LIMIT_BAL), le sexe, l'education, la situation familiale et l'age ;
- les retards de paiement des six derniers mois (PAY_0, PAY_2 a PAY_6) ;
- les factures (BILL_AMT1 a 6) et les paiements (PAY_AMT1 a 6) de ces six mois.

## 3. Analyse exploratoire (TP1)

Le notebook est `notebooks/01_eda.ipynb`.

- Aucune valeur manquante, mais 35 lignes en double.
- 22.1 % de defauts. Un modele qui repond toujours "pas de defaut" aurait deja 78 % de bonnes reponses.
  On n'utilise donc pas l'accuracy mais l'AUC, le F1 et le rappel.
- PAY_0 est la variable la plus liee au defaut (correlation 0.325). Avec deux mois de retard ou plus,
  plus d'un client sur deux fait defaut.
- LIMIT_BAL va dans l'autre sens (-0.154) : plus le plafond est haut, moins il y a de defauts.
- EDUCATION contient les codes 0, 5 et 6, et MARRIAGE le code 0. La documentation n'en parle pas.

## 4. Suivi des essais avec MLflow (TP2)

Chaque entrainement est enregistre dans MLflow avec ses reglages, ses scores, la version des donnees et le commit Git.
Le pipeline fait un run parent et trois runs enfants (preparer, entrainer, evaluer).

Le modele n'entre dans le registre que si son AUC est d'au moins 0.76. L'alias `production` indique la version a
utiliser. Pour revenir en arriere, il suffit de deplacer l'alias.

Notre meilleure foret aleatoire reglee a la main (500 arbres, profondeur 12) a une AUC de 0.7733.

## 5. Versions des donnees avec DVC (TP3)

Git garde le code, DVC garde les donnees. On a deux versions :

- v1 : les 30 000 lignes brutes ;
- v2 : 29 965 lignes, sans les doublons, avec EDUCATION 0/5/6 remplace par 4 et MARRIAGE 0 remplace par 3.

`dvc repro` relance seulement les etapes qui ont change. Ce pipeline donne une AUC de 0.7709 avec une foret
de 300 arbres.

## 6. AutoML avec FLAML (TP4 et TP5)

FLAML cherche tout seul le meilleur modele pendant un temps donne.

| Approche | AUC test | F1 test | Temps machine |
|---|---|---|---|
| Regression logistique | 0.7160 | 0.4979 | 0.3 s |
| Foret reglee a la main | 0.7733 | 0.5256 | 7.8 s par essai |
| FLAML 10 s | 0.7735 | 0.5315 | 10.6 s |
| FLAML 60 s | 0.7718 | 0.5306 | 61 s |
| FLAML 120 s | 0.7718 | 0.5306 | 842 s |

Chercher plus longtemps n'a rien apporte. Le budget de 120 s a meme dure 842 s, parce que FLAML ne coupe pas
un essai en cours et qu'un essai XGBoost a pris 784 s.

On a aussi teste une fuite de donnees : une colonne qui n'est connue qu'apres le defaut. L'AUC monte a 1.0,
mais en production le modele ne detecte plus rien. FLAML ne l'a pas vu.

Pour la production, on a relance FLAML pendant 90 s et compare son modele a la foret :

| | LightGBM (FLAML) | Foret (a la main) |
|---|---|---|
| AUC | 0.7718 | 0.7733 |
| Taille | 0.06 Mo | 44.52 Mo |
| Temps de reponse median | 24.6 ms | 118.7 ms |

On a choisi LightGBM. Il perd 0.0015 d'AUC mais il repond 4 fois plus vite et il est 700 fois plus petit.
C'est la version 6 de `creditguard-model`.

## 7. Automatisation (TP6)

Prefect relance le pipeline chaque lundi a 6 h. Si l'AUC est sous 0.76, le flow s'arrete et personne n'est notifie.
On l'a verifie avec une profondeur de 1 : AUC 0.7546, modele refuse.

GitHub Actions teste le code a chaque push : ruff, pytest, pipeline complet, regle d'AUC.

Les deux se completent. GitHub Actions verifie le code, Prefect surveille le modele sur les nouvelles donnees.

## 8. Explicabilite et biais (TP7)

Pour le client de reference, SHAP part de la moyenne (0.2113) et arrive a 0.6502 :

| Variable | Effet SHAP |
|---|---|
| PAY_0 = 2 | +0.306 |
| PAY_2 = 2 | +0.057 |
| LIMIT_BAL = 30 000 | +0.042 |
| BILL_AMT1 = 29 412 | -0.041 |
| PAY_4 = 2 | +0.038 |
| PAY_3 = 2 | +0.034 |

Le client est signale surtout parce qu'il a deux mois de retard depuis plusieurs mois. LIME donne les memes causes
principales, mais ses chiffres changent un peu a chaque tirage.

Un modele simple a lire marche moins bien : 0.7376 d'AUC pour la regression logistique, 0.7234 pour un arbre de
profondeur 3.

Pour les biais, le modele detecte aussi bien les defauts des femmes (0.532) que ceux des hommes (0.534).
Mais il se trompe plus souvent en signalant les hommes : 16.6 % de fausses alertes contre 11.7 %.

## 9. API (TP9)

L'API est faite avec FastAPI. Elle a trois adresses : `/health`, `/v1/model-info` et `/v1/predict`.
Le modele est charge une seule fois au demarrage.

Les protections :

- une cle dans l'en-tete X-API-Key (401 si elle est fausse) ;
- les 23 variables sont verifiees avec leurs bornes (422 sinon) ;
- 60 requetes par minute et par cle (429 au-dela) ;
- blocage d'une adresse IP apres 10 fausses cles en une minute ;
- un journal avec un numero de requete, sans aucune donnee du client.

On a attaque une version volontairement mal faite, puis la bonne :

| Attaque | Version mal faite | Notre API |
|---|---|---|
| Lire le reseau | cle et donnees visibles | illisible (HTTPS) |
| Deviner la cle | trouvee en 11 essais | bloquee apres 10 essais |
| Envoyer des valeurs fausses | 4 acceptees sur 6 | 6 refusees sur 6 |
| Provoquer une erreur | affiche 6 610 caracteres de details internes | message court |
| 100 requetes d'un coup | toutes acceptees | 48 refusees |

Charger le modele une seule fois compte beaucoup quand il est gros. Avec la foret de 44.5 Mo, recharger a chaque
appel fait passer de 96 ms a 293.8 ms. Avec deux processus au lieu d'un, on passe de 149 a 269 requetes par seconde.

## 10. Docker et Kubernetes (TP8)

On a fait le TP9 avant le TP8, pour mettre la vraie API dans le conteneur.

L'image pese 699 Mo (160 Mo compressee). Elle ne tourne pas en root et ne contient pas la cle. En copiant les
bibliotheques avant le code, une reconstruction prend 3.2 s au lieu de 74.2 s.

Sur Kubernetes (kind), on a fait ces essais avec un client qui appelle l'API sans arret :

| Essai | Resultat |
|---|---|
| 2 pods | 85 et 84 reponses |
| 4 pods | 30, 25, 17 et 29 reponses |
| Suppression d'un pod | remplace en 7 s environ, 0 erreur |
| Mise a jour 1.0 vers 2.0 | 0 erreur |
| Version 2.1 en panne | les anciens pods continuent, 0 erreur |
| Retour arriere | 0 erreur |

Pendant les essais, WSL s'est mis a jour tout seul et a coupe Docker. On a relance Docker, le cluster est revenu,
et on a refait les mesures interrompues.

## 11. Applications web (TP10)

Le site Flask contient le modele. La version 1 ne verifie rien : avec un plafond de -5, elle repond 0.6713 comme si
c'etait normal. La version 2 verifie les bornes et refuse.

Le site Django appelle l'API. Il garde l'historique dans une base, visible dans l'administration. Si l'API est
arretee, il affiche un message simple.

La difference se voit quand le modele change. Avec Flask il faut remettre le site en ligne. Avec Django on change
seulement l'API.

## 12. Application mobile (TP10)

Elle est faite avec React Native (Expo). L'ecran a quatre etats : saisie, chargement, resultat, erreur.
Si l'API ne repond pas au bout de 8 s, l'application abandonne et l'affiche.

Dans un navigateur, il faut autoriser l'application dans l'API (CORS), sinon le navigateur bloque l'appel.
La cle du mobile est differente de celle du serveur, car on peut toujours lire ce qu'il y a dans une application.

## 13. Plan de tests

Le detail est dans `reports/tp10_bilan.md`.

| Test | Resultat |
|---|---|
| Client de reference (mobile et Django) | 0.6502 |
| Plafond de -5 | refuse avec un message |
| Mauvaise cle | refusee avec un message |
| Conteneur arrete | message, pas de plantage |
| API qui ne repond pas | abandon apres 8.1 s |
| Sans CORS | bloque par le navigateur |
| Plafond de -5 dans Django | refuse, l'API n'est meme pas appelee |

Le numero affiche a l'ecran se retrouve dans le journal du conteneur. Par exemple `ee2a1cbe` pour le mobile et
`8512ee07` pour Django.

Il y a aussi 28 tests automatiques. Ils passent tous. Sur GitHub, les 18 tests de l'API sont sautes car le
modele n'est pas dans le depot.

Le client de reference donne 0.6502 partout : script, API, Docker, Kubernetes, Flask, Django et mobile.

## 14. Limites

- Les donnees ont 20 ans et viennent de Taiwan. Il faudrait reentrainer avant de l'utiliser ailleurs.
- Le modele n'est pas tres precis : 47 % des clients signales ne font pas defaut, et 47 % des defauts sont rates.
  Il doit aider un conseiller, pas decider a sa place.
- Il y a plus de fausses alertes chez les hommes. Il faut le surveiller.
- Kubernetes tourne sur un seul PC. Si le PC s'arrete, tout s'arrete.
- L'application mobile a ete testee dans un navigateur, pas sur un vrai telephone.
- Les applications appellent l'API en HTTP. Pour une vraie mise en ligne, il faut du HTTPS partout.
- Les plateformes cloud d'AutoML (Vertex, SageMaker, Azure) n'ont pas ete testees car elles sont payantes.
