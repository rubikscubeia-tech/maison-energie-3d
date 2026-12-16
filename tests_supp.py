"""Tests supplémentaires pour le simulateur maison-energie-3d.

Ajoutés par qwen-norris (Qwen 3.8 27B, modèle local).
"""
from simulateur import simuler_journee


def test_produit_zero():
    """Aucune production solaire : la batterie se vide."""
    result = simuler_journee(productions=[0] * 24, consommations=[10] * 24)
    assert result["batterie_fin"] <= result["batterie_debut"]


def test_consommation_zero():
    """Aucune consommation : la batterie se charge."""
    result = simuler_journee(productions=[50] * 24, consommations=[0] * 24)
    assert result["batterie_fin"] >= result["batterie_debut"]


def test_entrees_invalides():
    """Les entrées invalides sont refusées."""
    for mauvais in [[], [(-1, 10)], [(10, -5)]]:
        try:
            simuler_journee(productions=mauvais[0] if isinstance(mauvais[0], list) else [mauvais[0]] * 24,
                           consommations=mauvais[1] if len(mauvais) > 1 and isinstance(mauvais[1], list) else [mauvais[1]] * 24)
        except (ValueError, TypeError):
            continue
        raise AssertionError("une entrée invalide a été acceptée")


def test_journee_complexe():
    """Une journée avec production variable et consommation irrégulière."""
    productions = [0, 0, 10, 30, 50, 60, 70, 80, 90, 100, 90, 80, 70, 60, 50, 40, 30, 20, 10, 0, 0, 0, 0, 0]
    consommations = [20, 15, 10, 10, 15, 20, 25, 30, 35, 40, 35, 30, 25, 20, 15, 10, 15, 20, 25, 30, 35, 40, 35, 30]
    result = simuler_journee(productions=productions, consommations=consommations)
    assert "batterie_fin" in result
    assert "autopsie" in result


def test_capacite_batterie():
    """La batterie ne dépasse pas sa capacité."""
    productions = [100] * 24
    consommations = [0] * 24
    result = simuler_journee(productions=productions, consommations=consommations, capacite_batterie=500)
    assert result["batterie_fin"] <= 500


if __name__ == "__main__":
    test_produit_zero()
    test_consommation_zero()
    test_entrees_invalides()
    test_journee_complexe()
    test_capacite_batterie()
    print("Tous les tests supplémentaires passent (5/5).")
