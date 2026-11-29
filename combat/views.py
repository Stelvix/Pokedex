from django.shortcuts import render, get_object_or_404
from pokemon.models import Pokemon
from .logic import simuler_combat


def combat(request, id_a, id_b):
    a = get_object_or_404(Pokemon, pk=id_a)
    b = get_object_or_404(Pokemon, pk=id_b)

    resultat = simuler_combat(a, b)
    gagnant = a if resultat["gagnant"] == "a" else b

    return render(request, "combat/combat.html", {
        "a": a,
        "b": b,
        "journal": resultat["journal"],
        "gagnant": gagnant,
    })