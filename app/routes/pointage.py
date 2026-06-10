from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from ..routes.auth import login_required, role_required
from ..db import query, execute

pointage_bp = Blueprint('pointage', __name__, url_prefix='/pointage')


@pointage_bp.route('/')
@login_required
def liste():
    role = session.get('role')
    user_id = session['user_id']
    date_filter = request.args.get('date', '')

    if role in ('RH', 'Admin'):
        sql = """SELECT p.*, u.nom, u.prenom,
                        TIMEDIFF(p.heure_sortie, p.heure_entree) as duree
                 FROM pointage p
                 LEFT JOIN utilisateur u ON p.id_user = u.id_user"""
        args = ()
        if date_filter:
            sql += " WHERE p.date_pointage = %s"
            args = (date_filter,)
        sql += " ORDER BY p.date_pointage DESC, u.nom ASC"
    else:
        sql = """SELECT *, TIMEDIFF(heure_sortie, heure_entree) as duree
                 FROM pointage WHERE id_user = %s"""
        args = (user_id,)
        if date_filter:
            sql += " AND date_pointage = %s"
            args = (user_id, date_filter)
        sql += " ORDER BY date_pointage DESC"

    pointages = query(sql, args)

    # Pointage du jour pour l'employé
    pointage_today = None
    if role not in ('RH', 'Admin'):
        pointage_today = query(
            "SELECT * FROM pointage WHERE id_user=%s AND date_pointage=CURDATE()",
            (user_id,), one=True)

    return render_template('pointage/liste.html', pointages=pointages,
                           date_filter=date_filter, pointage_today=pointage_today)


@pointage_bp.route('/pointer', methods=['POST'])
@login_required
def pointer():
    user_id = session['user_id']
    action = request.form.get('action')  # entree / sortie

    today = query(
        "SELECT * FROM pointage WHERE id_user=%s AND date_pointage=CURDATE()",
        (user_id,), one=True)

    if action == 'entree':
        if today:
            flash("Vous avez déjà pointé l'entrée aujourd'hui.", "warning")
        else:
            execute(
                """INSERT INTO pointage (id_user, date_pointage, heure_entree, statut)
                   VALUES (%s, CURDATE(), CURTIME(), 'present')""",
                (user_id,)
            )
            flash("Pointage d'entrée enregistré.", "success")
    elif action == 'sortie':
        if not today:
            flash("Veuillez d'abord pointer l'entrée.", "warning")
        elif today.get('heure_sortie'):
            flash("Vous avez déjà pointé la sortie.", "warning")
        else:
            execute(
                "UPDATE pointage SET heure_sortie=CURTIME() WHERE id_pointage=%s",
                (today['id_pointage'],)
            )
            flash("Pointage de sortie enregistré.", "success")

    return redirect(url_for('pointage.liste'))


@pointage_bp.route('/ajouter', methods=['GET', 'POST'])
@login_required
@role_required('RH', 'Admin')
def ajouter():
    employes = query(
        """SELECT u.id_user, u.nom, u.prenom FROM utilisateur u
           JOIN role r ON u.id_role = r.id_role
           WHERE r.nom_role = 'Employé' AND u.statut='actif'""")

    if request.method == 'POST':
        id_user = request.form.get('id_user')
        date_p = request.form.get('date_pointage')
        heure_e = request.form.get('heure_entree')
        heure_s = request.form.get('heure_sortie')
        statut = request.form.get('statut', 'present')

        if not id_user:
            flash("Veuillez sélectionner un employé.", "danger")
            return render_template('pointage/form.html', employes=employes)
        if not date_p:
            flash("Veuillez sélectionner une date.", "danger")
            return render_template('pointage/form.html', employes=employes)

        existing = query(
            "SELECT id_pointage FROM pointage WHERE id_user=%s AND date_pointage=%s",
            (id_user, date_p), one=True)

        if existing:
            execute(
                """UPDATE pointage SET heure_entree=%s, heure_sortie=%s, statut=%s
                   WHERE id_pointage=%s""",
                (heure_e, heure_s, statut, existing['id_pointage'])
            )
            flash("Pointage mis à jour.", "success")
        else:
            execute(
                """INSERT INTO pointage (id_user, date_pointage, heure_entree, heure_sortie, statut)
                   VALUES (%s, %s, %s, %s, %s)""",
                (id_user, date_p, heure_e, heure_s, statut)
            )
            flash("Pointage enregistré.", "success")

        return redirect(url_for('pointage.liste'))

    return render_template('pointage/form.html', employes=employes)
