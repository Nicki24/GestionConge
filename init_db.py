"""
Script d'initialisation de la base de données GestionConge.
Cree les donnees de base et genere les bons hashes de mot de passe.
Usage : python init_db.py
"""
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
import mysql.connector
from werkzeug.security import generate_password_hash

# ── Config WampServer ──────────────────────────────────────────────
DB_CONFIG = {
    'host': '127.0.0.1',
    'port': 3306,
    'user': 'root',
    'password': '',          # WampServer: vide par défaut
    'database': 'solde_conge',
    'charset': 'utf8mb4',
}

def run():
    conn = mysql.connector.connect(**DB_CONFIG)
    cur  = conn.cursor()

    print("✅ Connexion MySQL OK")

    # Rôles
    cur.execute("SELECT COUNT(*) FROM role")
    if cur.fetchone()[0] == 0:
        cur.executemany("INSERT INTO role (nom_role) VALUES (%s)",
                        [('Admin',), ('RH',), ('Employé',)])
        print("✅ Rôles insérés")

    # Postes
    cur.execute("SELECT COUNT(*) FROM poste")
    if cur.fetchone()[0] == 0:
        cur.executemany("INSERT INTO poste (nom_poste, description) VALUES (%s, %s)", [
            ('Développeur',  'Développement logiciel'),
            ('Comptable',    'Gestion financière'),
            ('Chargé RH',   'Gestion des ressources humaines'),
            ('Commercial',   'Vente et prospection'),
            ('Directeur',    'Direction générale'),
        ])
        print("✅ Postes insérés")

    # Départements
    cur.execute("SELECT COUNT(*) FROM departement")
    if cur.fetchone()[0] == 0:
        cur.executemany("INSERT INTO departement (nom_departement, description) VALUES (%s, %s)", [
            ('Informatique',        'Département technique'),
            ('Finance',             'Département financier'),
            ('Ressources Humaines', 'Département RH'),
            ('Commercial',          'Département commercial'),
            ('Direction',           'Direction générale'),
        ])
        print("✅ Départements insérés")

    # Types de congé
    cur.execute("SELECT COUNT(*) FROM type_conge")
    if cur.fetchone()[0] == 0:
    cur.executemany("INSERT INTO type_conge (nom, description, plafond_annuel) VALUES (%s, %s, %s)", [
        ('Congé annuel',       'Congé payé annuel',                    22),
        ('Congé maladie',      'Arrêt maladie avec justificatif',      None),
        ('Congé maternité',    'Congé maternité légal',                None),
        ('Congé sans solde',   'Congé non rémunéré',                   None),
        ('Congé exceptionnel', 'Événement familial ou autre',          5),
    ])
        print("✅ Types de congé insérés")

    # Utilisateurs
    cur.execute("SELECT COUNT(*) FROM utilisateur")
    if cur.fetchone()[0] == 0:
        password = 'admin123'
        hashed   = generate_password_hash(password)

        users = [
            ('Rakoto',         'Jean',   'admin@gestionconge.mg', hashed, '+261 34 00 00 01', 2500000.00, 1, 5, 5, '2020-01-01', 'actif'),
            ('Rasoa',          'Marie',  'rh@gestionconge.mg',    hashed, '+261 34 00 00 02', 1800000.00, 2, 3, 3, '2020-03-15', 'actif'),
            ('Andrianivo',     'Paul',   'paul@gestionconge.mg',  hashed, '+261 34 00 00 03', 1200000.00, 3, 1, 1, '2021-06-01', 'actif'),
            ('Rabe',           'Sophie', 'sophie@gestionconge.mg',hashed, '+261 34 00 00 04', 1100000.00, 3, 2, 2, '2022-01-10', 'actif'),
            ('Ramiandrisoa',   'Luc',    'luc@gestionconge.mg',   hashed, '+261 34 00 00 05', 1300000.00, 3, 4, 4, '2021-09-20', 'actif'),
        ]
        cur.executemany(
            """INSERT INTO utilisateur
               (nom, prenom, email, mot_de_passe, contact, salaire,
                id_role, id_poste, id_departement, date_embauche, statut)
               VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
            users
        )
        print("✅ Utilisateurs insérés")
        print()
        print("═" * 50)
        print("  COMPTES DE TEST (mot de passe : admin123)")
        print("═" * 50)
        print("  Admin    → admin@gestionconge.mg")
        print("  RH       → rh@gestionconge.mg")
        print("  Employé  → paul@gestionconge.mg")
        print("  Employé  → sophie@gestionconge.mg")
        print("  Employé  → luc@gestionconge.mg")
        print("═" * 50)
    else:
        print("ℹ️  Utilisateurs déjà présents, pas de reinsertion.")

    conn.commit()
    cur.close()
    conn.close()
    print("\n🎉 Base de données initialisée avec succès !")

if __name__ == '__main__':
    run()
