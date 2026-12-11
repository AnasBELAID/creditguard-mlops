# Orchestrateur ou integration continue ? (TP06)

| Critere | Prefect (orchestrateur) | GitHub Actions (CI) |
|---|---|---|
| Ce qui declenche l'execution | une date (cron lundi 6 h), un Quick run dans l'interface, ou `python flow_mlops.py` | un `git push`, ou le bouton "Run workflow" |
| Ou s'execute le traitement | sur notre poste : le processus `serve` ou le worker du pool `pool-tp` | sur une machine Linux de GitHub, neuve a chaque run |
| Qui surveille, et ou | l'equipe data, dans l'interface http://127.0.0.1:4200 (Runs, Deployments, Work Pools) | les developpeurs, dans l'onglet Actions et sur le commit (coche verte ou croix rouge) |
| Ce qui se passe en cas d'echec | la tache `valider` passe en Failed, `notifier` ne tourne pas, le run est rouge ; `rejouer_pipeline` a 2 reessais | l'etape "Verifier la regle de qualite" sort avec le code 1, le job et le commit sont rouges |
| Type de tache adapte | traitement recurrent sur les vraies donnees : reentrainement, scoring par lot | controle du code a chaque modification : lint, tests, pipeline sur donnees regenerees |
| Ce qui est versionne dans Git | flow_mlops.py, planifier.py (la planification est dans le code) | .github/workflows/ci.yml, requirements-ci.txt, verifier_qualite.py |

## Mesures

- Flow normal : 4 taches Completed, AUC 0.7709 >= 0.76, notification envoyee.
- max_depth 1 : AUC 0.7546, `valider` Failed, `notifier` non execute, flow Failed.
- Deploiement `hebdomadaire` (serve) : Quick run execute par le processus serve.
  Serve arrete : le run suivant reste en attente et passe a l'etat Late (supprime ensuite).
- Deploiement `hebdomadaire-pool` (pool-tp, type process, fuseau Africa/Casablanca) :
  run execute par le worker, Completed. Pas de prefect.yaml cree (deploy lance avec --no-prompt).
- CI simulee en local (clone propre, venv neuve avec requirements-ci.txt, sans cache DVC) :
  ruff OK, 10 tests OK, donnees regenerees avec la meme empreinte md5 que la v2 (bb669904),
  dvc repro rejoue les 3 etapes, AUC 0.7709, verifier_qualite code 0.
  Avec max_depth 1 : AUC 0.7546, verifier_qualite code 1 (etape rouge).

## Conclusion

La CI verifie le code a chaque push, avant qu'il arrive en production.
Prefect execute et surveille le reentrainement chaque semaine sur notre machine.
Les deux appliquent la meme regle : AUC >= 0.76, sinon arret.
Une CI verte ne dit rien sur les donnees de la semaine prochaine, et Prefect ne teste pas le code.
Les deux sont complementaires, aucun ne remplace l'autre.
