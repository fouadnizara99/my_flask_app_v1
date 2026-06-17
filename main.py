# -*- coding: utf-8 -*-

print("App Flask démarrage...")

import os
import sys
import sqlite3
import json
import uuid

from flask import Flask, render_template, request, redirect, url_for, session, jsonify

# =========================
# APP INIT
# =========================

app = Flask(__name__)

print_tokens = {}

# PyInstaller support
if getattr(sys, 'frozen', False):
    base_path = sys._MEIPASS
else:
    base_path = os.path.abspath(".")

app.template_folder = os.path.join(base_path, "templates")
app.static_folder = os.path.join(base_path, "static")

app.secret_key = os.urandom(24)


app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'
app.config['SESSION_COOKIE_SECURE'] = False
# =========================
# UTILISATEURS
# =========================
USERS = [
    {"username": "admin", "password": "123", "pages": ["all"]},
    {"username": "mecanique", "password": "mec123", "pages": ["mecanique"]},
    {"username": "lavage", "password": "lav123", "pages": ["lavage"]},
    {"username": "magasin", "password": "mag123", "pages": ["magasin"]},
]

# =========================
# DONNÉES TEMPORAIRES
# =========================
services_mecanique = []
services_lavage = []
services_magasin = []

# =========================
# DATABASE
# =========================
if getattr(sys, 'frozen', False):
    BASE_DIR = os.path.dirname(sys.executable)
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DB_NAME = os.path.join(BASE_DIR, "database.db")

def get_db():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn



def init_db():
    conn = get_db()
    cursor = conn.cursor()

    # Table factures
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS factures (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            numero TEXT,
            client TEXT,
            matricule TEXT,
            type TEXT,
            total REAL,
            date TEXT,
            details TEXT,
            envoye INTEGER DEFAULT 0
        )
    """)

    # Table stock
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS stock (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nom TEXT NOT NULL,
            quantite INTEGER DEFAULT 0,
            quantite_initiale INTEGER DEFAULT 0,
            prix_unitaire REAL DEFAULT 0,
            seuil_alerte INTEGER DEFAULT 30,
            date_ajout TEXT
        )
    """)

    # Table mouvements_stock
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS mouvements_stock (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            article_nom TEXT NOT NULL,
            type_mouvement TEXT NOT NULL,
            quantite INTEGER NOT NULL,
            service TEXT,
            client TEXT,
            date TEXT,
            facture_numero TEXT
        )
    """)

    # 🔐 Table licence (nouvelle)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS licence (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date_installation TEXT,
            active INTEGER DEFAULT 0
        )
    """)

    # Initialiser licence si première installation
    cursor.execute("SELECT * FROM licence LIMIT 1")
    lic = cursor.fetchone()

    if not lic:
        cursor.execute("""
            INSERT INTO licence (date_installation, active)
            VALUES (date('now'), 0)
        """)

    conn.commit()
    conn.close()




# =========================
# SÉCURITÉ
# =========================
def access_ok(page):
    return "user" in session and ("all" in session["pages"] or page in session["pages"])

# =========================
# ROUTES
# =========================
@app.route("/")
def index():
    if not check_trial(7):
        return redirect(url_for("licence_page"))
    return render_template("taller_web.html")

@app.route("/gestion")
def gestion():
    if not check_trial(7):
        return redirect(url_for("licence_page"))
    return redirect(url_for("login"))

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        u = request.form["username"]
        p = request.form["password"]
        user_exists = next((x for x in USERS if x["username"] == u), None)
        user = next((x for x in USERS if x["username"] == u and x["password"] == p), None)
        if user:
            session["user"] = u
            session["pages"] = user["pages"]
            return redirect(url_for("home"))
        if not user_exists:
            error = "El nombre de usuario no existe. Verifique e inténtelo de nuevo."
        else:
            error = "Contraseña incorrecta. Por favor, inténtelo de nuevo."
        return render_template("login.html", error=error)
    return render_template("login.html")

@app.route("/home")
def home():
    if "user" not in session:
        return redirect(url_for("login"))
    role = "admin" if "all" in session["pages"] else session["pages"][0]
    from datetime import datetime
    db = get_db()
    lic = db.execute("SELECT * FROM licence LIMIT 1").fetchone()
    db.close()
    jours_restants = None
    licence_active = False
    if lic:
        licence_active = int(lic["active"]) == 1
        if not licence_active:
            try:
                install_date = datetime.strptime(lic["date_installation"], "%Y-%m-%d")
                delta = 7 - (datetime.today() - install_date).days
                jours_restants = max(0, delta)
            except Exception:
                jours_restants = 0
    return render_template("home.html", role=role, jours_restants=jours_restants, licence_active=licence_active)


@app.route("/mecanique", methods=["GET", "POST"])
def mecanique():
    if not access_ok("mecanique"):
        return render_template("acces_refuse.html")

    if request.method == "POST":
        client = request.form.get("client")
        matricule = request.form.get("matricule")

        # sécurité
        if not client or not matricule:
            return "Champs manquants"

        db = get_db()

        # numéro automatique
        last = db.execute("SELECT COUNT(*) FROM factures").fetchone()[0]
        numero = f"F{last + 1:04d}"

        db.execute("""
            INSERT INTO factures (numero, client, matricule, type, total, date)
            VALUES (?, ?, ?, ?, ?, date('now'))
        """, (numero, client, matricule, "Mécanique", 0))

        db.commit()
        db.close()

        return redirect(url_for("factures"))

    db = get_db()
    factures = db.execute("SELECT * FROM factures WHERE type IN ('Mecanique', 'Mécanique') ORDER BY date DESC LIMIT 10").fetchall()
    db.close()
    return render_template("mecanique.html", factures=factures)


@app.route("/lavage", methods=["GET", "POST"])
def lavage():
    if not access_ok("lavage"):
        return render_template("acces_refuse.html")
    if request.method == "POST":
        services_lavage.append(request.form)
    
    db = get_db()
    factures = db.execute("SELECT * FROM factures WHERE type='Lavage' ORDER BY date DESC LIMIT 10").fetchall()
    db.close()
    return render_template("lavage.html", services=services_lavage, factures=factures)

@app.route("/magasin", methods=["GET", "POST"])
def magasin():
    if not access_ok("magasin"):
        return render_template("acces_refuse.html")
    if request.method == "POST":
        services_magasin.append(request.form)
    
    db = get_db()
    factures = db.execute("SELECT * FROM factures WHERE type='Magasin' ORDER BY date DESC LIMIT 10").fetchall()
    stock = db.execute("SELECT * FROM stock ORDER BY nom ASC").fetchall()
    db.close()
    return render_template("magasin.html", services=services_magasin, factures=factures, stock=stock)

@app.route("/analytique")
def analytique():
    if not access_ok("all"):
        return render_template("acces_refuse.html")

    from datetime import datetime, timedelta

    db = get_db()

    all_factures = db.execute("SELECT * FROM factures").fetchall()
    stock_items = db.execute("SELECT * FROM stock").fetchall()

    nb_factures_total = len(all_factures)
    total_general = sum(f["total"] or 0 for f in all_factures)

    mec = [f for f in all_factures if f["type"] in ("Mécanique", "Mecanique")]
    lav = [f for f in all_factures if f["type"] == "Lavage"]
    mag = [f for f in all_factures if f["type"] == "Magasin"]

    nb_mecanique = len(mec)
    nb_lavage = len(lav)
    nb_magasin = len(mag)

    total_mecanique = sum(f["total"] or 0 for f in mec)
    total_lavage = sum(f["total"] or 0 for f in lav)
    total_magasin = sum(f["total"] or 0 for f in mag)

    nb_stock_critique = sum(
        1 for s in stock_items if s["quantite"] <= s["seuil_alerte"]
    )

    today = datetime.today()

    def parse_date(d):
        if not d:
            return None
        for fmt in ("%Y-%m-%d", "%d/%m/%Y"):
            try:
                return datetime.strptime(d, fmt)
            except ValueError:
                continue
        return None

    jours_labels = []
    jours_data = []
    for i in range(6, -1, -1):
        day = today - timedelta(days=i)
        label = day.strftime("%d/%m")
        total_jour = sum(
            f["total"] or 0 for f in all_factures
            if parse_date(f["date"]) and parse_date(f["date"]).date() == day.date()
        )
        jours_labels.append(label)
        jours_data.append(round(total_jour, 2))

    semaines_labels = []
    semaines_data = []
    for i in range(3, -1, -1):
        start = today - timedelta(weeks=i+1)
        end = today - timedelta(weeks=i)
        label = f"S{start.strftime('%d/%m')}"
        total_sem = sum(
            f["total"] or 0 for f in all_factures
            if parse_date(f["date"]) and start.date() <= parse_date(f["date"]).date() < end.date()
        )
        semaines_labels.append(label)
        semaines_data.append(round(total_sem, 2))

    mois_labels = []
    mois_data = []
    for i in range(5, -1, -1):
        ref = (today.replace(day=1) - timedelta(days=i*28))
        month_year = (ref.year, ref.month)
        label = ref.strftime("%b %Y")
        total_mois = sum(
            f["total"] or 0 for f in all_factures
            if parse_date(f["date"]) and (parse_date(f["date"]).year, parse_date(f["date"]).month) == month_year
        )
        mois_labels.append(label)
        mois_data.append(round(total_mois, 2))

    db.close()

    return render_template(
        "analytique.html",
        nb_factures_total=nb_factures_total,
        total_general=total_general,
        nb_mecanique=nb_mecanique,
        nb_lavage=nb_lavage,
        nb_magasin=nb_magasin,
        total_mecanique=total_mecanique,
        total_lavage=total_lavage,
        total_magasin=total_magasin,
        nb_stock_critique=nb_stock_critique,
        jours_labels=jours_labels,
        jours_data=jours_data,
        semaines_labels=semaines_labels,
        semaines_data=semaines_data,
        mois_labels=mois_labels,
        mois_data=mois_data,
    )

@app.route("/factures")
def factures():
    if not access_ok("all"):
        return render_template("acces_refuse.html")
    db = get_db()
    factures = db.execute("SELECT * FROM factures ORDER BY date DESC").fetchall()
    return render_template("factures.html", factures=factures)

@app.route("/prepare_facture", methods=["POST"])
def prepare_facture():
    data = request.get_json()
    session['invoice_data'] = data
    token = str(uuid.uuid4())
    print_tokens[token] = data
    return jsonify({"success": True, "token": token})

@app.route("/preview_facture_mecanique")
def preview_facture_mecanique():
    data = session.get('invoice_data', {})
    return render_template("preview_facture_mecanique.html", invoice=json.dumps(data))

@app.route("/preview_facture_lavage")
def preview_facture_lavage():
    data = session.get('invoice_data', {})
    return render_template("preview_facture_lavage.html", invoice=json.dumps(data))

@app.route("/preview_facture_magasin")
def preview_facture_magasin():
    data = session.get('invoice_data', {})
    return render_template("preview_facture_magasin.html", invoice=json.dumps(data))

@app.route("/print_facture_mecanique")
def print_facture_mecanique():
    token = request.args.get('token', '')
    data = print_tokens.get(token) or session.get('invoice_data', {})
    return render_template("print_facture_mecanique.html", invoice=json.dumps(data))

@app.route("/print_facture_lavage")
def print_facture_lavage():
    token = request.args.get('token', '')
    data = print_tokens.get(token) or session.get('invoice_data', {})
    return render_template("print_facture_lavage.html", invoice=json.dumps(data))

@app.route("/print_facture_magasin")
def print_facture_magasin():
    token = request.args.get('token', '')
    data = print_tokens.get(token) or session.get('invoice_data', {})
    return render_template("print_facture_magasin.html", invoice=json.dumps(data))

@app.route("/save_facture", methods=["POST"])
def save_facture():
    data = request.get_json()
    
    db = get_db()
    last = db.execute("SELECT COUNT(*) FROM factures").fetchone()[0]
    numero = data.get('numero', f"F{last + 1:04d}")
    
    details_obj = data.get('details', {})
    details = json.dumps(details_obj)
    
    client = data.get('client', '') or details_obj.get('empresa', '') or details_obj.get('client', '')
    matricule = data.get('matricule', '') or details_obj.get('reference', '') or details_obj.get('matricule', '')
    
    db.execute("""
        INSERT INTO factures (numero, client, matricule, type, total, date, details, envoye)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        numero,
        client,
        matricule,
        data.get('type', ''),
        float(data.get('total', 0)),
        data.get('date', ''),
        details,
        0
    ))
    
    db.commit()
    db.close()
    
    return jsonify({"success": True, "message": "Facture enregistrée avec succès"})

@app.route("/delete_facture/<int:id>", methods=["DELETE"])
def delete_facture(id):
    db = get_db()
    db.execute("DELETE FROM factures WHERE id = ?", (id,))
    db.commit()
    db.close()
    return jsonify({"success": True, "message": "Facture supprimée avec succès"})

@app.route("/get_facture/<int:id>")
def get_facture(id):
    db = get_db()
    facture = db.execute("SELECT * FROM factures WHERE id = ?", (id,)).fetchone()
    db.close()
    if facture:
        details = json.loads(facture["details"]) if facture["details"] else {}
        return jsonify({
            "success": True,
            "facture": {
                "numero": facture["numero"],
                "date": facture["date"],
                "client": facture["client"],
                "matricule": facture["matricule"],
                "type": facture["type"],
                "total": facture["total"],
                "details": details
            }
        })
    return jsonify({"success": False})

@app.route("/view_facture/<int:id>")
def view_facture(id):
    if "user" not in session:
        return redirect(url_for("login"))
    db = get_db()
    facture = db.execute("SELECT * FROM factures WHERE id = ?", (id,)).fetchone()
    db.close()
    if not facture:
        return "Facture non trouvée", 404
    details = json.loads(facture["details"]) if facture["details"] else {}
    data = {
        "numero": facture["numero"],
        "date": facture["date"],
        "client": facture["client"],
        "matricule": facture["matricule"],
        "type": facture["type"],
        "total": facture["total"],
        "details": details
    }
    back = request.args.get('back', '/')
    ftype = facture["type"]
    if ftype in ("Mécanique", "Mecanique"):
        return render_template("view_facture_mecanique.html", invoice=json.dumps(data), back=back)
    elif ftype == "Lavage":
        return render_template("view_facture_lavage.html", invoice=json.dumps(data), back=back)
    else:
        return render_template("view_facture_magasin.html", invoice=json.dumps(data), back=back)

@app.route("/taller")
def taller_web():
    return render_template("taller_web.html")

@app.route("/view_facture_mecanique")
def view_facture_mecanique():
    return render_template("view_facture_mecanique.html")

@app.route("/view_facture_lavage")
def view_facture_lavage():
    return render_template("view_facture_lavage.html")

@app.route("/view_facture_magasin")
def view_facture_magasin():
    return render_template("view_facture_magasin.html")

@app.route("/gestion_stock")
def gestion_stock():
    if not access_ok("magasin"):
        return render_template("acces_refuse.html")
    return render_template("gestion_stock.html")

@app.route("/get_mouvements_stock")
def get_mouvements_stock():
    db = get_db()
    mouvements = db.execute("""
        SELECT * FROM mouvements_stock 
        ORDER BY date DESC, id DESC 
        LIMIT 50
    """).fetchall()
    db.close()
    
    items = []
    for m in mouvements:
        items.append({
            'id': m['id'],
            'article_nom': m['article_nom'],
            'type_mouvement': m['type_mouvement'],
            'quantite': m['quantite'],
            'service': m['service'],
            'client': m['client'],
            'date': m['date'],
            'facture_numero': m['facture_numero']
        })
    
    return jsonify({"success": True, "mouvements": items})

@app.route("/ajouter_stock", methods=["POST"])
def ajouter_stock():
    data = request.get_json()
    db = get_db()
    
    db.execute("""
        INSERT INTO stock (nom, quantite, quantite_initiale, prix_unitaire, seuil_alerte, date_ajout)
        VALUES (?, ?, ?, ?, ?, date('now'))
    """, (
        data.get('nom', ''),
        int(data.get('quantite', 0)),
        int(data.get('quantite', 0)),
        float(data.get('prix_unitaire', 0)),
        int(data.get('seuil_alerte', 30))
    ))
    
    db.commit()
    db.close()
    return jsonify({"success": True, "message": "Article ajouté au stock"})

@app.route("/get_stock")
def get_stock():
    db = get_db()
    stock = db.execute("SELECT * FROM stock ORDER BY nom ASC").fetchall()
    db.close()
    
    items = []
    for item in stock:
        pourcentage = (item['quantite'] / item['quantite_initiale'] * 100) if item['quantite_initiale'] > 0 else 0
        items.append({
            'id': item['id'],
            'nom': item['nom'],
            'quantite': item['quantite'],
            'quantite_initiale': item['quantite_initiale'],
            'pourcentage': round(pourcentage, 1),
            'prix_unitaire': item['prix_unitaire'],
            'seuil_alerte': item['seuil_alerte']
        })
    
    return jsonify({"success": True, "stock": items})

@app.route("/supprimer_stock/<int:id>", methods=["DELETE"])
def supprimer_stock(id):
    db = get_db()
    db.execute("DELETE FROM stock WHERE id = ?", (id,))
    db.commit()
    db.close()
    return jsonify({"success": True, "message": "Article supprimé du stock"})

@app.route("/entree_stock", methods=["POST"])
def entree_stock():
    data = request.get_json()
    article_id = data.get('id')
    quantite_ajout = int(data.get('quantite_ajout', 0))
    nouveau_prix = float(data.get('nouveau_prix', 0))
    
    if quantite_ajout <= 0:
        return jsonify({"success": False, "message": "Quantité invalide"})
    
    db = get_db()
    article = db.execute("SELECT * FROM stock WHERE id = ?", (article_id,)).fetchone()
    
    if not article:
        db.close()
        return jsonify({"success": False, "message": "Article non trouvé"})
    
    nouvelle_quantite = article['quantite'] + quantite_ajout
    nouvelle_quantite_initiale = article['quantite_initiale'] + quantite_ajout
    
    db.execute("""
        UPDATE stock 
        SET quantite = ?, 
            quantite_initiale = ?, 
            prix_unitaire = ?
        WHERE id = ?
    """, (nouvelle_quantite, nouvelle_quantite_initiale, nouveau_prix, article_id))
    
    db.execute("""
        INSERT INTO mouvements_stock (article_nom, type_mouvement, quantite, service, client, date, facture_numero)
        VALUES (?, ?, ?, ?, ?, date('now'), ?)
    """, (article['nom'], 'ENTREE', quantite_ajout, 'Réapprovisionnement', 'Stock', ''))
    
    db.commit()
    db.close()
    
    return jsonify({"success": True, "message": "Entrée de stock enregistrée"})

@app.route("/update_stock_vente", methods=["POST"])
def update_stock_vente():
    data = request.get_json()
    articles = data.get('articles', [])
    service_type = data.get('service_type', 'Vente')
    client = data.get('client', '')
    facture_numero = data.get('facture_numero', '')
    
    db = get_db()
    for article in articles:
        nom = article.get('nom', '')
        quantite = int(article.get('quantite', 0))
        
        stock_item = db.execute("SELECT * FROM stock WHERE nom = ?", (nom,)).fetchone()
        if stock_item:
            nouvelle_quantite = max(0, stock_item['quantite'] - quantite)
            db.execute("UPDATE stock SET quantite = ? WHERE nom = ?", (nouvelle_quantite, nom))
            
            db.execute("""
                INSERT INTO mouvements_stock (article_nom, type_mouvement, quantite, service, client, date, facture_numero)
                VALUES (?, ?, ?, ?, ?, date('now'), ?)
            """, (nom, 'SORTIE', quantite, service_type, client, facture_numero))
    
    db.commit()
    db.close()
    return jsonify({"success": True, "message": "Stock mis à jour"})

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

# =========================
# LICENCE
# =========================
LICENCE_KEY_VALID = "SOS-GARAGE-2025"

@app.route("/licence")
def licence_page():
    from datetime import datetime
    db = get_db()
    lic = db.execute("SELECT * FROM licence LIMIT 1").fetchone()
    db.close()
    jours_restants = 0
    if lic and not int(lic["active"]):
        try:
            install_date = datetime.strptime(lic["date_installation"], "%Y-%m-%d")
            delta = 7 - (datetime.today() - install_date).days
            jours_restants = max(0, delta)
        except Exception:
            jours_restants = 0
    active = lic and int(lic["active"]) == 1
    return render_template("licence.html", active=active, jours_restants=jours_restants)

@app.route("/activate_licence", methods=["POST"])
def activate_licence():
    key = request.form.get("key", "").strip()
    if key == LICENCE_KEY_VALID:
        db = get_db()
        db.execute("UPDATE licence SET active = 1 WHERE id = 1")
        db.commit()
        db.close()
        return redirect(url_for("home"))
    return render_template("licence.html", active=False, jours_restants=0, error="Clé invalide. Contactez-nous.")

@app.route("/testdb")
def testdb():
    db = get_db()
    r = db.execute("SELECT name FROM sqlite_master").fetchall()
    return str(r)
@app.route("/checkdb")
def checkdb():
    db = get_db()
    cols = db.execute("PRAGMA table_info(factures)").fetchall()
    return str(cols)



# =========================
# PÉRIODE D'ESSAI (DÉMO)
# =========================
def check_trial(max_days: int = 7) -> bool:
    """Retourne True si la démo est encore valide ou si la licence est activée."""
    db = get_db()
    lic = db.execute("SELECT * FROM licence LIMIT 1").fetchone()
    db.close()

    # Si la table n'est pas initialisée (cas rare), on autorise
    if not lic:
        return True

    # Licence activée
    if int(lic["active"]) == 1:
        return True

    # Démo limitée dans le temps
    from datetime import datetime
    try:
        install_date = datetime.strptime(lic["date_installation"], "%Y-%m-%d")
    except Exception:
        # Si la date est corrompue, on bloque par sécurité
        return False

    delta_days = (datetime.today() - install_date).days
    return delta_days <= max_days

# =========================
# LANCEMENT
# =========================
import webview
import threading

invoice_windows = []

class Api:
    def open_invoice_window(self, url):
        window = webview.create_window('Facture', f'http://127.0.0.1:5000{url}', width=1000, height=800, js_api=InvoiceApi())
        invoice_windows.append(window)
        return True
    
    def close_window(self):
        if invoice_windows:
            window = invoice_windows.pop()
            window.destroy()
        return True

class InvoiceApi:
    def close_window(self):
        if invoice_windows:
            window = invoice_windows[-1]
            window.destroy()
            invoice_windows.remove(window)
        return True

def start_flask():
    app.run(debug=False, port=5000)

if __name__ == "__main__":
    print(f"Base de données: {DB_NAME}")
    init_db()

    if not check_trial(7):
        print("Periodo de prueba finalizado")
        try:
            import tkinter as tk
            from tkinter import messagebox
            root = tk.Tk()
            root.withdraw()
            messagebox.showerror(
                "Licencia requerida",
                "El periodo de prueba ha finalizado.\nContacte con nosotros para activar su licencia."
            )
        except Exception:
            pass
        sys.exit(0)

    flask_thread = threading.Thread(target=start_flask, daemon=True)
    flask_thread.start()

    def on_closing():
        import tkinter as tk

        result = [False]

        def confirmar():
            result[0] = True
            dialog.destroy()

        def cancelar():
            result[0] = False
            dialog.destroy()

        def on_enter_si(e):   btn_si.config(bg="#c0392b")
        def on_leave_si(e):   btn_si.config(bg="#e74c3c")
        def on_enter_no(e):   btn_no.config(bg="#34495e")
        def on_leave_no(e):   btn_no.config(bg="#2c3e50")

        dialog = tk.Tk()
        dialog.title("")
        dialog.resizable(False, False)
        dialog.attributes('-topmost', True)
        dialog.overrideredirect(True)

        w, h = 440, 240
        sw = dialog.winfo_screenwidth()
        sh = dialog.winfo_screenheight()
        dialog.geometry(f"{w}x{h}+{(sw-w)//2}+{(sh-h)//2}")
        dialog.configure(bg="#1e272e")

        tk.Frame(dialog, bg="#e74c3c", height=4).pack(fill="x")

        tk.Frame(dialog, bg="#1e272e", height=10).pack()

        tk.Label(
            dialog, text="✕",
            font=("Segoe UI", 36, "bold"),
            bg="#1e272e", fg="#e74c3c"
        ).pack()

        tk.Label(
            dialog, text="¿Cerrar la aplicación?",
            font=("Segoe UI", 15, "bold"),
            bg="#1e272e", fg="#ffffff"
        ).pack(pady=(8, 2))

        tk.Label(
            dialog,
            text="Los datos guardados no se perderán.",
            font=("Segoe UI", 10),
            bg="#1e272e", fg="#7f8c8d"
        ).pack()

        tk.Frame(dialog, bg="#1e272e", height=20).pack()

        btn_frame = tk.Frame(dialog, bg="#1e272e")
        btn_frame.pack()

        btn_si = tk.Button(
            btn_frame, text="Sí, cerrar",
            font=("Segoe UI", 11, "bold"),
            bg="#e74c3c", fg="white",
            activebackground="#c0392b", activeforeground="white",
            relief="flat", cursor="hand2",
            width=12, height=1,
            command=confirmar
        )
        btn_si.pack(side="left", padx=12, ipady=6)
        btn_si.bind("<Enter>", on_enter_si)
        btn_si.bind("<Leave>", on_leave_si)

        btn_no = tk.Button(
            btn_frame, text="Cancelar",
            font=("Segoe UI", 11, "bold"),
            bg="#2c3e50", fg="white",
            activebackground="#34495e", activeforeground="white",
            relief="flat", cursor="hand2",
            width=12, height=1,
            command=cancelar
        )
        btn_no.pack(side="left", padx=12, ipady=6)
        btn_no.bind("<Enter>", on_enter_no)
        btn_no.bind("<Leave>", on_leave_no)

        dialog.bind("<Escape>", lambda e: cancelar())
        dialog.bind("<Return>", lambda e: confirmar())
        dialog.mainloop()
        return result[0]

    api = Api()
    main_window = webview.create_window('Garage Management', 'http://127.0.0.1:5000', width=1280, height=800, js_api=api)
    main_window.events.closing += on_closing
    webview.start()
