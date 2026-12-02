# Documentation des tests

/!\ Attention : `Ce projet pokedex à été réalisé à 4 mais dans le cadre du cours sur les test et l'intégartion continue, moi Steeven j'ai écris des tests et mis en place un pipeline CI.`

Pour les tests, j'utilise l'outil fourni par Django (`django.test`), qui repose sur `unittest`, le framework de test natif de Python. Chaque test tourne sur une base de données temporaire, créée au lancement puis supprimée à la fin, donc la vraie base n'est jamais touchée. Pour le test dans le navigateur, j'utilise Selenium avec Firefox.

Pour lancer tous les tests :

```bash
python manage.py test
```

## Tests unitaires

### Calcul des dégâts (`combat/tests.py`)

Ce test appelle la fonction `calculer_degats` avec une attaque très faible contre une défense énorme, puis vérifie que le résultat vaut au moins 1. Dans un combat, une attaque ne doit jamais faire 0 dégât, sinon un combat pourrait ne jamais se terminer.

```python
att = {"attaque": 1}
defense = {"defense": 999}
degats = calculer_degats(att, defense, 3)
self.assertGreaterEqual(degats, 1)
```

### Enregistrement d'un Pokémon (`pokemon/tests.py`)

Ce test crée un Pokémon à la main (un `PokemonDto`) et l'enregistre avec `PokemonRepository.save`. Il vérifie ensuite que le Pokémon a bien été créé en base, qu'il n'y en a qu'un seul et que son numéro, son nom et ses types sont corrects. C'est cette fonction que le script d'import utilise pour remplir le Pokédex : si elle enregistre mal les données, tout le site affiche des informations fausses.

```python
pokemon, created = PokemonRepository.save(dto)

self.assertTrue(created)
self.assertEqual(Pokemon.objects.count(), 1)
self.assertEqual(pokemon.nom, "pikachu")
```

## Tests d'intégration

### Combat entre deux équipes (`combat/tests.py`)

Ce test crée deux équipes, l'une avec un Pokémon très fort et l'autre avec un Pokémon très faible, puis ouvre la page du combat. Il vérifie que la page s'affiche et que l'équipe la plus forte gagne. Le combat est la fonctionnalité principale du projet, et ce test fait travailler ensemble l'URL, la vue, la base de données, la logique du combat et la page HTML.

```python
url = reverse("combat_equipes", args=[self.equipe_a.id, self.equipe_b.id])
response = self.client.get(url)

self.assertEqual(response.status_code, 200)
self.assertEqual(response.context["gagnant_nom"], "Team A")
```

### Combat avec une équipe vide (`combat/tests.py`)

Ce test lance un combat alors qu'une des deux équipes n'a aucun Pokémon. Il vérifie qu'on revient sur la page de choix avec le message d'erreur. Le but est de s'assurer que le site prévient l'utilisateur au lieu de planter.

```python
response = self.client.get(url)

self.assertTemplateUsed(response, "combat/choix.html")
self.assertContains(response, "Chaque équipe doit contenir au moins un Pokémon.")
```

## Tests du front

### Affichage de la page des équipes (`equipes/tests.py`)

Ce test ouvre la page « Mes équipes » et vérifie qu'elle s'affiche avec son titre et le bouton « Créer l'équipe ». C'est la page d'entrée pour gérer les équipes : sans elle, l'utilisateur ne peut rien faire.

```python
response = self.client.get("/equipes/")

self.assertEqual(response.status_code, 200)
self.assertContains(response, "Créer l'équipe")
```

### Création d'une équipe par le formulaire (`equipes/tests.py`)

Ce test envoie le formulaire de création avec le nom « Team Rocket », comme si l'utilisateur cliquait sur le bouton. Il vérifie que le message de réussite s'affiche et que l'équipe existe bien en base.

```python
response = self.client.post("/equipes/creer/", {"nom": "Team Rocket"}, follow=True)

self.assertContains(response, "a été créée")
self.assertTrue(Equipe.objects.filter(nom="Team Rocket").exists())
```

### Création d'une équipe dans un vrai navigateur (`equipes/tests.py`)

Ce test fait la même chose que le précédent, mais avec un vrai navigateur piloté par Selenium : Firefox ouvre la page, tape le nom dans le champ et clique sur le bouton. Il vérifie ensuite que le message de réussite apparaît à l'écran. Contrairement aux autres tests, celui-ci teste le site tel qu'un utilisateur le voit. Il faut avoir Firefox installé pour le lancer.

```python
self.navigateur.get(self.live_server_url + "/equipes/")
self.navigateur.find_element(By.NAME, "nom").send_keys("Team Rocket")
self.navigateur.find_element(By.CLASS_NAME, "eq-btn").click()

message = self.navigateur.find_element(By.CLASS_NAME, "alert-success")
self.assertIn("Team Rocket", message.text)
```

## Intégration continue (CI)

J'ai mis en place une CI avec GitHub Actions. Le fichier `.github/workflows/ci.yml` décrit ce que GitHub doit faire : à chaque push sur `main` et à chaque pull request, il prépare une machine Linux, installe Python et les dépendances du projet, puis lance tous les tests.

Si un test échoue, la CI passe au rouge et on le voit tout de suite dans l'onglet « Actions » du repo et en bas de la pull request. Comme on travaille à quatre sur le projet, ça permet de vérifier qu'une modification ne casse pas ce qui marchait déjà avant de la fusionner dans `main`.

Le test Selenium tourne aussi en CI : les machines Ubuntu de GitHub ont déjà Firefox installé, et le test s'exécute sans ouvrir de fenêtre.

```yaml
on:
  push:
    branches: [main]
  pull_request:

steps:
  - uses: actions/checkout@v4
  - uses: actions/setup-python@v5
    with:
      python-version: "3.12"
  - run: pip install -r requirements.txt
  - run: python manage.py test
```

La machine prêtée par GitHub est vide au départ, c'est pour ça que les deux premières étapes sont nécessaires :

- `actions/checkout@v4` récupère le code du repo sur la machine. Sans cette étape, il n'y aurait aucun fichier du projet et rien à tester.
- `actions/setup-python@v5` installe la version de Python demandée, ici la 3.12, pour pouvoir ensuite installer les dépendances et lancer les tests.

Ce sont des actions toutes prêtes fournies par GitHub. Le `@v4` et le `@v5` indiquent la version utilisée.
