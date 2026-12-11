# TP08 - Bilan (Docker et Kubernetes)

Image creditguard-api:1.0 (python:3.13-slim, utilisateur 10001). Cluster kind "tp-mlops", Kubernetes v1.37.0.

## Les trois avantages

| Avantage | Mesure obtenue |
|---|---|
| Coherence | client de reference : machine 0.6502 / Docker 0.6502 / Kubernetes 0.6502 |
| Portabilite | archive .tar de 153 Mo ; image 426ff569ddd2 avant et apres docker save / load |
| Evolutivite | 2 pods : 85 et 84 reponses ; 4 pods : 30, 25, 17 et 29 ; pod supprime remplace en 7 s environ |

## Docker

| Mesure | Valeur |
|---|---|
| Taille de l'image | 699 Mo sur le disque, 160 Mo compressee |
| Premiere construction | 104 s |
| Reconstruction apres 1 ligne modifiee, bon ordre (bibliotheques puis code) | 3.2 s |
| Reconstruction apres 1 ligne modifiee, mauvais ordre (tout copie d'abord) | 74.2 s |
| Memoire du conteneur | 119.5 Mio |

Docker garde une couche en cache tant que ce qu'elle copie n'a pas change. Dans le mauvais ordre,
une ligne de code modifiee oblige a reinstaller toutes les bibliotheques.

## Kubernetes (client dans le cluster, 33 requetes toutes les 2 s)

| Test | Resultat |
|---|---|
| Suppression d'un pod (4 pods) | 0 erreur, nouveau pod pret en 7 s environ |
| Mise a jour 1.0 vers 2.0, essai 1 | 0 erreur, les deux versions repondent ensemble pendant 10 s environ |
| Mise a jour 1.0 vers 2.0, essai 2 | 0 erreur |
| Version 2.1 en panne (modele absent) | nouveau pod en CrashLoopBackOff, 0 erreur pour le client |
| kubectl rollout undo | retour a la 2.0, 0 erreur |

La version en panne ne coupe pas le service : avec maxUnavailable 0, Kubernetes garde les deux anciens
pods tant que le nouveau n'est pas pret. C'est la readinessProbe qui dit s'il est pret.

## Problemes rencontres

- USER app refuse par runAsNonRoot : Kubernetes ne verifie qu'un numero. Corrige avec USER 10001.
- Pendant les essais, WSL s'est mis a jour tout seul et a arrete Docker. Apres le redemarrage de Docker,
  le cluster est revenu tout seul. Les mesures interrompues ont ete refaites.
- Premiere mesure de la mise a jour ecartee (3 erreurs) : le Service venait d'etre recree et le client
  n'avait pas commence a mesurer avant la fin de la mise a jour.
