from django.contrib import admin
from django.urls import path
from verification import views

urlpatterns = [
    path("", views.verifier, name="verifier"),             # la page de controle
    path("admin/", admin.site.urls),                       # l'administration
]
