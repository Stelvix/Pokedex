from django.urls import path
from . import views

urlpatterns = [
    path("<int:id_a>/<int:id_b>/", views.combat, name="combat"),
]