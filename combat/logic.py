import random


def _stat(stats, noms, defaut=50):
    for n in noms:
        if n in stats:
            return stats[n]
    return defaut


def get_stats(pokemon):
    s = pokemon.stats
    return {
        "nom": pokemon.nom,
        "pv": _stat(s, ["hp", "pv"]),
        "attaque": _stat(s, ["attack", "attaque"]),
        "defense": _stat(s, ["defense", "défense"]),
        "vitesse": _stat(s, ["speed", "vitesse"]),
    }


def calculer_degats(attaquant, defenseur, puissance=50):
    base = ((attaquant["attaque"] / max(1, defenseur["defense"])) * puissance) / 5 + 2
    return max(1, int(base * random.uniform(0.85, 1.0)))


def simuler_combat(pokemon_a, pokemon_b):
    combattants = {"a": get_stats(pokemon_a), "b": get_stats(pokemon_b)}
    pv = {"a": combattants["a"]["pv"], "b": combattants["b"]["pv"]}
    journal = []
    tour = 1

    while pv["a"] > 0 and pv["b"] > 0 and tour <= 100:
        journal.append(f"--- Tour {tour} ---")

        if combattants["a"]["vitesse"] >= combattants["b"]["vitesse"]:
            ordre = [("a", "b"), ("b", "a")]
        else:
            ordre = [("b", "a"), ("a", "b")]

        for att, cible in ordre:
            if pv["a"] <= 0 or pv["b"] <= 0:
                break
            degats = calculer_degats(combattants[att], combattants[cible])
            pv[cible] = max(0, pv[cible] - degats)
            journal.append(
                f"{combattants[att]['nom']} inflige {degats} dégâts à "
                f"{combattants[cible]['nom']} (PV restants : {pv[cible]})"
            )
        tour += 1

    gagnant = "a" if pv["a"] > pv["b"] else "b"
    return {"gagnant": gagnant, "pv": pv, "journal": journal}