"""Simulateur Maison Énergie 3D — cœur de calcul, sans bibliothèque externe.

Entrées, heure par heure (listes de même longueur, typiquement 24) :
- solaire : production des panneaux, en kWh par heure
- conso   : consommation de la maison, en kWh par heure
- carbone : intensité carbone du réseau, en gCO2 par kWh acheté

Stratégie simple de première version :
- le surplus solaire charge la batterie, le reste est perdu ;
- le déficit est couvert par la batterie, puis par le réseau.
"""


def simuler(solaire, conso, carbone, capacite_batterie=0.0,
            charge_depart=0.0, rendement=0.9):
    if not (len(solaire) == len(conso) == len(carbone)):
        raise ValueError("solaire, conso et carbone doivent avoir la même longueur")
    if capacite_batterie < 0:
        raise ValueError("la capacité de la batterie ne peut pas être négative")
    if not 0.0 <= charge_depart <= capacite_batterie:
        raise ValueError("la charge de départ doit être entre 0 et la capacité")
    if not 0.0 < rendement <= 1.0:
        raise ValueError("le rendement doit être entre 0 exclu et 1 inclus")

    charge = charge_depart
    achete = 0.0        # kWh achetés au réseau
    co2 = 0.0           # grammes de CO2 de l'électricité achetée
    perdu = 0.0         # kWh solaires ni consommés ni stockés
    detail = []

    for h in range(len(solaire)):
        bilan = solaire[h] - conso[h]
        achat_h = 0.0
        if bilan >= 0:
            place = capacite_batterie - charge
            stocke = min(bilan * rendement, place)
            charge += stocke
            perdu += bilan - (stocke / rendement if rendement else 0.0)
        else:
            manque = -bilan
            fourni = min(charge * rendement, manque)
            charge -= fourni / rendement
            achat_h = manque - fourni
            achete += achat_h
            co2 += achat_h * carbone[h]
        detail.append({
            "heure": h,
            "solaire_kwh": solaire[h],
            "conso_kwh": conso[h],
            "achat_reseau_kwh": round(achat_h, 6),
            "charge_batterie_kwh": round(charge, 6),
        })

    return {
        "achat_reseau_kwh": round(achete, 6),
        "co2_g": round(co2, 3),
        "solaire_perdu_kwh": round(perdu, 6),
        "charge_finale_kwh": round(charge, 6),
        "detail": detail,
    }


def comparer(solaire, conso, carbone, capacite_batterie, rendement=0.9):
    """Compare la même maison sans batterie et avec batterie."""
    sans = simuler(solaire, conso, carbone)
    avec = simuler(solaire, conso, carbone,
                   capacite_batterie=capacite_batterie, rendement=rendement)
    return {
        "sans_batterie": sans,
        "avec_batterie": avec,
        "achat_evite_kwh": round(
            sans["achat_reseau_kwh"] - avec["achat_reseau_kwh"], 6),
        "co2_evite_g": round(sans["co2_g"] - avec["co2_g"], 3),
    }


def meilleure_heure(solaire, conso, carbone, besoin_kwh):
    """Heure où lancer un appareil coûte le moins de CO2.

    Le surplus solaire de l'heure couvre d'abord le besoin, le reste est
    acheté au réseau avec l'intensité carbone de cette heure.
    Renvoie (heure, co2_g, achat_kwh).
    """
    if besoin_kwh <= 0:
        raise ValueError("le besoin doit être positif")
    meilleur = None
    for h in range(len(solaire)):
        surplus = max(0.0, solaire[h] - conso[h])
        achat = max(0.0, besoin_kwh - surplus)
        co2 = achat * carbone[h]
        if meilleur is None or co2 < meilleur[1]:
            meilleur = (h, round(co2, 3), round(achat, 6))
    return meilleur
