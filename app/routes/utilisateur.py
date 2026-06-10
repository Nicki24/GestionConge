import re
from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash
from ..routes.auth import login_required, role_required
from ..db import query, execute

utilisateur_bp = Blueprint('utilisateur', __name__, url_prefix='/utilisateurs')


@utilisateur_bp.route('/')
@login_required
@role_required('RH', 'Admin')
def liste():
    search = request.args.get('search', '')
    if search:
        utilisateurs = query(
            """SELECT u.*, r.nom_role, p.nom_poste, d.nom_departement
               FROM utilisateur u
               LEFT JOIN role r ON u.id_role = r.id_role
               LEFT JOIN poste p ON u.id_poste = p.id_poste
               LEFT JOIN departement d ON u.id_departement = d.id_departement
               WHERE u.nom LIKE %s OR u.prenom LIKE %s OR u.email LIKE %s
               ORDER BY u.nom ASC""",
            (f'%{search}%', f'%{search}%', f'%{search}%'))
    else:
        utilisateurs = query(
            """SELECT u.*, r.nom_role, p.nom_poste, d.nom_departement
               FROM utilisateur u
               LEFT JOIN role r ON u.id_role = r.id_role
               LEFT JOIN poste p ON u.id_poste = p.id_poste
               LEFT JOIN departement d ON u.id_departement = d.id_departement
               ORDER BY u.nom ASC""")
    return render_template('utilisateur/liste.html', utilisateurs=utilisateurs, search=search)


@utilisateur_bp.route('/nouveau', methods=['GET', 'POST'])
@login_required
@role_required('RH', 'Admin')
def nouveau():
    roles = query("SELECT * FROM role")
    postes = query("SELECT * FROM poste")
    departements = query("SELECT * FROM departement")

    if request.method == 'POST':
        nom = request.form.get('nom', '').strip()
        prenom = request.form.get('prenom', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('mot_de_passe', '').strip()
        contact = request.form.get('contact', '').strip()
        salaire = request.form.get('salaire', 0)
        id_role = request.form.get('id_role')
        id_poste = request.form.get('id_poste')
        id_departement = request.form.get('id_departement')
        date_embauche = request.form.get('date_embauche')
        statut = request.form.get('statut', 'actif')

        if not nom or not prenom or not email or not password or not id_role:
            flash("Les champs Nom, Prénom, Email, Mot de passe et Rôle sont obligatoires.", "danger")
            return render_template('utilisateur/form.html', roles=roles,
                                   postes=postes, departements=departements, user=None)

        if not re.match(r'^[^@\s]+@[^@\s]+\.[^@\s]+$', email):
            flash("Format d'email invalide.", "danger")
            return render_template('utilisateur/form.html', roles=roles,
                                   postes=postes, departements=departements, user=None)

        if len(password) < 6:
            flash("Le mot de passe doit contenir au moins 6 caractères.", "danger")
            return render_template('utilisateur/form.html', roles=roles,
                                   postes=postes, departements=departements, user=None)

        if contact and not re.match(r'^[\d\s\+\-\(\)]{7,20}$', contact):
            flash("Numéro de téléphone invalide. Utilisez un format comme +261 34 00 00 001.", "danger")
            return render_template('utilisateur/form.html', roles=roles,
                                   postes=postes, departements=departements, user=None)

        try:
            salaire_val = float(salaire) if salaire else 0
            if salaire_val < 0:
                raise ValueError
        except (ValueError, TypeError):
            flash("Le salaire doit être un nombre valide et positif.", "danger")
            return render_template('utilisateur/form.html', roles=roles,
                                   postes=postes, departements=departements, user=None)

        existing = query("SELECT id_user FROM utilisateur WHERE email=%s", (email,), one=True)
        if existing:
            flash("Cet email est déjà utilisé.", "danger")
            return render_template('utilisateur/form.html', roles=roles,
                                   postes=postes, departements=departements, user=None)

        hashed = generate_password_hash(password)
        execute(
            """INSERT INTO utilisateur (nom, prenom, email, mot_de_passe, contact, salaire,
               id_role, id_poste, id_departement, date_embauche, statut)
               VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
            (nom, prenom, email, hashed, contact, salaire_val,
             id_role, id_poste, id_departement, date_embauche, statut)
        )
        flash("Utilisateur créé avec succès.", "success")
        return redirect(url_for('utilisateur.liste'))

    return render_template('utilisateur/form.html', roles=roles,
                           postes=postes, departements=departements, user=None)


@utilisateur_bp.route('/<int:id>/modifier', methods=['GET', 'POST'])
@login_required
@role_required('RH', 'Admin')
def modifier(id):
    user = query("SELECT * FROM utilisateur WHERE id_user=%s", (id,), one=True)
    if not user:
        flash("Utilisateur introuvable.", "danger")
        return redirect(url_for('utilisateur.liste'))

    roles = query("SELECT * FROM role")
    postes = query("SELECT * FROM poste")
    departements = query("SELECT * FROM departement")

    if request.method == 'POST':
        nom = request.form.get('nom', '').strip()
        prenom = request.form.get('prenom', '').strip()
        email = request.form.get('email', '').strip()
        contact = request.form.get('contact', '').strip()
        salaire = request.form.get('salaire', 0)
        id_role = request.form.get('id_role')
        id_poste = request.form.get('id_poste')
        id_departement = request.form.get('id_departement')
        date_embauche = request.form.get('date_embauche')
        statut = request.form.get('statut', 'actif')
        new_password = request.form.get('mot_de_passe', '').strip()

        if not nom or not prenom or not email or not id_role:
            flash("Les champs Nom, Prénom, Email et Rôle sont obligatoires.", "danger")
            return render_template('utilisateur/form.html', roles=roles,
                                   postes=postes, departements=departements, user=user)

        if not re.match(r'^[^@\s]+@[^@\s]+\.[^@\s]+$', email):
            flash("Format d'email invalide.", "danger")
            return render_template('utilisateur/form.html', roles=roles,
                                   postes=postes, departements=departements, user=user)

        if new_password and len(new_password) < 6:
            flash("Le mot de passe doit contenir au moins 6 caractères.", "danger")
            return render_template('utilisateur/form.html', roles=roles,
                                   postes=postes, departements=departements, user=user)

        if contact and not re.match(r'^[\d\s\+\-\(\)]{7,20}$', contact):
            flash("Numéro de téléphone invalide. Utilisez un format comme +261 34 00 00 001.", "danger")
            return render_template('utilisateur/form.html', roles=roles,
                                   postes=postes, departements=departements, user=user)

        try:
            salaire_val = float(salaire) if salaire else 0
            if salaire_val < 0:
                raise ValueError
        except (ValueError, TypeError):
            flash("Le salaire doit être un nombre valide et positif.", "danger")
            return render_template('utilisateur/form.html', roles=roles,
                                   postes=postes, departements=departements, user=user)

        if new_password:
            hashed = generate_password_hash(new_password)
            execute(
                """UPDATE utilisateur SET nom=%s, prenom=%s, email=%s, mot_de_passe=%s,
                   contact=%s, salaire=%s, id_role=%s, id_poste=%s, id_departement=%s,
                   date_embauche=%s, statut=%s WHERE id_user=%s""",
                (nom, prenom, email, hashed, contact, salaire_val,
                 id_role, id_poste, id_departement, date_embauche, statut, id)
            )
        else:
            execute(
                """UPDATE utilisateur SET nom=%s, prenom=%s, email=%s,
                   contact=%s, salaire=%s, id_role=%s, id_poste=%s, id_departement=%s,
                   date_embauche=%s, statut=%s WHERE id_user=%s""",
                (nom, prenom, email, contact, salaire_val,
                 id_role, id_poste, id_departement, date_embauche, statut, id)
            )

        flash("Utilisateur mis à jour.", "success")
        return redirect(url_for('utilisateur.liste'))

    return render_template('utilisateur/form.html', roles=roles,
                           postes=postes, departements=departements, user=user)


@utilisateur_bp.route('/<int:id>/supprimer', methods=['POST'])
@login_required
@role_required('RH', 'Admin')
def supprimer(id):
    if id == session['user_id']:
        flash("Vous ne pouvez pas supprimer votre propre compte.", "danger")
    else:
        execute("DELETE FROM utilisateur WHERE id_user=%s", (id,))
        flash("Utilisateur supprimé.", "success")
    return redirect(url_for('utilisateur.liste'))
