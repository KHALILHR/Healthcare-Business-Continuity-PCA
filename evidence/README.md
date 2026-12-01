# Preuves du laboratoire

Les captures proviennent du rapport P2.2 v2. Elles sont classées par usage. Le [manifeste](inventaire.csv) donne la page du PDF source, le numéro de figure et le SHA-256 de chaque fichier. Les pages sont comptées depuis la couverture.

| Dossier | Preuves retenues |
| --- | --- |
| [01 · Infrastructure](01-infrastructure/) | Installation Ubuntu et service Gunicorn |
| [02 · Réplication](02-replication/) | TLS sur le flux PostgreSQL et contrôle final du retard WAL |
| [03 · Sécurité](03-security/) | Modifications refusées pour le rôle de consultation |
| [04 · Sauvegarde et restauration](04-backup-restore/) | Exécution de la sauvegarde et restauration en cluster de test |
| [05 · Basculement](05-failover/) | Sortie du script de basculement semi-automatique |
| [06 · Tableau de bord d’urgence](06-emergency-dashboard/) | Réplica avant incident et pendant l’arrêt de Primary |
| [07 · Continuité hors SI](07-offline-continuity/) | Exécution de l’export et planification du PDF sur Standby |

Les captures retenues montrent les services, les compteurs de test et l’état des VM. Le kit d’urgence et les captures qui affichent des lignes patient ont été écartés. Les captures d’export et du timer établissent que le kit a été produit et planifié. Le rapport décrit séparément la consultation du fichier local pendant la panne.
