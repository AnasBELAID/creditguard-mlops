"""Champs du formulaire CreditGuard partages par les sites Flask (libelles et bornes de l'API)."""
CHAMPS = [  # (nom, libelle, minimum, maximum)
    ("LIMIT_BAL", "Plafond de credit (NT$)", 1_000, 2_000_000),
    ("SEX", "Sexe (1 homme, 2 femme)", 1, 2),
    ("EDUCATION", "Education (1 master+, 2 universite, 3 lycee, 4 autre)", 1, 4),
    ("MARRIAGE", "Situation (1 marie, 2 celibataire, 3 autre)", 1, 3),
    ("AGE", "Age (annees)", 18, 100),
] + [(f"PAY_{i}", f"Retard mois -{n} (PAY_{i}, -2 a 9)", -2, 9)
     for n, i in enumerate([0, 2, 3, 4, 5, 6], start=1)] \
  + [(f"BILL_AMT{i}", f"Releve mois -{i} (NT$)", -1_000_000, 5_000_000) for i in range(1, 7)] \
  + [(f"PAY_AMT{i}", f"Paiement mois -{i} (NT$)", 0, 5_000_000) for i in range(1, 7)]
