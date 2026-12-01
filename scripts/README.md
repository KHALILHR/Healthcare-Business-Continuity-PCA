# Scripts et démonstration

La [fiche de démonstration adaptée pour le dépôt](Commandes_Demonstration_PCA.md) reprend la séquence du document original trouvé avec les livrables. Elle permet de lire les contrôles dans l’ordre et d’expliquer les scénarios.

| Script d’origine | Emplacement sur la VM |
| --- | --- |
| Sauvegarde PostgreSQL | [Primary](primary/clinic-backup.sh) et [Standby](standby/clinic-backup.sh) · `/usr/local/bin/clinic-backup.sh` |
| [Basculement semi-automatique](primary/clinic-failover.sh) | Primary · `/usr/local/bin/clinic-failover.sh` dans l’essai de la figure 7.5 |
| [Export du kit d’urgence](standby/export_emergency_pdf.py) | Standby · `/opt/clinic-app/export_emergency_pdf.py` |

La sauvegarde s’interrompt si la VM est en récupération. Elle génère le dump, exporte les rôles sans mots de passe et vérifie le manifeste SHA-256. L’utilitaire `setfacl` provient du paquet `acl`.

L’essai semi-automatique utilisait la VM nommée Primary comme réplica après un premier basculement. Le script reprend les adresses, le premier état de la base et la ligne fictive de cet essai. La confirmation de l’arrêt de l’ancien primaire précède toute promotion. L’export PDF lit quant à lui la base avec le compte de consultation.

Les empreintes et les chemins d’origine figurent dans l’[inventaire des sources](../docs/inventaire-sources-vm.csv). Les captures concernent les exécutions historiques. La préparation du dépôt n’a pas rejoué ces opérations.
