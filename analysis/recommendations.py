"""
analysis/recommendations.py
----------------------------
Génère 8 recommandations de produits selon :
- La catégorie choisie
- Le genre (Homme / Femme)
- Le montant (tranche ex: "9000-12000")
"""

# ── Catalogue complet ─────────────────────────────────────────────────────────

CATALOGUE = {
    "Vêtements": {
        "Femme": [
            {"name": "Robe d'été",       "icon": "👗", "base": 8000},
            {"name": "Jupe longue",      "icon": "👗", "base": 6000},
            {"name": "Blouse",           "icon": "👚", "base": 5000},
            {"name": "Tailleur",         "icon": "🧥", "base": 15000},
            {"name": "Débardeur",        "icon": "👕", "base": 3000},
            {"name": "Ensemble pagne",   "icon": "🪡", "base": 12000},
            {"name": "Legging",          "icon": "🩱", "base": 4000},
            {"name": "Veste femme",      "icon": "🧥", "base": 10000},
            {"name": "Robe de soirée",   "icon": "👗", "base": 20000},
            {"name": "Chemisier",        "icon": "👚", "base": 7000},
        ],
        "Homme": [
            {"name": "Polo",             "icon": "👕", "base": 6000},
            {"name": "Chemise",          "icon": "👔", "base": 8000},
            {"name": "Jean",             "icon": "👖", "base": 10000},
            {"name": "Pantalon chino",   "icon": "👖", "base": 9000},
            {"name": "T-shirt",          "icon": "👕", "base": 3000},
            {"name": "Veste homme",      "icon": "🧥", "base": 15000},
            {"name": "Costume",          "icon": "🤵", "base": 35000},
            {"name": "Short",            "icon": "🩲", "base": 4000},
            {"name": "Ensemble pagne",   "icon": "🪡", "base": 12000},
            {"name": "Boubou",           "icon": "🧕", "base": 8000},
        ],
    },
    "Électronique": {
        "_": [
            {"name": "Écouteurs",        "icon": "🎧", "base": 5000},
            {"name": "Câble USB-C",      "icon": "🔌", "base": 1500},
            {"name": "Batterie externe", "icon": "🔋", "base": 8000},
            {"name": "Clé USB 32Go",     "icon": "💾", "base": 3000},
            {"name": "Casque audio",     "icon": "🎧", "base": 12000},
            {"name": "Adaptateur HDMI",  "icon": "📺", "base": 4000},
            {"name": "Souris sans fil",  "icon": "🖱️", "base": 6000},
            {"name": "Clavier USB",      "icon": "⌨️", "base": 8000},
            {"name": "Webcam HD",        "icon": "📷", "base": 15000},
            {"name": "Enceinte Bluetooth","icon": "🔊", "base": 10000},
        ],
    },
    "Téléphonie": {
        "_": [
            {"name": "Coque téléphone",  "icon": "📱", "base": 1500},
            {"name": "Verre trempé",     "icon": "🔲", "base": 1000},
            {"name": "Chargeur rapide",  "icon": "⚡", "base": 4000},
            {"name": "Écouteurs intra",  "icon": "🎧", "base": 3000},
            {"name": "Support voiture",  "icon": "🚗", "base": 2500},
            {"name": "Batterie externe", "icon": "🔋", "base": 8000},
            {"name": "Câble USB",        "icon": "🔌", "base": 1500},
            {"name": "Selfie stick",     "icon": "🤳", "base": 3000},
            {"name": "Support bureau",   "icon": "📲", "base": 2000},
            {"name": "Chargeur sans fil","icon": "📡", "base": 6000},
        ],
    },
    "Alimentation": {
        "_": [
            {"name": "Panier de fruits", "icon": "🍎", "base": 3000},
            {"name": "Légumes frais",    "icon": "🥦", "base": 2000},
            {"name": "Poulet",           "icon": "🍗", "base": 5000},
            {"name": "Poisson fumé",     "icon": "🐟", "base": 4000},
            {"name": "Riz (5kg)",        "icon": "🍚", "base": 3500},
            {"name": "Huile (5L)",       "icon": "🫙", "base": 6000},
            {"name": "Farine (5kg)",     "icon": "🌾", "base": 3000},
            {"name": "Café 250g",        "icon": "☕", "base": 2500},
            {"name": "Lait en poudre",   "icon": "🥛", "base": 4000},
            {"name": "Biscuits",         "icon": "🍪", "base": 1500},
        ],
    },
    "Cosmétiques": {
        "Femme": [
            {"name": "Crème visage",     "icon": "🧴", "base": 5000},
            {"name": "Rouge à lèvres",   "icon": "💄", "base": 3000},
            {"name": "Fond de teint",    "icon": "🪞", "base": 8000},
            {"name": "Mascara",          "icon": "👁️", "base": 4000},
            {"name": "Parfum femme",     "icon": "🌸", "base": 10000},
            {"name": "Shampoing",        "icon": "🚿", "base": 3000},
            {"name": "Gel douche",       "icon": "🧼", "base": 2500},
            {"name": "Vernis ongles",    "icon": "💅", "base": 2000},
            {"name": "Huile capillaire", "icon": "💆", "base": 4000},
            {"name": "Lait corporel",    "icon": "🧴", "base": 3500},
        ],
        "Homme": [
            {"name": "Gel après-rasage", "icon": "🪒", "base": 4000},
            {"name": "Déodorant",        "icon": "🧴", "base": 2000},
            {"name": "Parfum homme",     "icon": "💨", "base": 10000},
            {"name": "Crème hydratante", "icon": "🧴", "base": 3500},
            {"name": "Shampoing",        "icon": "🚿", "base": 3000},
            {"name": "Gel coiffant",     "icon": "💈", "base": 2500},
            {"name": "Savon visage",     "icon": "🧼", "base": 2000},
            {"name": "Mousse à raser",   "icon": "🪒", "base": 3000},
            {"name": "Lait corporel",    "icon": "🧴", "base": 3500},
            {"name": "Rasoir",           "icon": "🪒", "base": 5000},
        ],
    },
    "Maison & Mobilier": {
        "_": [
            {"name": "Canapé 3 places",  "icon": "🛋️", "base": 80000},
            {"name": "Table à manger",   "icon": "🪑", "base": 50000},
            {"name": "Chaise",           "icon": "🪑", "base": 10000},
            {"name": "Coussin déco",     "icon": "🛋️", "base": 3000},
            {"name": "Tapis salon",      "icon": "🏠", "base": 15000},
            {"name": "Rideau",           "icon": "🪟", "base": 8000},
            {"name": "Lampe de bureau",  "icon": "💡", "base": 6000},
            {"name": "Miroir mural",     "icon": "🪞", "base": 12000},
            {"name": "Étagère",          "icon": "🗄️", "base": 20000},
            {"name": "Nappe de table",   "icon": "🍽️", "base": 4000},
        ],
    },
    "Autre": {
        "_": [
            {"name": "Sac à dos",        "icon": "🎒", "base": 8000},
            {"name": "Carnet",           "icon": "📓", "base": 1500},
            {"name": "Stylos (lot)",     "icon": "✏️", "base": 1000},
            {"name": "Calculatrice",     "icon": "🧮", "base": 5000},
            {"name": "Parapluie",        "icon": "☂️", "base": 3000},
            {"name": "Montre",           "icon": "⌚", "base": 10000},
            {"name": "Lunettes soleil",  "icon": "🕶️", "base": 5000},
            {"name": "Ceinture",         "icon": "👜", "base": 4000},
            {"name": "Portefeuille",     "icon": "👛", "base": 6000},
            {"name": "Casquette",        "icon": "🧢", "base": 3000},
        ],
    },
}


def get_recommendations(categorie: str, genre: str, montant_str: str) -> list[dict]:
    """
    Retourne 8 produits recommandés selon la catégorie, le genre et le montant.
    
    - Sélectionne les produits dont le prix est dans la tranche ou proche
    - Ajuste les prix à afficher dans la tranche
    - Retourne exactement 8 produits
    """
    # Extraire la tranche de montant
    try:
        parts = montant_str.split("-")
        low   = int(parts[0])
        high  = int(parts[1])
    except Exception:
        low, high = 0, 999999

    # Récupérer le catalogue selon catégorie + genre
    cat_data = CATALOGUE.get(categorie, CATALOGUE["Autre"])

    # Cherche d'abord par genre, sinon "_" (neutre)
    if genre in cat_data:
        items = cat_data[genre]
    elif "_" in cat_data:
        items = cat_data["_"]
    else:
        # Prend le premier disponible
        items = list(cat_data.values())[0]

    # Trier par proximité avec la tranche
    def score(item):
        base = item["base"]
        if low <= base <= high:
            return 0  # dans la tranche → priorité max
        elif base < low:
            return low - base  # en dessous
        else:
            return base - high  # au dessus

    sorted_items = sorted(items, key=score)

    # Prendre les 8 meilleurs et formater le prix avec variation
    import random
    random.seed(42)  # résultats stables mais variés

    # Générer 8 prix variés dans la tranche
    step   = (high - low) // 9 if high > low else 1000
    prices = [low + step * (i + 1) for i in range(8)]
    # Mélanger légèrement pour un aspect naturel
    prices = [p + random.randint(-step//3, step//3) for p in prices]
    # S'assurer que tous les prix restent dans la tranche
    prices = [max(low + 100, min(high - 100, p)) for p in prices]
    random.shuffle(prices)

    result = []
    for i, item in enumerate(sorted_items[:8]):
        display_price = prices[i]
        result.append({
            "name":  item["name"],
            "icon":  item["icon"],
            "price": f"{display_price:,} FCFA".replace(",", " "),
        })

    # Si moins de 8, compléter avec des items génériques
    while len(result) < 8:
        result.append({
            "name":  "Produit varié",
            "icon":  "🛒",
            "price": f"{random.randint(low+100, high-100):,} FCFA".replace(",", " "),
        })

    return result
