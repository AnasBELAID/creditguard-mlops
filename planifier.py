"""TP6 bloc D1 : deploiement "hebdomadaire" servi par ce processus (chaque lundi a 6 h).
Laisser tourner ; Ctrl + C (ou arret par PID) pour arreter."""
from flow_mlops import reentrainement

if __name__ == "__main__":
    reentrainement.serve(name="hebdomadaire", cron="0 6 * * 1")
