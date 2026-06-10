from flask import Blueprint, render_template, session
from ..routes.auth import login_required
from ..db import query
from datetime import date

dashboard_bp = Blueprint('dashboard', __name__)


@dashboard_bp.route('/dashboard')
@login_required
def index():
    user_id = session['user_id']
    role = session.get('role')

    stats = {}

    if role in ('RH', 'Admin'):
        stats['total_employes'] = query(
            "SELECT COUNT(*) as c FROM utilisateur WHERE id_role NOT IN (SELECT id_role FROM role WHERE nom_role IN ('RH','Admin'))", one=True)['c']
        stats['conges_en_attente'] = query(
            "SELECT COUNT(*) as c FROM conge WHERE statut='en_attente'", one=True)['c']
        stats['permissions_en_attente'] = query(
            "SELECT COUNT(*) as c FROM permission WHERE statut='en_attente'", one=True)['c']
        stats['presences_aujourd_hui'] = query(
            "SELECT COUNT(*) as c FROM pointage WHERE date_pointage = CURDATE()", one=True)['c']
        stats['conges_approuves'] = query(
            "SELECT COUNT(*) as c FROM conge WHERE statut='approuve'", one=True)['c']
        stats['conges_refuses'] = query(
            "SELECT COUNT(*) as c FROM conge WHERE statut='refuse'", one=True)['c']

        recent_conges = query(
            """SELECT c.*, u.nom, u.prenom, tc.nom as type_nom
               FROM conge c
               LEFT JOIN utilisateur u ON c.id_user = u.id_user
               LEFT JOIN type_conge tc ON c.id_type_conge = tc.id_type_conge
               ORDER BY c.date_demande DESC LIMIT 5""")

        recent_permissions = query(
            """SELECT p.*, u.nom, u.prenom
               FROM permission p
               LEFT JOIN utilisateur u ON p.id_user = u.id_user
               ORDER BY p.date_demande DESC LIMIT 5""")

        notifications = query(
            """SELECT * FROM notification WHERE id_user=%s ORDER BY date_notification DESC LIMIT 5""",
            (user_id,))

        return render_template('dashboard/rh.html',
                               stats=stats,
                               recent_conges=recent_conges,
                               recent_permissions=recent_permissions,
                               notifications=notifications)
    else:
        # Employé dashboard
        stats['mes_conges'] = query(
            "SELECT COUNT(*) as c FROM conge WHERE id_user=%s", (user_id,), one=True)['c']
        stats['conges_approuves'] = query(
            "SELECT COUNT(*) as c FROM conge WHERE id_user=%s AND statut='approuve'", (user_id,), one=True)['c']
        stats['conges_en_attente'] = query(
            "SELECT COUNT(*) as c FROM conge WHERE id_user=%s AND statut='en_attente'", (user_id,), one=True)['c']
        stats['permissions'] = query(
            "SELECT COUNT(*) as c FROM permission WHERE id_user=%s", (user_id,), one=True)['c']

        mes_conges = query(
            """SELECT c.*, tc.nom as type_nom FROM conge c
               LEFT JOIN type_conge tc ON c.id_type_conge = tc.id_type_conge
               WHERE c.id_user=%s ORDER BY c.date_demande DESC LIMIT 5""",
            (user_id,))

        mes_pointages = query(
            """SELECT * FROM pointage WHERE id_user=%s
               ORDER BY date_pointage DESC LIMIT 7""",
            (user_id,))

        notifications = query(
            """SELECT * FROM notification WHERE id_user=%s ORDER BY date_notification DESC LIMIT 5""",
            (user_id,))

        types_conge = query("SELECT * FROM type_conge")
        soldes = {}
        for t in types_conge:
            used = query(
                """SELECT COALESCE(SUM(nombre_jours), 0) as used FROM conge
                   WHERE id_user=%s AND id_type_conge=%s
                   AND statut IN ('approuve','en_attente')
                   AND YEAR(date_debut) = YEAR(CURDATE())""",
                (user_id, t['id_type_conge']), one=True)['used']
            plafond = t['plafond_annuel']
            soldes[t['id_type_conge']] = {
                'nom': t['nom'],
                'plafond': plafond,
                'used': used,
                'restant': plafond - used if plafond is not None else None,
            }

        return render_template('dashboard/employe.html',
                               stats=stats,
                               mes_conges=mes_conges,
                               mes_pointages=mes_pointages,
                               notifications=notifications,
                               soldes=soldes,
                               today=date.today())
