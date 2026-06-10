from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from werkzeug.security import check_password_hash, generate_password_hash
from ..db import query

auth_bp = Blueprint('auth', __name__)


def login_required(f):
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated


def role_required(*roles):
    from functools import wraps
    def decorator(f):
        @wraps(f)
        def decorated(*args, **kwargs):
            if session.get('role') not in roles:
                flash("Accès refusé.", "danger")
                return redirect(url_for('dashboard.index'))
            return f(*args, **kwargs)
        return decorated
    return decorator


@auth_bp.route('/', methods=['GET', 'POST'])
@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if 'user_id' in session:
        return redirect(url_for('dashboard.index'))

    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '').strip()

        user = query(
            """SELECT u.*, r.nom_role FROM utilisateur u
               LEFT JOIN role r ON u.id_role = r.id_role
               WHERE u.email = %s AND u.statut = 'actif'""",
            (email,), one=True
        )

        if user and check_password_hash(user['mot_de_passe'], password):
            session.clear()
            session['user_id'] = user['id_user']
            session['nom'] = user['nom']
            session['prenom'] = user['prenom']
            session['email'] = user['email']
            session['role'] = user['nom_role']
            session['id_role'] = user['id_role']
            flash(f"Bienvenue, {user['prenom']} {user['nom']} !", "success")
            return redirect(url_for('dashboard.index'))
        else:
            flash("Email ou mot de passe incorrect.", "danger")

    return render_template('auth/login.html')


@auth_bp.route('/logout')
def logout():
    session.clear()
    flash("Vous êtes déconnecté.", "info")
    return redirect(url_for('auth.login'))
