from flask import Blueprint, render_template, request, redirect, url_for, session, jsonify
from ..routes.auth import login_required
from ..db import query, execute

notification_bp = Blueprint('notification', __name__, url_prefix='/notifications')


@notification_bp.route('/')
@login_required
def liste():
    user_id = session['user_id']
    notifications = query(
        "SELECT * FROM notification WHERE id_user=%s ORDER BY date_notification DESC",
        (user_id,))
    return render_template('notification/liste.html', notifications=notifications)


@notification_bp.route('/count')
@login_required
def count():
    user_id = session['user_id']
    result = query(
        "SELECT COUNT(*) as c FROM notification WHERE id_user=%s AND lu=0",
        (user_id,), one=True)
    return jsonify({'count': result['c']})


@notification_bp.route('/<int:id>/lire', methods=['POST'])
@login_required
def lire(id):
    execute("UPDATE notification SET lu=1 WHERE id_notification=%s AND id_user=%s",
            (id, session['user_id']))
    return redirect(url_for('notification.liste'))


@notification_bp.route('/tout-lire', methods=['POST'])
@login_required
def tout_lire():
    execute("UPDATE notification SET lu=1 WHERE id_user=%s", (session['user_id'],))
    return redirect(url_for('notification.liste'))


@notification_bp.route('/<int:id>/supprimer', methods=['POST'])
@login_required
def supprimer(id):
    execute("DELETE FROM notification WHERE id_notification=%s AND id_user=%s",
            (id, session['user_id']))
    return redirect(url_for('notification.liste'))
