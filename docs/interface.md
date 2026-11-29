# Interface graphique et Pokédex (Personne B — Tifenn)

Cette partie gère **l'affichage visuel du Pokédex**, **la mise en forme des fiches Pokémon**, **les animations CSS** et **la navigation** entre les 251 Pokémon fournis par `Steeven` . Elle fournit également le gabarit graphique commun aux modules **Équipes** (`Alexander`) et **Combats** (`Jordy`).

---

## 1. Choix graphiques et technologies

| Outil / Technologie | Version | Rôle dans l'interface |
|---------------------|---------|-----------------------|
| **Templates Django** (`HTML`) | 5.2.19 | Héritage de gabarits (`base.html`), boucles, filtres (`stringformat`, `capfirst`) |
| **Bootstrap** | 5.3.3 | Grille responsive, alignements (`d-flex`, `container`), formulaires (`form-select`) |
| **CSS personnalisé** (`theme.css`) | CSS3 | Variables `:root`, palette des 18 types, barres de stats, animations `@keyframes` |
| **Google Fonts (`Nunito`)** | — | Typographie arrondie (graisses `500`, `700`, `800`) adaptée à l'univers Pokémon |

### Charte graphique principale

- **Couleur d'accentuation (`--accent`) :** `#D12A45` (rouge Pokédex de l'en-tête commun).
- **Arrière-plan de page (`--page-bg`) :** `#F5F6FA` (gris très clair pour faire ressortir les cartes).
- **Couleur du texte (`--ink`) :** `#1B1B2F` (bleu nuit profond, plus doux et lisible que le noir pur).

### Palette dynamique des 18 types

Chaque carte d'accueil et chaque en-tête de fiche applique dynamiquement la classe `.type-{{ types.0 }}` correspondant au type principal renvoyé par PokéAPI :

| Type | Classe CSS | Code Hex | Type | Classe CSS | Code Hex |
|------|------------|----------|------|------------|----------|
| Normal | `.type-normal` | `#CBCB9A` | Combat | `.type-fighting` | `#E07A72` |
| Feu | `.type-fire` | `#F59A5B` | Poison | `.type-poison` | `#C27FC2` |
| Eau | `.type-water` | `#7FA6F5` | Sol | `.type-ground` | `#E0C068` |
| Électrik | `.type-electric` | `#F8D030` | Vol | `.type-flying` | `#B7A6F5` |
| Plante | `.type-grass` | `#78C850` | Psy | `.type-psychic` | `#F9789E` |
| Glace | `.type-ice` | `#98D8D8` | Insecte | `.type-bug` | `#BFCB4B` |
| Roche | `.type-rock` | `#CDB75A` | Spectre | `.type-ghost` | `#B9A3E3` |
| Dragon | `.type-dragon` | `#9B7BF8` | Ténèbres | `.type-dark` | `#A08C7C` |
| Acier | `.type-steel` | `#C4C4D8` | Fée | `.type-fairy` | `#F2AFC0` |

---

## 2. Architecture des fichiers

```text
pokemon/
├── interface.py                       # Formatage des stats (pourcentages, niveaux) et labels FR
├── views.py                           # Vues Django : accueil, fiche détaillée, redirection par numéro
├── urls.py                            # Routes URL de l'application Pokédex
├── static/
│   └── pokemon/
│       ├── css/
│       │   └── theme.css              # Feuille de style complète (thème, 18 types, fiches, logo)
│       └── img/
│           └── logo.png               # Logo détouré du Pokédex affiché dans l'en-tête
└── templates/
    └── pokemon/
        ├── base.html                  # Gabarit commun (en-tête rouge, logo animé, recherche)
        ├── accueil.html               # Grille d'accueil des 251 Pokémon
        └── fiche.html                 # Fiche détaillée d'un Pokémon
```

| Fichier | Responsabilité |
|---------|----------------|
| `pokemon/templates/pokemon/base.html` | Structure HTML commune à tout le projet : charge Bootstrap, `theme.css`, `equipes.css`, affiche le logo animé et le formulaire de recherche rapide par numéro. |
| `pokemon/templates/pokemon/accueil.html` | Affiche la grille des 251 Pokémon sous forme de cartes colorées avec numéro formaté (`#001`), sprite et badges de types. |
| `pokemon/templates/pokemon/fiche.html` | Affiche la fiche complète d'un Pokémon : en-tête coloré, sélecteur déroulant, image débordante sur le panneau blanc, mensurations, talents, barres de statistiques et navigation Précédent / Suivant. |
| `pokemon/static/pokemon/css/theme.css` | Centralise les variables CSS, la palette des 18 types, la mise en page des fiches et l'animation `@keyframes flotteLogo`. |
| `pokemon/interface.py` | Couche de présentation : traduit les noms des stats en français, calcule les pourcentages sur `255` et attribue les niveaux visuels (`bas`, `moyen`, `haut`). |

---

## 3. Fonctionnement interne et préparation des données

### Chaîne de rendu d'une page

```text
PokemonRepository  ──►  views.py  ──►  interface.py  ──►  Template HTML  ──►  Navigateur
  (Modèle SQLite)      (Contrôleur)   (Mise en forme)    (Rendu Jinja/Django)
```

1. **Récupération (`views.py`) :**
   - `accueil(request)` récupère la liste complète via `PokemonRepository.get_all()`.
   - `fiche(request, numero)` récupère le Pokémon ciblé (`get_by_numero(numero)`), calcule les numéros `precedent` (`numero - 1` si `> 1`) et `suivant` (`numero + 1` si `< 251`), et transmet la liste complète pour le menu déroulant.
   - `aller(request)` traite le formulaire de l'en-tête (`GET ?numero=...`) et redirige vers `/pokemon/<numero>/`.

2. **Transformation des données (`interface.py` & `views.py`) :**
   - **Unités physiques :** PokéAPI stocke la taille en décimètres et le poids en hectogrammes. La vue les divise par `10` pour afficher des **mètres (`m`)** et des **kilogrammes (`kg`)**.
   - **Statistiques de combat :** `preparer_stats()` accepte aussi bien le dictionnaire `{"hp": 35, ...}` issu de `PokeaApiService` que le format brut PokéAPI, calcule `round(valeur / 255 * 100)` pour la largeur de la barre et détermine sa couleur :
     - **`niveau-bas` (`< 60`) :** rouge-orange (`#E4572E`)
     - **`niveau-moyen` (`60` à `89`) :** ambre (`#B7790A`)
     - **`niveau-haut` (`≥ 90`) :** vert (`#2E9E5B`)
   - **Total des statistiques :** Somme des 6 statistiques de base affichée en bas du tableau.

3. **Animations et finitions visuelles (`theme.css`) :**
   - **Logo de l'en-tête (`.site-logo`) :** Flottement vertical continu sur 3 secondes (`@keyframes flotteLogo`), mis en pause au survol avec un léger agrandissement (`scale(1.1)`) et une inclinaison (`rotate(-4deg)`).
   - **Image débordante (`.fiche-image`) :** Positionnée avec `margin-bottom: -110px` et `z-index: 2` pour chevaucher la transition entre l'en-tête coloré et le panneau blanc `.fiche-corps`.

---

## 4. Guide d'intégration pour les autres modules (Équipes & Combats)

Pour que les pages des modules **Équipes (Personne C)** et **Combats (Personne D)** héritent automatiquement de l'en-tête, du logo animé et des styles :

1. **Étendre le gabarit principal en haut du template HTML :**

```django
{% extends "pokemon/base.html" %}
{% block title %}Mon titre de page - Pokédex{% endblock %}
{% block content %}
  <!-- Contenu spécifique du module -->
{% endblock %}
```

2. **Réutiliser les classes CSS existantes :**
   - Badges de types : `<span class="type-badge type-{{ type_nom }}">{{ type_nom }}</span>`
   - Cartes blanches arrondies : `.carte-pokemon` ou `.fiche-corps`

---

## 5. Problèmes fréquents et solutions

| Problème | Cause probable | Solution |
|----------|----------------|----------|
| Le CSS ou le logo modifié ne s'affiche pas | Cache du navigateur | Forcer le rechargement complet avec `Ctrl + F5` (ou incrémenter `?v=...` dans `base.html`) |
| Image ou feuille de style en erreur `404` | Balise `{% load static %}` manquante ou mauvais chemin | Vérifier `{% load static %}` en ligne 1 du template et le dossier `pokemon/static/pokemon/` |
| Erreur `Page not found (404)` sur `/pokemon/1/` | Base SQLite vide | Exécuter `python manage.py import_pokemons` |
| Barres de stats vides | Format de `stats` inattendu | Vérifier que `preparer_stats()` dans `pokemon/interface.py` gère bien les dictionnaires `{"hp": ...}` |