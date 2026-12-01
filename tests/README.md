# Registre des essais de laboratoire

Ces observations proviennent du rapport P2.2 v2 et de la fiche de démonstration. Les chronométrages n’ont pas été rejoués pour préparer le dépôt.

| Contrôle | Observation | Périmètre et source |
| --- | --- | --- |
| Basculement manuel | 455,17 s | Scénario avec contrôles opérateur. Rapport, fig. 7.3. |
| Basculement semi-automatique | 19 s | Durée affichée par le script après confirmation opérateur. [Fig. 7.5](../evidence/05-failover/basculement-semi-automatique.png). |
| Consultation dégradée | 180,21 s | Chronométrage avec le réplica déjà joignable, sans promotion. Rapport, fig. 9.3 à 9.5. |
| Consultation hors SI | 140,37 s | Ouverture et contrôle de la copie locale lors de l’arrêt des deux VM. Rapport, fig. 9.12 et 9.13. |
| Restauration isolée | 0,062 s | Temps de la seule commande `pg_restore` pour le jeu initial, sur le cluster de test en port 5433. [Fig. 6.10](../evidence/04-backup-restore/restauration-isolee.png). |
| Retard WAL | 0 octet | Observation ponctuelle, flux asynchrone et TLS observé. [Fig. 9.15](../evidence/02-replication/controle-final.png). |
| Droits du compte de consultation | Écriture refusée | Tentatives encadrées par transaction sur traitements et allergies. [Fig. 8.2](../evidence/03-security/role-consultation.png). |
| Export PDF | Service réussi, timer actif | [Fig. 8.4](../evidence/07-offline-continuity/export-reussi.png) et [fig. 8.6](../evidence/07-offline-continuity/timer-export.png). |

Les durées décrivent des exercices et des opérations de tailles différentes. La restauration du jeu médical étendu et des droits de rôles reste à valider. Les scénarios S2 (énergie), S3 (personnel) et S4 (bâtiment) sont documentés dans le PCA et restent à exercer. Les formulaires et l’annuaire doivent être validés par les métiers.
