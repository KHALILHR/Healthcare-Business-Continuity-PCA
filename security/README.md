# Contrôles observés

- PostgreSQL a répliqué sur le réseau privé avec TLS lors du contrôle. Ce résultat décrit le flux de réplication. L’application de laboratoire utilisait HTTP.
- Les [règles de Primary](primary/ufw-user.rules) et [de Standby](standby/ufw-user.rules) limitent l’accès PostgreSQL entre les VM. Les fichiers Netplan définissent leurs adresses de laboratoire sur `ens37`. Le [fichier SSH commun](00-pca-hardening.conf) contient les réglages du laboratoire pour l’accès par clé.
- Le [test de droits SQL](../evidence/03-security/role-consultation.png) montre le refus d’une modification des traitements et allergies par le compte de consultation.
- Le processus de sauvegarde a produit un manifeste SHA-256. Le transfert du kit d’urgence vers Windows a également fait l’objet d’un contrôle SHA-256 documenté.

Les valeurs d’environnement, fichiers `.pgpass`, clés, sauvegardes, exports de dossiers et captures sensibles restent dans l’environnement privé de travail. Pour un ajout au dépôt, déposer les copies à examiner hors du dépôt, supprimer les secrets et contrôler les fichiers retenus avant de les ajouter.
