from django import forms

BORNES = {"LIMIT_BAL": ("Plafond de credit (NT$)", 1_000, 2_000_000),
          "SEX": ("Sexe (1 homme, 2 femme)", 1, 2),
          "EDUCATION": ("Education (1 master+, 2 universite, 3 lycee, 4 autre)", 1, 4),
          "MARRIAGE": ("Situation (1 marie, 2 celibataire, 3 autre)", 1, 3),
          "AGE": ("Age (annees)", 18, 100)}
BORNES |= {f"PAY_{i}": (f"Retard PAY_{i} (-2 a 9)", -2, 9) for i in [0, 2, 3, 4, 5, 6]}
BORNES |= {f"BILL_AMT{i}": (f"Releve mois -{i} (NT$)", -1_000_000, 5_000_000) for i in range(1, 7)}
BORNES |= {f"PAY_AMT{i}": (f"Paiement mois -{i} (NT$)", 0, 5_000_000) for i in range(1, 7)}


class ClientForm(forms.Form):                              # validation faite par Django
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for nom, (libelle, mini, maxi) in BORNES.items():  # memes bornes que l'API
            self.fields[nom] = forms.IntegerField(label=libelle, min_value=mini, max_value=maxi)
