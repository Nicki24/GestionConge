import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'gestion_conge_secret_key_2026'

    # MySQL WampServer config
    MYSQL_HOST = '127.0.0.1'
    MYSQL_PORT = 3306
    MYSQL_USER = 'root'
    MYSQL_PASSWORD = ''          # WampServer default: empty password
    MYSQL_DB = 'solde_conge'
    MYSQL_CHARSET = 'utf8mb4'
