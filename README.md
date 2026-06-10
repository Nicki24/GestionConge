# GestionConge — Système de Gestion de Congés et Présences

Application web de gestion RH permettant de gérer les employés, les demandes de congé et permission, ainsi que le pointage (présences).

![Dashboard RH](Images/Capture%20d'écran%202026-06-10%20152911.png)

---

## Table des matières

- [Fonctionnalités](#fonctionnalités)
- [Aperçu de l'interface](#aperçu-de-linterface)
- [Technologies utilisées](#technologies-utilisées)
- [Prérequis](#prérequis)
- [Installation et déploiement](#installation-et-déploiement)
- [Comptes de test](#comptes-de-test)
- [Structure du projet](#structure-du-projet)
- [Guide d'utilisation](#guide-dutilisation)
- [API - Routes principales](#api---routes-principales)
- [ Évolutions possibles](#-évolutions-possibles)

---

## Fonctionnalités

###  Authentification
- Connexion sécurisée avec email et mot de passe (hash bcrypt)
- 3 rôles : **Admin**, **RH**, **Employé**
- Déconnexion

###  Gestion des utilisateurs (RH / Admin)
- Ajouter, modifier, supprimer un employé
- Affecter un rôle, un poste et un département
- Recherche par nom, prénom ou email

###  Gestion des congés
- Demande de congé avec choix du type (annuel, maladie, maternité, sans solde, exceptionnel)
- Calcul automatique du nombre de jours et vérification du solde disponible
- Détection des chevauchements de dates
- Validation / refus par le RH avec commentaire
- Consultation de l'historique complet

### ⏳ Gestion des permissions
- Demande de sortie avec date et heures
- Validation / refus par le RH

### ⏱️ Gestion du pointage
- Pointage d'entrée / sortie par l'employé
- Saisie manuelle par le RH
- Statut : présent, absent, retard
- Calcul automatique de la durée

###  Notifications
- Notification au RH lors d'une nouvelle demande
- Notification à l'employé après validation ou refus
- Indicateur de notifications non lues (polling AJAX toutes les 30s)
- Marquer comme lu / tout lire / supprimer

---

## Aperçu de l'interface

| Page | Aperçu |
|------|--------|
| **Connexion** | Formulaire de connexion sécurisé |
| **Dashboard RH** | Statistiques (employés, demandes en attente, présences du jour) |
| **Dashboard Employé** | Mes congés, mes pointages, soldes disponibles |
| **Liste des congés** | Filtres par statut (tous, en attente, approuvés, refusés) |
| **Liste des employés** | Recherche, création, modification, suppression |
| **Formulaire congé** | Sélection du type, dates, calcul automatique des jours |
| **Notifications** | Centre de notifications avec compteur en temps réel |

![Dashboard Employé](Images/Capture%20d'écran%202026-06-10%20153013.png)

---

## Technologies utilisées

| Technologie | Version |
|-------------|---------|
| **Python** | 3.10+ |
| **Flask** | 3.0.3 |
| **MySQL** | 8.3.0 (via WampServer / XAMPP) |
| **mysql-connector-python** | 8.4.0 |
| **Werkzeug** | 3.0.3 |
| **HTML5 / CSS3 / JavaScript** | — |
| **Font Awesome 6** | Icônes |
| **Google Fonts (Inter)** | Typographie |

---

## Prérequis

Avant de commencer, assurez-vous d'avoir installé :

1. **Python 3.10+** → [python.org](https://www.python.org/downloads/)
2. **MySQL 8** via WampServer → [wampserver.com](https://www.wampserver.com/) (ou XAMPP, MySQL Community Server)
3. **pip** (inclus avec Python)
4. **Git** (optionnel, pour cloner le dépôt)

---

## Installation et déploiement

### 1. Cloner le projet

```bash
git clone https://github.com/Nicki24/GestionConge.git
cd GestionConge
```

Ou téléchargez et extrayez l'archive ZIP.

### 2. Créer un environnement virtuel (recommandé)

```bash
python -m venv env
```

- **Windows :** `env\Scripts\activate`
- **Linux / Mac :** `source env/bin/activate`

### 3. Installer les dépendances

```bash
pip install -r requirements.txt
```

### 4. Configurer la base de données

#### Étape A : Créer la base

Lancez WampServer, ouvrez **phpMyAdmin** (http://localhost/phpmyadmin), puis exécutez le fichier SQL principal :

```sql
SOURCE chemin/vers/GestionConge/Database/solde_conge.sql;
```

Ou importez `Database/solde_conge.sql` depuis phpMyAdmin (onglet "Importer").

#### Étape B : Appliquer la migration v2

Exécutez `Database/migration_v2.sql` dans phpMyAdmin pour ajouter les colonnes manquantes et les index.

#### Étape C : Insérer les données de test (optionnel)

Exécutez `Database/seed_data.sql` dans phpMyAdmin, ou utilisez le script Python :

```bash
python init_db.py
```

> Le script `init_db.py` insère les rôles, postes, départements, types de congé et 5 utilisateurs de test avec le mot de passe `admin123`.

### 5. Configuration de l'application

Les paramètres de connexion MySQL se trouvent dans `app/config.py` :

```python
MYSQL_HOST = '127.0.0.1'
MYSQL_PORT = 3306
MYSQL_USER = 'root'
MYSQL_PASSWORD = ''          # WampServer : vide par défaut
MYSQL_DB = 'solde_conge'
```

Modifiez-les si votre configuration MySQL est différente.

### 6. Lancer l'application

```bash
python run.py
```

L'application est accessible sur : **http://localhost:5000**

---

## Comptes de test

| Rôle | Email | Mot de passe |
|------|-------|-------------|
|  **Admin** | admin@gestionconge.mg | admin123 |
|  **RH** | rh@gestionconge.mg | admin123 |
|  **Employé** | paul@gestionconge.mg | admin123 |
|  **Employé** | sophie@gestionconge.mg | admin123 |
|  **Employé** | luc@gestionconge.mg | admin123 |

---

## Structure du projet

```
GestionConge/
├── run.py                    # Point d'entrée de l'application
├── init_db.py                # Script d'initialisation de la BDD
├── requirements.txt          # Dépendances Python
├── .gitignore
├── README.md
├── Database/
│   ├── solde_conge.sql       # Structure complète de la base
│   ├── migration_v2.sql      # Corrections et améliorations
│   └── seed_data.sql         # Données initiales
├── Images/
│   ├── Capture d'écran 2026-06-10 152911.png
│   └── Capture d'écran 2026-06-10 153013.png
└── app/
    ├── __init__.py            # create_app(), enregistrement des blueprints
    ├── config.py              # Configuration MySQL
    ├── db.py                  # Couche d'accès aux données
    ├── routes/
    │   ├── auth.py            # Authentification (login/logout)
    │   ├── dashboard.py       # Tableaux de bord RH / Employé
    │   ├── conge.py           # Gestion des congés
    │   ├── permission.py      # Gestion des permissions
    │   ├── pointage.py        # Gestion du pointage
    │   ├── utilisateur.py     # Gestion des utilisateurs
    │   └── notification.py    # Centre de notifications
    ├── templates/
    │   ├── base.html          # Template de base (sidebar, topbar)
    │   ├── auth/login.html
    │   ├── dashboard/{employe,rh}.html
    │   ├── conge/{form,liste}.html
    │   ├── permission/{form,liste}.html
    │   ├── pointage/{form,liste}.html
    │   ├── utilisateur/{form,liste}.html
    │   └── notification/liste.html
    └── static/
        ├── css/style.css
        └── js/main.js
```

---

## Guide d'utilisation

### En tant qu'**Employé**

1. **Connexion** avec votre email et mot de passe
2. **Tableau de bord** : visualisez vos statistiques (congés, pointages, soldes)
3. **Demander un congé** : cliquez sur "Congés" → "Nouvelle demande", choisissez le type, les dates et le motif
4. **Demander une permission** : cliquez sur "Permissions" → "Nouvelle permission"
5. **Pointer** : dans "Pointage", cliquez sur "Pointer l'entrée" le matin et "Pointer la sortie" le soir
6. **Notifications** : consultez vos notifications (validation, refus)

### En tant que **RH** (ou Admin)

1. **Tableau de bord RH** : vue d'ensemble des demandes en attente, présences du jour
2. **Valider/Refuser** : dans "Congés" ou "Permissions", utilisez les boutons vert/rouge sur les demandes en attente
3. **Gérer les employés** : dans "Employés", ajoutez, modifiez ou supprimez des comptes
4. **Pointage** : consultez les pointages de tous les employés, ajoutez des pointages manuels

---

## API - Routes principales

### Authentification
| Méthode | Route | Description |
|---------|-------|-------------|
| GET/POST | `/login` | Page de connexion |
| GET | `/logout` | Déconnexion |

### Dashboard
| Méthode | Route | Description |
|---------|-------|-------------|
| GET | `/dashboard` | Tableau de bord (RH ou Employé) |

### Congés
| Méthode | Route | Description |
|---------|-------|-------------|
| GET | `/conges/` | Liste des congés |
| GET/POST | `/conges/nouveau` | Nouvelle demande |
| POST | `/conges/<id>/valider` | Valider/Refuser (RH/Admin) |
| POST | `/conges/<id>/supprimer` | Supprimer une demande |

### Permissions
| Méthode | Route | Description |
|---------|-------|-------------|
| GET | `/permissions/` | Liste des permissions |
| GET/POST | `/permissions/nouvelle` | Nouvelle demande |
| POST | `/permissions/<id>/valider` | Valider/Refuser (RH/Admin) |
| POST | `/permissions/<id>/supprimer` | Supprimer |

### Pointage
| Méthode | Route | Description |
|---------|-------|-------------|
| GET | `/pointage/` | Liste des pointages |
| POST | `/pointage/pointer` | Pointer entrée/sortie |
| GET/POST | `/pointage/ajouter` | Ajout manuel (RH/Admin) |

### Notifications
| Méthode | Route | Description |
|---------|-------|-------------|
| GET | `/notifications/` | Centre de notifications |
| GET | `/notifications/count` | Compteur non lues (AJAX) |
| POST | `/notifications/<id>/lire` | Marquer comme lue |
| POST | `/notifications/tout-lire` | Tout marquer comme lu |

---

##  Évolutions possibles

- [ ] Gestion des jours de congé restants avec report d'une année sur l'autre
- [ ] Export PDF des demandes et des pointages
- [ ] Statistiques et graphiques (Chart.js)
- [ ] Notifications en temps réel (WebSocket)
- [ ] Application mobile (PWA)
- [ ] Envoi d'email automatique
- [ ] Mode sombre (Dark mode)
- [ ] Pagination des listes
- [ ] Tests unitaires et d'intégration

---

## Licence

Ce projet est développé à titre éducatif et professionnel. Vous êtes libre de l'utiliser, le modifier et le distribuer.

---

Développé avec ❤️ par **Nicki24**
