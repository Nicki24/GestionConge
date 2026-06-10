from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from ..routes.auth import login_required, role_required
from ..db import query, execute
from datetime import datetime, date

permission_bp = Blueprint('permission', __name__, url_prefix='/permissions')


@permission_bp.route('/')
@login_required
def liste():
    role = session.get('role')
    user_id = session['user_id']
    statut_filter = request.args.get('statut', '')

    if role in ('RH', 'Admin'):
        sql = """SELECT p.*, u.nom, u.prenom,
                        v.nom as valideur_nom, v.prenom as valideur_prenom
                 FROM permission p
                 LEFT JOIN utilisateur u ON p.id_user = u.id_user
                 LEFT JOIN utilisateur v ON p.id_valideur = v.id_user"""
        args = ()
        if statut_filter:
            sql += " WHERE p.statut = %s"
            args = (statut_filter,)
        sql += " ORDER BY p.date_demande DESC"
    else:
        sql = """SELECT p.* FROM permission p WHERE p.id_user = %s"""
        args = (user_id,)
        if statut_filter:
            sql += " AND p.statut = %s"
            args = (user_id, statut_filter)
        sql += " ORDER BY p.date_demande DESC"

    permissions = query(sql, args)
    return render_template('permission/liste.html', permissions=permissions,
                           statut_filter=statut_filter)


@permission_bp.route('/nouvelle', methods=['GET', 'POST'])
@login_required
def nouvelle():
    today = date.today().isoformat()

    if request.method == 'POST':
        date_p = request.form.get('date_permission')
        heure_sortie = request.form.get('heure_sortie')
        heure_retour = request.form.get('heure_retour')
        motif = request.form.get('motif', '')

        if not date_p or not heure_sortie or not heure_retour:
            flash("Tous les champs obligatoires doivent être remplis.", "danger")
            return render_template('permission/form.html', today=today)

        try:
            if datetime.strptime(date_p, '%Y-%m-%d').date() < date.today():
                flash("La date de la permission ne peut pas être dans le passé.", "danger")
                return render_template('permission/form.html', today=today)
        except ValueError:
            flash("Date invalide.", "danger")
            return render_template('permission/form.html', today=today)

        if heure_retour <= heure_sortie:
            flash("L'heure de retour doit être après l'heure de sortie.", "danger")
            return render_template('permission/form.html', today=today)

        execute(
            """INSERT INTO permission (id_user, date_permission, heure_sortie,
               heure_retour, motif, statut, date_demande)
               VALUES (%s, %s, %s, %s, %s, 'en_attente', NOW())""",
            (session['user_id'], date_p, heure_sortie, heure_retour, motif)
        )

        rh_users = query("SELECT id_user FROM utilisateur u JOIN role r ON u.id_role=r.id_role WHERE r.nom_role='RH'")
        for rh in rh_users:
            execute(
                """INSERT INTO notification (id_user, message, type, lu, date_notification)
                   VALUES (%s, %s, 'permission', 0, NOW())""",
                (rh['id_user'], f"Nouvelle demande de permission de {session['prenom']} {session['nom']}")
            )

        flash("Demande de permission soumise.", "success")
        return redirect(url_for('permission.liste'))

    return render_template('permission/form.html', today=today)


@permission_bp.route('/<int:id>/valider', methods=['POST'])
@login_required
@role_required('RH', 'Admin')
def valider(id):
    action = request.form.get('action')
    commentaire = request.form.get('commentaire', '')
    statut = 'approuve' if action == 'approuver' else 'refuse'

    perm = query("SELECT * FROM permission WHERE id_permission=%s", (id,), one=True)
    if not perm:
        flash("Permission introuvable.", "danger")
        return redirect(url_for('permission.liste'))

    execute(
        """UPDATE permission SET statut=%s, id_valideur=%s,
           date_validation=NOW(), commentaire=%s WHERE id_permission=%s""",
        (statut, session['user_id'], commentaire, id)
    )

    msg = f"Votre demande de permission a été {'approuvée' if statut=='approuve' else 'refusée'}."
    execute(
        """INSERT INTO notification (id_user, message, type, lu, date_notification)
           VALUES (%s, %s, 'permission', 0, NOW())""",
        (perm['id_user'], msg)
    )

    flash(f"Permission {statut}.", "success")
    return redirect(url_for('permission.liste'))


@permission_bp.route('/<int:id>/supprimer', methods=['POST'])
@login_required
def supprimer(id):
    perm = query("SELECT * FROM permission WHERE id_permission=%s", (id,), one=True)
    if perm and (perm['id_user'] == session['user_id'] or session.get('role') in ('RH', 'Admin')):
        execute("DELETE FROM permission WHERE id_permission=%s", (id,))
        flash("Permission supprimée.", "success")
    else:
        flash("Action non autorisée.", "danger")
    return redirect(url_for('permission.liste'))
