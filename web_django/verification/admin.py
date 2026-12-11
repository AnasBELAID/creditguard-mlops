from django.contrib import admin

from .models import Verification


@admin.register(Verification)
class VerificationAdmin(admin.ModelAdmin):
    list_display = ["date", "plafond", "age", "retard_dernier_mois", "probabilite", "defaut",
                    "version_modele", "id_requete"]
    list_filter = ["defaut", "version_modele"]
    search_fields = ["id_requete"]
