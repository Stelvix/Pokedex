from django.test import TestCase
from django.urls import reverse

from combat.logic import calculer_degats
from equipes.models import Equipe
from pokemon.models import Pokemon


class CalculDegatsTest(TestCase):
    def test_degats_minimum(self):
        # Arrange: on prépare les données
        att = {"attaque": 1}
        defense = {"defense": 999}

        # Act: appel de la fonction pour tester
        degats = calculer_degats(att, defense, 3)

        # Assert: vérification du résultat
        self.assertGreaterEqual(degats, 1)


class CombatEquipesIntegrationTest(TestCase):
    def setUp(self):
        # Arrange commun : un Pokémon très fort et un très faible
        self.fort = Pokemon.objects.create(
            nom="costaud", numero=1, image="https://exemple.com/1.png",
            stats={"hp": 300, "attack": 200, "defense": 200, "speed": 200},
        )
        self.faible = Pokemon.objects.create(
            nom="fragile", numero=2, image="https://exemple.com/2.png",
            stats={"hp": 10, "attack": 10, "defense": 10, "speed": 10},
        )
        self.equipe_a = Equipe.objects.create(nom="Team A")
        self.equipe_b = Equipe.objects.create(nom="Team B")

    def test_combat_entre_deux_equipes(self):
        # Arrange : chaque équipe a un Pokémon
        self.equipe_a.ajouter_pokemon(self.fort)
        self.equipe_b.ajouter_pokemon(self.faible)

        # Act : on affiche la page du combat
        url = reverse("combat_equipes", args=[self.equipe_a.id, self.equipe_b.id])
        response = self.client.get(url)

        # Assert : la page s'affiche et l'équipe la plus forte gagne
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "combat/combat.html")
        self.assertEqual(response.context["gagnant_nom"], "Team A")
        self.assertContains(response, "remporte le combat")

    def test_combat_avec_equipe_vide(self):
        # Arrange : seule l'équipe A a un Pokémon, l'équipe B est vide
        self.equipe_a.ajouter_pokemon(self.fort)

        # Act
        url = reverse("combat_equipes", args=[self.equipe_a.id, self.equipe_b.id])
        response = self.client.get(url)

        # Assert : on revient sur la page de choix avec un message d'erreur
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "combat/choix.html")
        self.assertContains(response, "Chaque équipe doit contenir au moins un Pokémon.")
