"""Tests du simulateur. Lancer : python3 test_simulateur.py

Le relecteur doit relancer ces tests lui-même et recopier le résultat réel.
"""

from simulateur import simuler, comparer, meilleure_heure

# Journée type : solaire le jour, consommation matin et soir.
SOLAIRE = [0, 0, 0, 0, 0, 0, 0.2, 0.6, 1.2, 1.8, 2.2, 2.5,
           2.5, 2.2, 1.8, 1.2, 0.6, 0.2, 0, 0, 0, 0, 0, 0]
CONSO = [0.3, 0.3, 0.3, 0.3, 0.3, 0.5, 0.8, 1.0, 0.6, 0.5, 0.5, 0.7,
         0.9, 0.6, 0.5, 0.5, 0.7, 1.0, 1.4, 1.6, 1.2, 0.8, 0.5, 0.3]
CARBONE = [80] * 6 + [250] * 3 + [60] * 9 + [300] * 4 + [100] * 2


def test_sans_batterie_achete_le_deficit():
    r = simuler([0.0], [2.0], [100])
    assert r["achat_reseau_kwh"] == 2.0
    assert r["co2_g"] == 200.0


def test_surplus_sans_batterie_est_perdu():
    r = simuler([3.0], [1.0], [100])
    assert r["achat_reseau_kwh"] == 0.0
    assert r["solaire_perdu_kwh"] == 2.0


def test_batterie_stocke_puis_restitue():
    # 2 kWh de surplus, rendement parfait, puis 2 kWh de déficit.
    r = simuler([2.0, 0.0], [0.0, 2.0], [100, 100],
                capacite_batterie=5.0, rendement=1.0)
    assert r["achat_reseau_kwh"] == 0.0
    assert r["charge_finale_kwh"] == 0.0


def test_batterie_pleine_ne_stocke_plus():
    r = simuler([10.0], [0.0], [100], capacite_batterie=4.0, rendement=1.0)
    assert r["charge_finale_kwh"] == 4.0
    assert r["solaire_perdu_kwh"] == 6.0


def test_journee_type_batterie_reduit_achat_et_co2():
    c = comparer(SOLAIRE, CONSO, CARBONE, capacite_batterie=5.0)
    assert c["achat_evite_kwh"] > 0
    assert c["co2_evite_g"] > 0
    print("Journée type, batterie 5 kWh :")
    print("  achat réseau sans batterie :",
          c["sans_batterie"]["achat_reseau_kwh"], "kWh,",
          c["sans_batterie"]["co2_g"], "gCO2")
    print("  achat réseau avec batterie :",
          c["avec_batterie"]["achat_reseau_kwh"], "kWh,",
          c["avec_batterie"]["co2_g"], "gCO2")
    print("  évité :", c["achat_evite_kwh"], "kWh et",
          c["co2_evite_g"], "gCO2")


def test_entrees_invalides_refusees():
    for args in [([1.0], [1.0, 2.0], [100]),
                 ([0.0], [0.0], [100])]:
        try:
            if len(args[0]) == len(args[1]):
                simuler(*args, capacite_batterie=1.0, charge_depart=2.0)
            else:
                simuler(*args)
        except ValueError:
            continue
        raise AssertionError("une entrée invalide a été acceptée")


def test_meilleure_heure_utilise_le_surplus_solaire():
    heure, co2, achat = meilleure_heure(SOLAIRE, CONSO, CARBONE, 1.0)
    assert achat == 0.0 and co2 == 0.0
    print(f"Lave-linge de 1 kWh : lancer à {heure}h, 0 gCO2 (surplus solaire).")


if __name__ == "__main__":
    test_sans_batterie_achete_le_deficit()
    test_surplus_sans_batterie_est_perdu()
    test_batterie_stocke_puis_restitue()
    test_batterie_pleine_ne_stocke_plus()
    test_journee_type_batterie_reduit_achat_et_co2()
    test_entrees_invalides_refusees()
    test_meilleure_heure_utilise_le_surplus_solaire()
    print("Tous les tests passent (7/7).")
