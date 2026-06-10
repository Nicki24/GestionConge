import mysql.connector
from flask import current_app, g


def get_db():
    if 'db' not in g:
        cfg = current_app.config
        g.db = mysql.connector.connect(
            host=cfg['MYSQL_HOST'],
            port=cfg['MYSQL_PORT'],
            user=cfg['MYSQL_USER'],
            password=cfg['MYSQL_PASSWORD'],
            database=cfg['MYSQL_DB'],
            charset=cfg['MYSQL_CHARSET'],
            autocommit=False,
        )
    return g.db


def close_db(e=None):
    db = g.pop('db', None)
    if db is not None and db.is_connected():
        db.close()


def query(sql, args=(), one=False, commit=False):
    """Execute a query and return results."""
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute(sql, args)
    if commit:
        db.commit()
        cursor.close()
        return cursor.lastrowid
    rv = cursor.fetchone() if one else cursor.fetchall()
    cursor.close()
    return rv


def execute(sql, args=(), commit=True):
    """Execute a modifying query (INSERT/UPDATE/DELETE)."""
    db = get_db()
    cursor = db.cursor()
    cursor.execute(sql, args)
    if commit:
        db.commit()
    last_id = cursor.lastrowid
    cursor.close()
    return last_id
