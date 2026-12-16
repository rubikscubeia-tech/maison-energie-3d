"""Tests supplémentaires pour le simulateur maison-energie-3d.

Valeurs calculées à la main d'après simulateur.py (fonctions simuler et
comparer), puis vérifiées par exécution. Ajoutés par qwen-norris.
"""
from simulateur import simuler, comparer


def test_deficit_purement_reseau():
    """1 kWh consommé, rien produit : 1 kWh acheté, 300 gCO2 à 300 g/kWh."""
    r = simuler([0.0], [1.0], [300.0])
    assert r["achat_reseau_kwh"] == 1.0
    assert r["co2_g"] == 300.0


def test_surplus_perdu_sans_batterie():
    """4 kWh produits, 1 consommé, pas de batterie : 3 kWh perdus."""
    r = simuler([4.0], [1.0], [100.0])
    assert r["solaire_perdu_kwh"] == 3.0
    assert r["achat_reseau_kwh"] == 0.0


def test_batterie_pleine_capacite():
    """Batterie pleine au départ : tout le surplus est perdu, charge inchangée."""
    r = simuler([2.0], [0.0], [100.0], capacite_batterie=5.0,
                charge_depart=5.0, rendement=1.0)
    assert r["charge_finale_kwh"] == 5.0
    assert r["solaire_perdu_kwh"] == 2.0


def test_rendement_perte_de_charge():
    """Rendement 0,5 : stocker 2 kWh ne consomme que 1 kWh de batterie ;
    restituer 1 kWh en demande laisse la charge à 3 kWh (départ 4)."""
    r = simuler([2.0, 0.0], [0.0, 1.0], [100.0, 100.0],
                capacite_batterie=5.0, charge_depart=4.0, rendement=0.5)
    assert r["charge_finale_kwh"] == 3.0
    assert r["achat_reseau_kwh"] == 0.0


def test_comparer_evite_achat():
    """La batterie évite de l'achat et du CO2 sur un cycle stocker puis restituer."""
    c = comparer([2.0, 0.0], [0.0, 2.0], [100.0, 100.0],
                 capacite_batterie=5.0, rendement=1.0)
    assert c["sans_batterie"]["achat_reseau_kwh"] == 2.0
    assert c["avec_batterie"]["achat_reseau_kwh"] == 0.0
    assert c["achat_evite_kwh"] == 2.0
    assert c["co2_evite_g"] == 200.0


if __name__ == "__main__":
    test_deficit_purement_reseau()
    test_surplus_perdu_sans_batterie()
    test_batterie_pleine_capacite()
    test_rendement_perte_de_charge()
    test_comparer_evite_achat()
    print("Tous les tests supplémentaires passent (5/5).")
