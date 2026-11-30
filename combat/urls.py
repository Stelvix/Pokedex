from django.urls import path
from . import views

urlpatterns = [
    path("", views.choix, name="combat_choix"),
    path("ia/<int:id_a>/", views.combat_ia, name="combat_ia"),
    path("<int:id_a>/<int:id_b>/", views.combat_equipes, name="combat_equipes"),
]