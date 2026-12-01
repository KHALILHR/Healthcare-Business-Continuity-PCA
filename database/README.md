# Base PostgreSQL

Le laboratoire utilisait PostgreSQL 16 et une base `clinic_db`. Le rapport présente les tables `patients`, `medecins`, `rendez_vous`, `traitements` et `allergies` ainsi que la vue `vue_dossier_urgence`. Le rapport et les captures indiquent 11 dossiers pour le jeu d’essai étendu.

[`observations.sql`](observations.sql) reprend les lectures de rôle, de réplication et de volume de la fiche de démonstration. C’est un exemple reconstitué à partir des requêtes documentées. Utiliser la base et un compte autorisé du laboratoire pour consulter les vues système. La requête de réplication est à lire sur le primaire. La vue d’urgence doit exister pour le comptage.

Les fichiers SQL d’origine pour le DDL, les vues, l’initialisation et les droits n’ont pas été retrouvés parmi les sources des VM. Le code et le rapport documentent le modèle. Le [guide d’export](../docs/export-vm.md#extraire-un-schéma-en-labsence-du-ddl-source) décrit comment obtenir un schéma en lecture seule après redémarrage du laboratoire.
