from django.test import TestCase

from pokemon.models import Pokemon
from pokemon.DTOs.pokemonDtos import PokemonDto
from pokemon.Repository.pokemonRepository import PokemonRepository


class PokemonTestCase(TestCase):
    def test_repository_save_pokemon(self):
        # Arrange : je prépare un PokemonDto
        dto = PokemonDto(
            numero=25,
            nom="pikachu",
            image="https://exemple.com/pikachu.png",
            types=["electric"],
            stats={"hp": 35, "attack": 55},
            taille=4,
            poids=60,
            capacites=["static"],
        )

        # Act : j'enregistre le DTO en base
        pokemon, created = PokemonRepository.save(dto)

        # Assert : le Pokémon est bien créé en base avec les bonnes données
        self.assertTrue(created)
        self.assertEqual(Pokemon.objects.count(), 1)
        self.assertEqual(pokemon.numero, 25)
        self.assertEqual(pokemon.nom, "pikachu")
        self.assertEqual(pokemon.types, ["electric"])
