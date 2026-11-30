# Système de combat (<ton nom>)

Combat entre **deux équipes** de Pokémon, contre **un autre joueur** (autre équipe existante) ou contre **une IA** (équipe aléatoire).

## Règles

- Chaque équipe envoie son premier Pokémon, le plus **rapide** attaque en premier.
- Dégâts : `((attaque / défense) × 50) / 5 + 2`, multipliés par un facteur aléatoire entre 0,85 et 1 (minimum 1).
- Un Pokémon à 0 PV est **K.O.** et le suivant entre. L'équipe sans Pokémon debout perd.

## Fichiers

| Fichier | Rôle |
|---------|------|
| `combat/logic.py` | Moteur : stats, dégâts, simulation, journal d'événements |
| `combat/views.py` | Vues : choix, combat entre équipes, combat contre l'IA |
| `combat/urls.py` | Routes `/combat/`, `/combat/<id_a>/<id_b>/`, `/combat/ia/<id_a>/` |
| `combat/templates/combat/choix.html` | Choix de son équipe et de l'adversaire |
| `combat/templates/combat/combat.html` | Cartes d'équipes, barres de PV, déroulement du combat |

Fichiers existants modifiés : `pokedex/settings.py` (`'combat'` dans `INSTALLED_APPS`), `pokedex/urls.py` (route `combat/`) et `pokemon/templates/pokemon/base.html` (bouton **Combat**).

## Fonctionnement

1. `choix` affiche le formulaire, puis redirige vers `combat_equipes` ou `combat_ia`.
2. La vue charge les équipes (pour l'IA : tirage aléatoire sans doublon, même taille que l'équipe du joueur).
3. `simuler_combat_equipes` joue le combat sur des copies des stats (la base n'est pas modifiée) et renvoie le gagnant et un journal d'événements (`tour`, `envoi`, `attaque`, `ko`) que le template affiche.

## Limites

Types et attaques non pris en compte, IA sans stratégie, combat automatique et non enregistré en base.