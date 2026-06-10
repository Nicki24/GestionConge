-- ============================================================
-- MIGRATION v2 – Appliquer les corrections à la base existante
-- ============================================================
-- Usage : exécuter dans phpMyAdmin (onglet SQL)
-- ============================================================

USE `solde_conge`;

-- 1. Ajouter les colonnes manquantes à la table `permission`
ALTER TABLE `permission`
  ADD COLUMN `commentaire`     TEXT      DEFAULT NULL AFTER `id_valideur`,
  ADD COLUMN `date_validation` DATETIME  DEFAULT NULL AFTER `id_valideur`;

-- 2. Supprimer les doublons dans `pointage` avant d'ajouter la contrainte
DELETE p1 FROM `pointage` p1
INNER JOIN `pointage` p2
WHERE p1.id_pointage < p2.id_pointage
  AND (p1.id_user = p2.id_user OR (p1.id_user IS NULL AND p2.id_user IS NULL))
  AND (p1.date_pointage = p2.date_pointage OR (p1.date_pointage IS NULL AND p2.date_pointage IS NULL));

-- 3. Ajouter UNIQUE KEY sur (id_user, date_pointage)
ALTER TABLE `pointage`
  ADD UNIQUE INDEX `uk_user_date` (`id_user`, `date_pointage`);

-- 4. Ajouter plafond_annuel à type_conge
ALTER TABLE `type_conge`
  ADD COLUMN `plafond_annuel` INT DEFAULT NULL AFTER `description`;

UPDATE `type_conge` SET `plafond_annuel` = 22 WHERE `nom` = 'Congé annuel';
UPDATE `type_conge` SET `plafond_annuel` = 5  WHERE `nom` = 'Congé exceptionnel';

-- 5. Passer toutes les tables en InnoDB
ALTER TABLE `conge`        ENGINE = InnoDB;
ALTER TABLE `departement`  ENGINE = InnoDB;
ALTER TABLE `notification` ENGINE = InnoDB;
ALTER TABLE `permission`   ENGINE = InnoDB;
ALTER TABLE `pointage`     ENGINE = InnoDB;
ALTER TABLE `poste`        ENGINE = InnoDB;
ALTER TABLE `role`         ENGINE = InnoDB;
ALTER TABLE `type_conge`   ENGINE = InnoDB;
ALTER TABLE `utilisateur`  ENGINE = InnoDB;
