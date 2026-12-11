import json

import requests
from django.conf import settings
from django.shortcuts import render

from .forms import ClientForm
from .models import Verification

REF = json.loads((settings.BASE_DIR.parent / "configs" / "client_reference.json").read_text())


def verifier(request):
    form = ClientForm(request.POST or None, initial=REF["valeurs"])
    resultat = erreur = None
    if form.is_valid():                                    # champs presents et dans les bornes
        donnees = form.cleaned_data
        try:
            r = requests.post(settings.API_URL, json=donnees, timeout=5,
                              headers={"X-API-Key": settings.API_KEY})
            r.raise_for_status()                           # 401, 422, 429, 500... -> exception
            resultat = r.json()
            Verification.objects.create(plafond=donnees["LIMIT_BAL"], age=donnees["AGE"],
                                        retard_dernier_mois=donnees["PAY_0"], donnees=donnees,
                                        probabilite=resultat["probabilite"],
                                        defaut=resultat["defaut"],
                                        version_modele=resultat["version_modele"],
                                        id_requete=resultat["id_requete"])
        except requests.RequestException:
            erreur = "Service de prediction indisponible, reessayez plus tard."
    return render(request, "verification/verifier.html",
                  {"form": form, "resultat": resultat, "erreur": erreur})
