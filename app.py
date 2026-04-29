from flask import Flask, render_template, request, redirect, url_for, jsonify, session
import csv
import os
import json
import hashlib
from datetime import datetime
from analysis.stats import compute_stats, invalidate_cache
from analysis.recommendations import get_recommendations

app = Flask(__name__)
app.secret_key = "ventesstat_secret_2024"
app.config["SESSION_PERMANENT"] = False

# ─── FICHIERS ─────────────────────────────────────────────────────────────────
DATA_FILE  = os.path.join("data", "responses.csv")
USERS_FILE = os.path.join("data", "users.json")

FIELDNAMES = [
    "timestamp", "age", "genre", "ville",
    "categorie_produit", "montant_achat",
    "frequence_achat", "canal_achat", "satisfaction"
]

# ─── UTILITAIRES ──────────────────────────────────────────────────────────────

def hash_password(password: str) -> str:
    """Chiffre le mot de passe avec SHA-256."""
    return hashlib.sha256(password.encode()).hexdigest()

def init_files():
    """Crée les fichiers nécessaires s'ils n'existent pas."""
    os.makedirs("data", exist_ok=True)
    # CSV des réponses
    if not os.path.exists(DATA_FILE):
        with open(DATA_FILE, "w", newline="", encoding="utf-8") as f:
            csv.DictWriter(f, fieldnames=FIELDNAMES).writeheader()
    # JSON des utilisateurs
    if not os.path.exists(USERS_FILE):
        with open(USERS_FILE, "w", encoding="utf-8") as f:
            json.dump([], f)

def load_users() -> list:
    """Charge les utilisateurs depuis le fichier JSON."""
    try:
        with open(USERS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return []

def save_users(users: list):
    """Sauvegarde les utilisateurs dans le fichier JSON."""
    with open(USERS_FILE, "w", encoding="utf-8") as f:
        json.dump(users, f, ensure_ascii=False, indent=2)

def find_user(username: str) -> dict | None:
    """Cherche un utilisateur par nom."""
    return next((u for u in load_users() if u["username"] == username), None)

def save_response(data: dict):
    """Ajoute une réponse dans le CSV."""
    with open(DATA_FILE, "a", newline="", encoding="utf-8") as f:
        csv.DictWriter(f, fieldnames=FIELDNAMES).writerow(data)

def load_responses() -> list:
    """Charge toutes les réponses depuis le CSV."""
    if not os.path.exists(DATA_FILE):
        return []
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return list(csv.DictReader(f))
    except Exception:
        return []

def validate_form(form) -> tuple[dict | None, str | None]:
    """
    Valide les données du formulaire côté serveur.
    Retourne (data, None) si OK, ou (None, message_erreur) sinon.
    """
    errors = []

    # Âge
    age = form.get("age", "").strip()
    if not age:
        errors.append("L'âge est requis.")
    else:
        try:
            age_int = int(age)
            if not (10 <= age_int <= 100):
                errors.append("L'âge doit être entre 10 et 100.")
        except ValueError:
            errors.append("L'âge doit être un nombre entier.")

    # Genre
    genre = form.get("genre", "").strip()
    if genre not in ["Homme", "Femme"]:
        errors.append("Le genre est invalide.")

    # Ville
    ville = form.get("ville", "").strip()
    if not ville or len(ville) < 2:
        errors.append("La ville est requise.")

    # Catégorie produit
    categories_valides = [
        "Alimentation", "Électronique", "Vêtements",
        "Cosmétiques", "Maison & Mobilier", "Téléphonie", "Autre"
    ]
    categorie = form.get("categorie_produit", "").strip()
    if categorie not in categories_valides:
        errors.append("La catégorie de produit est invalide.")

    # Montant achat (format "X-Y" ex: "6000-9000")
    montant = form.get("montant_achat", "").strip()
    if not montant:
        errors.append("Le montant d'achat est requis.")
    else:
        # Accepte format "6000-9000" ou nombre simple
        import re as _re
        if not _re.match(r"^\d+-\d+$", montant) and not montant.isdigit():
            errors.append("Le montant d'achat est invalide.")

    # Fréquence achat
    frequence = form.get("frequence_achat", "").strip()
    if not frequence:
        errors.append("La fréquence d'achat est requise.")
    else:
        try:
            fr = int(frequence)
            if not (0 <= fr <= 60):
                errors.append("La fréquence doit être entre 0 et 60.")
        except ValueError:
            errors.append("La fréquence doit être un nombre entier.")

    # Canal achat
    canaux_valides = ["Boutique physique", "Marché", "En ligne"]
    canal = form.get("canal_achat", "").strip()
    if canal not in canaux_valides:
        errors.append("Le canal d'achat est invalide.")

    # Satisfaction
    satisfaction = form.get("satisfaction", "").strip()
    if satisfaction not in ["1", "2", "3", "4", "5"]:
        errors.append("La satisfaction doit être entre 1 et 5.")

    if errors:
        return None, " | ".join(errors)

    return {
        "timestamp":         datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "age":               age,
        "genre":             genre,
        "ville":             ville,
        "categorie_produit": categorie,
        "montant_achat":     montant,
        "frequence_achat":   frequence,
        "canal_achat":       canal,
        "satisfaction":      satisfaction,
    }, None


# ─── ROUTES ───────────────────────────────────────────────────────────────────

@app.route("/login", methods=["GET", "POST"])
def login():
    """Page de connexion."""
    # Si déjà connecté → aller au formulaire
    if session.get("logged_in"):
        return redirect(url_for("index"))

    error = None
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()

        if not username or not password:
            error = "Veuillez remplir tous les champs."
        else:
            user = find_user(username)
            if user and user["password"] == hash_password(password):
                session["logged_in"] = True
                session["username"]  = username
                return redirect(url_for("index"))
            else:
                error = "Nom d'utilisateur ou mot de passe incorrect."

    return render_template("login.html", error=error)


@app.route("/register", methods=["POST"])
def register():
    """Inscription d'un nouvel utilisateur."""
    username = request.form.get("username", "").strip()
    password = request.form.get("password", "").strip()
    confirm  = request.form.get("confirm", "").strip()

    # Validations
    if not username or not password or not confirm:
        return render_template("login.html", reg_error="Veuillez remplir tous les champs.")
    if len(username) < 3:
        return render_template("login.html", reg_error="Le nom d'utilisateur doit avoir au moins 3 caractères.")
    if len(password) < 6:
        return render_template("login.html", reg_error="Le mot de passe doit avoir au moins 6 caractères.")
    if password != confirm:
        return render_template("login.html", reg_error="Les mots de passe ne correspondent pas.")
    if find_user(username):
        return render_template("login.html", reg_error="Ce nom d'utilisateur est déjà pris.")

    # Sauvegarde avec mot de passe chiffré
    users = load_users()
    users.append({
        "username": username,
        "password": hash_password(password),
        "created":  datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    })
    save_users(users)

    return render_template("login.html", reg_success="Compte créé ! Connectez-vous.")


@app.route("/logout")
def logout():
    """Déconnexion."""
    session.clear()
    return redirect(url_for("login"))


@app.route("/")
def index():
    """Page principale : formulaire de collecte."""
    if not session.get("logged_in"):
        return redirect(url_for("login"))
    return render_template("index.html", username=session.get("username"))


@app.route("/submit", methods=["POST"])
def submit():
    """Reçoit, valide et sauvegarde les données du formulaire."""
    if not session.get("logged_in"):
        return redirect(url_for("login"))

    data, error = validate_form(request.form)
    if error:
        return render_template("index.html",
                               username=session.get("username"),
                               form_error=error)
    try:
        save_response(data)
        invalidate_cache()  # ← invalide le cache après chaque nouvelle réponse
    except Exception as e:
        return render_template("index.html",
                               username=session.get("username"),
                               form_error="Erreur lors de la sauvegarde. Réessayez.")

    recommendations = get_recommendations(
        categorie   = data["categorie_produit"],
        genre       = data["genre"],
        montant_str = data["montant_achat"]
    )
    return render_template("success.html",
                           username=session.get("username"),
                           data=data,
                           recommendations=recommendations)


@app.route("/dashboard")
def dashboard():
    """Page tableau de bord."""
    if not session.get("logged_in"):
        return redirect(url_for("login"))
    responses = load_responses()
    return render_template("dashboard.html",
                           total=len(responses),
                           username=session.get("username"))


@app.route("/api/responses")
def api_responses():
    """Retourne toutes les réponses brutes en JSON pour le tableau."""
    if not session.get("logged_in"):
        return jsonify({"error": "Non autorisé"}), 401
    try:
        responses = load_responses()
        return jsonify(responses)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/stats")
def api_stats():
    """Retourne les statistiques descriptives en JSON."""
    if not session.get("logged_in"):
        return jsonify({"error": "Non autorisé"}), 401
    try:
        responses = load_responses()
        if not responses:
            return jsonify({"error": "Aucune donnée disponible"}), 200
        stats = compute_stats(responses, csv_path=DATA_FILE)
        return jsonify(stats)
    except Exception as e:
        return jsonify({"error": f"Erreur serveur : {str(e)}"}), 500


# ─── LANCEMENT ────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    init_files()
    app.run(debug=True)
