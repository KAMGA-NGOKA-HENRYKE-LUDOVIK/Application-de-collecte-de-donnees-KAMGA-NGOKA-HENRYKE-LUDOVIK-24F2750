"""
analysis/stats.py
-----------------
Fonctions d'analyse descriptive des données Commerce/Ventes.
Améliorations : cache des résultats + limite de lignes pour l'efficacité.
"""

import statistics
import os
from collections import Counter
from functools import lru_cache
from datetime import datetime

# ─── CACHE ────────────────────────────────────────────────────────────────────
# Stocke le dernier résultat calculé pour éviter de tout recalculer à chaque requête
_cache = {
    "stats":        None,   # derniers résultats calculés
    "last_count":   0,      # nombre de réponses lors du dernier calcul
    "last_modified": None,  # date de modification du CSV lors du dernier calcul
}

MAX_ROWS = 500  # Limite de lignes chargées pour l'efficacité


def get_csv_modified_time(filepath: str) -> float | None:
    """Retourne la date de dernière modification du CSV."""
    try:
        return os.path.getmtime(filepath)
    except Exception:
        return None


def compute_stats(responses: list[dict], csv_path: str = None) -> dict:
    """
    Calcule les statistiques descriptives avec cache intelligent.
    - Si les données n'ont pas changé → retourne le cache instantanément.
    - Si nouvelles données → recalcule et met à jour le cache.
    - Limite à MAX_ROWS lignes pour l'efficacité.
    """
    global _cache

    # Limite à MAX_ROWS pour l'efficacité
    if len(responses) > MAX_ROWS:
        responses = responses[-MAX_ROWS:]  # garde les plus récentes

    current_count    = len(responses)
    current_modified = get_csv_modified_time(csv_path) if csv_path else None

    # ── Vérification du cache ──────────────────────────────────────────────────
    cache_valid = (
        _cache["stats"] is not None and
        _cache["last_count"] == current_count and
        (current_modified is None or _cache["last_modified"] == current_modified)
    )

    if cache_valid:
        return _cache["stats"]  # ← Retour instantané depuis le cache

    # ── Calcul complet ────────────────────────────────────────────────────────
    result = _compute(responses)

    # Mise à jour du cache
    _cache["stats"]         = result
    _cache["last_count"]    = current_count
    _cache["last_modified"] = current_modified

    return result


def _compute(responses: list[dict]) -> dict:
    """Calcule toutes les statistiques descriptives."""

    # ── Variables numériques ──────────────────────────────────────────────────
    ages          = _extract_numeric(responses, "age")
    montants      = _extract_numeric(responses, "montant_achat")
    frequences    = _extract_numeric(responses, "frequence_achat")
    satisfactions = _extract_numeric(responses, "satisfaction")

    # ── Variables catégorielles ───────────────────────────────────────────────
    genres     = _extract_categorical(responses, "genre")
    villes     = _extract_categorical(responses, "ville")
    categories = _extract_categorical(responses, "categorie_produit")
    canaux     = _extract_categorical(responses, "canal_achat")

    return {
        "total_reponses":    len(responses),
        "age":               numeric_stats(ages,          "Âge"),
        "montant_achat":     numeric_stats(montants,      "Montant d'achat (FCFA)"),
        "frequence_achat":   numeric_stats(frequences,    "Fréquence d'achat (par mois)"),
        "satisfaction":      numeric_stats(satisfactions, "Satisfaction (1-5)"),
        "genre":             freq_stats(genres,           "Genre"),
        "ville":             freq_stats(villes,           "Ville"),
        "categorie_produit": freq_stats(categories,       "Catégorie de produit"),
        "canal_achat":       freq_stats(canaux,           "Canal d'achat"),
    }


def _extract_numeric(responses: list[dict], key: str) -> list[float]:
    """
    Extrait et convertit les valeurs numériques d'une clé.
    Gère aussi le format "X-Y" (tranches) en prenant le milieu.
    Ex: "6000-9000" → 7500.0
    """
    result = []
    for r in responses:
        val = r.get(key)
        if val is None or val == "":
            continue
        val = str(val).strip()
        # Format tranche "6000-9000"
        if "-" in val:
            parts = val.split("-")
            try:
                a, b = float(parts[0]), float(parts[1])
                result.append((a + b) / 2)  # milieu de la tranche
                continue
            except (ValueError, IndexError):
                pass
        # Format nombre simple
        try:
            result.append(float(val))
        except (ValueError, TypeError):
            continue
    return result


def _extract_categorical(responses: list[dict], key: str) -> list[str]:
    """Extrait les valeurs catégorielles non vides d'une clé."""
    return [r.get(key, "").strip() for r in responses if r.get(key, "").strip()]


def numeric_stats(values: list[float], label: str) -> dict:
    """Calcule moyenne, médiane, mode, min, max, écart-type, quartiles."""
    if not values:
        return {"label": label, "count": 0}

    n      = len(values)
    mean   = sum(values) / n
    median = statistics.median(values)
    stdev  = statistics.pstdev(values)
    sorted_vals = sorted(values)

    # Quartiles Q1 et Q3
    q1 = sorted_vals[n // 4]
    q3 = sorted_vals[(3 * n) // 4]

    try:
        mode = statistics.mode(values)
    except statistics.StatisticsError:
        mode = None

    return {
        "label":      label,
        "count":      n,
        "moyenne":    round(mean, 2),
        "mediane":    round(median, 2),
        "mode":       mode,
        "min":        min(values),
        "max":        max(values),
        "etendue":    round(max(values) - min(values), 2),
        "ecart_type": round(stdev, 2),
        "q1":         round(q1, 2),
        "q3":         round(q3, 2),
        "valeurs":    sorted_vals,  # pour histogramme
    }


def freq_stats(values: list[str], label: str) -> dict:
    """Calcule les fréquences absolues et relatives."""
    if not values:
        return {"label": label, "count": 0, "frequences": []}

    counter = Counter(values)
    total   = len(values)

    frequences = [
        {
            "valeur":              k,
            "effectif":            v,
            "frequence_relative":  round(v / total * 100, 1)
        }
        for k, v in counter.most_common()
    ]

    return {
        "label":      label,
        "count":      total,
        "frequences": frequences,
        "mode":       counter.most_common(1)[0][0],
    }


def invalidate_cache():
    """Invalide le cache manuellement (appelé après chaque nouvelle réponse)."""
    global _cache
    _cache["stats"]         = None
    _cache["last_count"]    = 0
    _cache["last_modified"] = None
