from django.db import models


class Verification(models.Model):                          # une ligne de la base par verification
    date = models.DateTimeField(auto_now_add=True)
    plafond = models.IntegerField("plafond (LIMIT_BAL)")
    age = models.IntegerField()
    retard_dernier_mois = models.IntegerField("retard (PAY_0)")
    donnees = models.JSONField("23 variables envoyees")
    probabilite = models.FloatField()
    defaut = models.BooleanField()
    version_modele = models.CharField(max_length=40)
    id_requete = models.CharField(max_length=16)           # le meme identifiant que le journal de l'API

    class Meta:
        ordering = ["-date"]

    def __str__(self):
        return f"{self.id_requete} : {self.probabilite}"
