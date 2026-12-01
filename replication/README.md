# Réplication et reprise

Le laboratoire utilisait une réplication physique asynchrone PostgreSQL 16. Un contrôle sur Primary a observé une connexion `streaming`, `async`, `ssl = t` et un retard de rejeu de 0 octet. Voir les [captures](../evidence/02-replication/) et les [requêtes de lecture](../database/observations.sql).

Dans le scénario de consultation dégradée, Standby conserve le rôle de réplica. Une promotion relève d’un scénario distinct et demande de confirmer l’isolement de l’ancien primaire et l’autorisation du responsable. Dans l’essai semi-automatique, la VM nommée Primary jouait le rôle de réplica au moment de la promotion.

Le [fichier principal](postgresql.conf) est identique sur les deux VM. Les dossiers [`primary/`](primary/) et [`standby/`](standby/) contiennent chacun le `pg_hba.conf` et la surcharge `conf.d/99-pca.conf` d’origine.

L’[exemple de connexion](standby/primary-connection.example.conf) reprend les paramètres utiles de Standby lorsque Primary est maître. Les fichiers `postgresql.auto.conf` trouvés comportent des entrées qui datent des changements de rôle. L’exemple isole le sens nominal de réplication et suppose un fichier d’authentification local.
