from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from ..routes.auth import login_required, role_required
from ..db import query, execute
from datetime import datetime, date

conge_bp = Blueprint('conge', __name__, url_prefix='/conges')


def _soldes_conge(user_id):
    """Retourne {id_type: {plafond, used, restant}} pour chaque type."""
    types = query("SELECT * FROM type_conge")
    soldes = {}
    for t in types:
        used = query(
            """SELECT COALESCE(SUM(nombre_jours), 0) as used FROM conge
               WHERE id_user=%s AND id_type_conge=%s
               AND statut IN ('approuve','en_attente')
               AND YEAR(date_debut) = YEAR(CURDATE())""",
            (user_id, t['id_type_conge']), one=True)['used']
        plafond = t['plafond_annuel']
        soldes[t['id_type_conge']] = {
            'plafond': plafond,
            'used': used,
            'restant': plafond - used if plafond is not None else None,
            'nom': t['nom'],
        }
    return soldes


@conge_bp.route('/')
@login_required
def liste():
    role = session.get('role')
    user_id = session['user_id']
    statut_filter = request.args.get('statut', '')

    if role in ('RH', 'Admin'):
        sql = """SELECT c.*, u.nom, u.prenom, tc.nom as type_nom,
                        v.nom as valideur_nom, v.prenom as valideur_prenom
                 FROM conge c
                 LEFT JOIN utilisateur u ON c.id_user = u.id_user
                 LEFT JOIN type_conge tc ON c.id_type_conge = tc.id_type_conge
                 LEFT JOIN utilisateur v ON c.id_valideur = v.id_user"""
        args = ()
        if statut_filter:
            sql += " WHERE c.statut = %s"
            args = (statut_filter,)
        sql += " ORDER BY c.date_demande DESC"
        conges = query(sql, args)
    else:
        sql = """SELECT c.*, tc.nom as type_nom FROM conge c
                 LEFT JOIN type_conge tc ON c.id_type_conge = tc.id_type_conge
                 WHERE c.id_user = %s"""
        args = (user_id,)
        if statut_filter:
            sql += " AND c.statut = %s"
            args = (user_id, statut_filter)
        sql += " ORDER BY c.date_demande DESC"
        conges = query(sql, args)

    types_conge = query("SELECT * FROM type_conge")
    return render_template('conge/liste.html', conges=conges,
                           types_conge=types_conge, statut_filter=statut_filter)


@conge_bp.route('/nouveau', methods=['GET', 'POST'])
@login_required
def nouveau():
    types_conge = query("SELECT * FROM type_conge")
    today = date.today().isoformat()
    soldes = _soldes_conge(session['user_id'])

    if request.method == 'POST':
        id_type = request.form.get('id_type_conge')
        date_debut = request.form.get('date_debut')
        date_fin = request.form.get('date_fin')
        motif = request.form.get('motif', '')

        if not id_type or not date_debut or not date_fin:
            flash("Tous les champs obligatoires doivent être remplis.", "danger")
            return render_template('conge/form.html', types_conge=types_conge, today=today, soldes=soldes)

        try:
            d1 = datetime.strptime(date_debut, '%Y-%m-%d')
            d2 = datetime.strptime(date_fin, '%Y-%m-%d')
            if d1.date() < date.today():
                flash("La date de début ne peut pas être dans le passé.", "danger")
                return render_template('conge/form.html', types_conge=types_conge, today=today, soldes=soldes)
            nb_jours = (d2 - d1).days + 1
            if nb_jours <= 0:
                flash("La date de fin doit être après la date de début.", "danger")
                return render_template('conge/form.html', types_conge=types_conge, today=today, soldes=soldes)
        except ValueError:
            flash("Dates invalides.", "danger")
            return render_template('conge/form.html', types_conge=types_conge, today=today, soldes=soldes)

        s = soldes.get(int(id_type))
        if s and s['plafond'] is not None and nb_jours > s['restant']:
            flash(
                f"Vous n'avez plus assez de jours pour ce type de congé. "
                f"Il vous reste {s['restant']} jour(s) sur {s['plafond']}.",
                "danger"
            )
            return render_template('conge/form.html', types_conge=types_conge, today=today, soldes=soldes)

        overlap = query(
            """SELECT id_conge FROM conge
               WHERE id_user=%s AND statut IN ('en_attente','approuve')
               AND date_debut <= %s AND date_fin >= %s""",
            (session['user_id'], date_fin, date_debut), one=True)
        if overlap:
            flash("Vous avez déjà une demande de congé qui chevauche cette période.", "danger")
            return render_template('conge/form.html', types_conge=types_conge, today=today, soldes=soldes)

        execute(
            """INSERT INTO conge (id_user, id_type_conge, date_debut, date_fin,
               nombre_jours, motif, statut, date_demande)
               VALUES (%s, %s, %s, %s, %s, %s, 'en_attente', NOW())""",
            (session['user_id'], id_type, date_debut, date_fin, nb_jours, motif)
        )

        # Notification RH
        rh_users = query("SELECT id_user FROM utilisateur u JOIN role r ON u.id_role=r.id_role WHERE r.nom_role='RH'")
        for rh in rh_users:
            execute(
                """INSERT INTO notification (id_user, message, type, lu, date_notification)
                   VALUES (%s, %s, 'conge', 0, NOW())""",
                (rh['id_user'], f"Nouvelle demande de congé de {session['prenom']} {session['nom']}")
            )

        flash("Demande de congé soumise avec succès.", "success")
        return redirect(url_for('conge.liste'))

    return render_template('conge/form.html', types_conge=types_conge, today=today, soldes=soldes)


@conge_bp.route('/<int:id>/valider', methods=['POST'])
@login_required
@role_required('RH', 'Admin')
def valider(id):
    action = request.form.get('action')
    commentaire = request.form.get('commentaire', '')
    statut = 'approuve' if action == 'approuver' else 'refuse'

    conge = query("SELECT * FROM conge WHERE id_conge=%s", (id,), one=True)
    if not conge:
        flash("Congé introuvable.", "danger")
        return redirect(url_for('conge.liste'))

    execute(
        """UPDATE conge SET statut=%s, id_valideur=%s,
           date_validation=NOW(), commentaire=%s WHERE id_conge=%s""",
        (statut, session['user_id'], commentaire, id)
    )

    # Notification employé
    msg = f"Votre demande de congé a été {'approuvée' if statut=='approuve' else 'refusée'}."
    execute(
        """INSERT INTO notification (id_user, message, type, lu, date_notification)
           VALUES (%s, %s, 'conge', 0, NOW())""",
        (conge['id_user'], msg)
    )

    flash(f"Demande de congé {statut}.", "success")
    return redirect(url_for('conge.liste'))


@conge_bp.route('/<int:id>/supprimer', methods=['POST'])
@login_required
def supprimer(id):
    conge = query("SELECT * FROM conge WHERE id_conge=%s", (id,), one=True)
    if conge and (conge['id_user'] == session['user_id'] or session.get('role') in ('RH', 'Admin')):
        execute("DELETE FROM conge WHERE id_conge=%s", (id,))
        flash("Demande supprimée.", "success")
    else:
        flash("Action non autorisée.", "danger")
    return redirect(url_for('conge.liste'))
