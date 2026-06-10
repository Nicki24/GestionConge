# 📘 CAHIER DES CHARGES

## Système de Gestion de Congés et de Présence

---

## 1. 🎯 Contexte du projet

Dans une entreprise, la gestion des congés, des permissions et des présences est souvent effectuée manuellement ou à l’aide d’outils peu adaptés.

Ce projet consiste à développer une application web permettant de :

* gérer les employés
* gérer les demandes de congé et de permission
* suivre les présences (pointage)
* faciliter la validation par le service RH

---

## 2. 🎯 Objectifs

### Objectif principal

Mettre en place un système informatique permettant d’automatiser la gestion des congés et des présences.

### Objectifs spécifiques

* Réduire les erreurs humaines
* Centraliser les informations
* Améliorer le suivi des employés
* Accélérer le processus de validation RH

---

## 3. 👥 Acteurs du système

### 1. Employé

* Faire une demande de congé
* Faire une demande de permission
* Consulter ses demandes
* Consulter ses pointages

### 2. RH (Ressources Humaines)

* Consulter toutes les demandes
* Valider ou refuser les demandes
* Gérer les employés
* Consulter les présences

### 3. Administrateur (optionnel)

* Gérer les rôles
* Gérer les postes et départements

---

## 4. 🧩 Fonctionnalités principales

### 🔐 Authentification

* Connexion avec email et mot de passe
* Gestion des rôles (Admin, RH, Employé)

---

### 👤 Gestion des utilisateurs

* Ajouter un utilisateur
* Modifier un utilisateur
* Supprimer un utilisateur
* Affecter un rôle, un poste et un département

---

### 📝 Gestion des congés

* Demande de congé par l’employé
* Consultation des demandes
* Validation / refus par le RH
* Historique des congés

---

### ⏳ Gestion des permissions

* Demande de sortie (urgence, déplacement)
* Validation / refus par le RH

---

### ⏱️ Gestion du pointage

* Enregistrement des heures d’entrée et de sortie
* Statut : présent, absent, retard

---

### 🔔 Notifications

* Notification lors d’une demande
* Notification après validation ou refus
* Indication lu / non lu

---

## 5. 🗄️ Modélisation des données

Le système repose sur les tables suivantes :

* utilisateur
* rôle
* poste
* département
* congé
* type_conge
* permission
* pointage
* notification

Les relations permettent :

* d’associer les utilisateurs à un rôle, poste et département
* de lier les demandes aux utilisateurs
* de gérer la validation par les RH

---

## 6. 🔄 Règles de gestion

* Un employé peut faire plusieurs demandes de congé
* Une demande doit être validée par un RH
* Une demande peut être : en attente, approuvée ou refusée
* Une permission est différente d’un congé (durée plus courte)
* Une notification est créée après chaque action importante
* Un utilisateur doit avoir un seul rôle

---

## 7. 🛠️ Technologies utilisées

### Backend

* Python (framework recommandé : Flask ou Django)

### Frontend

* HTML
* CSS
* JavaScript
* React

### Base de données

* MySQL (via WampServer)

### Outils

* phpMyAdmin
* VS Code

---

## 8. 🎨 Interfaces attendues

### Employé

* Tableau de bord
* Formulaire demande congé
* Formulaire permission
* Liste des demandes

### RH

* Tableau de bord RH
* Liste des demandes
* Bouton Valider / Refuser
* Gestion des utilisateurs

---

## 9. 🔐 Sécurité

* Authentification obligatoire
* Protection des accès selon le rôle
* Validation des données côté serveur
* Hash des mots de passe

---

## 10. 📈 Évolutions possibles

* Gestion des jours de congé restants
* Export PDF
* Statistiques (graphiques)
* Application mobile
* Notifications en temps réel

---

## 11. 📅 Planning (exemple)

* Conception base de données : ✔️
* Développement backend : en cours
* Développement frontend : à venir
* Tests : à venir
* Déploiement : à venir

---

## ✅ Conclusion

Ce projet permettra d’améliorer considérablement la gestion interne des ressources humaines grâce à une solution centralisée, fiable et évolutive, basée sur des technologies modernes (Python et React).
