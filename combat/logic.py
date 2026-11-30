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
        "image": pokemon.image,
        "types": pokemon.types,
        "pv": _stat(s, ["hp", "pv"]),
        "attaque": _stat(s, ["attack", "attaque"]),
        "defense": _stat(s, ["defense", "défense"]),
        "vitesse": _stat(s, ["speed", "vitesse"]),
    }


def calculer_degats(attaquant, defenseur, puissance=50):
    base = ((attaquant["attaque"] / max(1, defenseur["defense"])) * puissance) / 5 + 2
    return max(1, int(base * random.uniform(0.85, 1.0)))


def simuler_combat_equipes(equipe_a, equipe_b):
    """equipe_a et equipe_b sont des listes de Pokemon (objets du modèle)."""
    camps = {
        "a": [get_stats(p) for p in equipe_a],
        "b": [get_stats(p) for p in equipe_b],
    }
    for liste in camps.values():
        for s in liste:
            s["pv_max"] = s["pv"]

    index = {"a": 0, "b": 0}
    nouveau = {"a": True, "b": True}
    numero = {"a": 1, "b": 2}
    journal = []
    tour = 1

    while (index["a"] < len(camps["a"]) and index["b"] < len(camps["b"])
           and tour <= 500):
        actifs = {c: camps[c][index[c]] for c in ("a", "b")}

        for c in ("a", "b"):
            if nouveau[c]:
                journal.append({
                    "type": "envoi", "cote": c, "equipe": numero[c],
                    "nom": actifs[c]["nom"], "image": actifs[c]["image"],
                })
                nouveau[c] = False

        journal.append({"type": "tour", "numero": tour})

        if actifs["a"]["vitesse"] >= actifs["b"]["vitesse"]:
            ordre = ("a", "b")
        else:
            ordre = ("b", "a")

        for att in ordre:
            cible = "b" if att == "a" else "a"
            if actifs[att]["pv"] <= 0 or actifs[cible]["pv"] <= 0:
                break
            degats = calculer_degats(actifs[att], actifs[cible])
            actifs[cible]["pv"] = max(0, actifs[cible]["pv"] - degats)
            journal.append({
                "type": "attaque", "cote": att,
                "attaquant": actifs[att]["nom"], "image": actifs[att]["image"],
                "cible": actifs[cible]["nom"], "degats": degats,
                "pv": actifs[cible]["pv"], "pv_max": actifs[cible]["pv_max"],
                "pct": int(actifs[cible]["pv"] * 100 / max(1, actifs[cible]["pv_max"])),
            })
            if actifs[cible]["pv"] == 0:
                journal.append({"type": "ko", "cote": cible, "nom": actifs[cible]["nom"]})
                index[cible] += 1
                nouveau[cible] = True
        tour += 1

    restants = {c: sum(1 for s in camps[c] if s["pv"] > 0) for c in ("a", "b")}
    gagnant = "a" if restants["a"] > restants["b"] else "b"

    for liste in camps.values():
        for s in liste:
            s["ko"] = s["pv"] <= 0
            s["pct"] = int(s["pv"] * 100 / max(1, s["pv_max"]))

    return {"gagnant": gagnant, "equipes": camps, "journal": journal}