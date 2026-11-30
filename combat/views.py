import random

from django.shortcuts import render, get_object_or_404, redirect
from django.urls import reverse

from equipes.models import Equipe
from pokemon.models import Pokemon
from .logic import simuler_combat_equipes


def choix(request):
    if request.method == "POST":
        id_a = request.POST["a"]
        adversaire = request.POST["b"]
        if adversaire == "ia":
            return redirect("combat_ia", id_a=id_a)
        return redirect("combat_equipes", id_a=id_a, id_b=adversaire)
    return render(request, "combat/choix.html", {"equipes": Equipe.objects.all()})


def _afficher(request, nom_a, liste_a, nom_b, liste_b, rejouer_url):
    if not liste_a or not liste_b:
        return render(request, "combat/choix.html", {
            "equipes": Equipe.objects.all(),
            "erreur": "Chaque équipe doit contenir au moins un Pokémon.",
        })

    resultat = simuler_combat_equipes(liste_a, liste_b)
    gagnant = resultat["gagnant"]
    camps = [
        {"nom": nom_a, "pokemons": resultat["equipes"]["a"], "gagne": gagnant == "a"},
        {"nom": nom_b, "pokemons": resultat["equipes"]["b"], "gagne": gagnant == "b"},
    ]
    return render(request, "combat/combat.html", {
        "camps": camps,
        "gagnant_nom": nom_a if gagnant == "a" else nom_b,
        "journal": resultat["journal"],
        "rejouer_url": rejouer_url,
    })


def combat_equipes(request, id_a, id_b):
    equipe_a = get_object_or_404(Equipe, pk=id_a)
    equipe_b = get_object_or_404(Equipe, pk=id_b)
    return _afficher(
        request,
        equipe_a.nom, list(equipe_a.pokemons.all()),
        equipe_b.nom, list(equipe_b.pokemons.all()),
        reverse("combat_equipes", args=[id_a, id_b]),
    )


def combat_ia(request, id_a):
    equipe_a = get_object_or_404(Equipe, pk=id_a)
    liste_a = list(equipe_a.pokemons.all())

    pks = list(Pokemon.objects.values_list("pk", flat=True))
    taille = min(len(liste_a), len(pks))
    tirage = random.sample(pks, taille)
    liste_b = list(Pokemon.objects.filter(pk__in=tirage))

    return _afficher(
        request,
        equipe_a.nom, liste_a,
        "Équipe IA", liste_b,
        reverse("combat_ia", args=[id_a]),
    )