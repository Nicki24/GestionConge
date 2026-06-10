-- ============================================================
-- GestionConge – Données initiales (seed)
-- À importer APRÈS solde_conge.sql dans phpMyAdmin
-- ============================================================

USE `solde_conge`;

-- Rôles
INSERT INTO `role` (`nom_role`) VALUES
  ('Admin'),
  ('RH'),
  ('Employé');

-- Postes
INSERT INTO `poste` (`nom_poste`, `description`) VALUES
  ('Développeur', 'Développement logiciel'),
  ('Comptable', 'Gestion financière'),
  ('Chargé RH', 'Gestion des ressources humaines'),
  ('Commercial', 'Vente et prospection'),
  ('Directeur', 'Direction générale');

-- Départements
INSERT INTO `departement` (`nom_departement`, `description`) VALUES
  ('Informatique', 'Département technique'),
  ('Finance', 'Département financier'),
  ('Ressources Humaines', 'Département RH'),
  ('Commercial', 'Département commercial'),
  ('Direction', 'Direction générale');

-- Types de congé
INSERT INTO `type_conge` (`nom`, `description`, `plafond_annuel`) VALUES
  ('Congé annuel',       'Congé payé annuel',                    22),
  ('Congé maladie',      'Arrêt maladie avec justificatif',      NULL),
  ('Congé maternité',    'Congé maternité légal',                NULL),
  ('Congé sans solde',   'Congé non rémunéré',                   NULL),
  ('Congé exceptionnel', 'Événement familial ou autre',          5);

-- ============================================================
-- Utilisateurs (mot de passe = "admin123" pour tous)
-- Hash bcrypt de "admin123"
-- ============================================================
INSERT INTO `utilisateur`
  (`nom`, `prenom`, `email`, `mot_de_passe`, `contact`, `salaire`,
   `id_role`, `id_poste`, `id_departement`, `date_embauche`, `statut`)
VALUES
-- Admin
('Rakoto', 'Jean', 'admin@gestionconge.mg',
 'pbkdf2:sha256:260000$GvGLfmvDHEBEJPKm$e7a01ea1bf03ab4b8dbff5e77dc7c95e2a26d9893c3c1453d9c24f1b5e3e21d2',
 '+261 34 00 00 01', 2500000.00, 1, 5, 5, '2020-01-01', 'actif'),

-- RH
('Rasoa', 'Marie', 'rh@gestionconge.mg',
 'pbkdf2:sha256:260000$GvGLfmvDHEBEJPKm$e7a01ea1bf03ab4b8dbff5e77dc7c95e2a26d9893c3c1453d9c24f1b5e3e21d2',
 '+261 34 00 00 02', 1800000.00, 2, 3, 3, '2020-03-15', 'actif'),

-- Employés
('Andrianivo', 'Paul', 'paul@gestionconge.mg',
 'pbkdf2:sha256:260000$GvGLfmvDHEBEJPKm$e7a01ea1bf03ab4b8dbff5e77dc7c95e2a26d9893c3c1453d9c24f1b5e3e21d2',
 '+261 34 00 00 03', 1200000.00, 3, 1, 1, '2021-06-01', 'actif'),

('Rabe', 'Sophie', 'sophie@gestionconge.mg',
 'pbkdf2:sha256:260000$GvGLfmvDHEBEJPKm$e7a01ea1bf03ab4b8dbff5e77dc7c95e2a26d9893c3c1453d9c24f1b5e3e21d2',
 '+261 34 00 00 04', 1100000.00, 3, 2, 2, '2022-01-10', 'actif'),

('Ramiandrisoa', 'Luc', 'luc@gestionconge.mg',
 'pbkdf2:sha256:260000$GvGLfmvDHEBEJPKm$e7a01ea1bf03ab4b8dbff5e77dc7c95e2a26d9893c3c1453d9c24f1b5e3e21d2',
 '+261 34 00 00 05', 1300000.00, 3, 4, 4, '2021-09-20', 'actif');
