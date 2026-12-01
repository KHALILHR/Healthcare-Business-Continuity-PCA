# Services et temporisateurs

Les unités viennent de `/etc/systemd/system/` sur les deux VM. Le dossier [`common/`](common/) contient les fichiers dont les octets sont identiques. Les dossiers [`primary/`](primary/) et [`standby/`](standby/) conservent les autres fichiers.

| Nœud | Unité observée | Rôle |
| --- | --- | --- |
| Primary et Standby | `clinic-app.service` | Lancer Gunicorn pour l’application Flask |
| Primary et Standby | `clinic-backup.service`, `clinic-backup.timer` | Unités installées sur les deux VM. Le plan nominal programme la sauvegarde sur Primary. |
| Standby | `clinic-emergency-export.service`, `clinic-emergency-export.timer` | Exporter le PDF d’urgence en lecture seule |

Le timer de sauvegarde indique 02 h 00 UTC chaque jour. Le timer d’urgence indique `OnCalendar=*-*-* *:00/15:00`. Les [preuves](../evidence/07-offline-continuity/) montrent une exécution réussie et un timer en attente. Le service web et l’export PDF lisent les valeurs d’environnement définies localement. Voir l’[exemple](../app/clinic-app.env.example).
