-- Consultations en lecture seule, adaptées de la fiche de démonstration P2.2.
-- Exemple reconstitué. Exécuter avec un compte autorisé sur clinic_db.

-- Sur chaque nœud, identifier le rôle PostgreSQL et le mode de transaction.
SELECT pg_is_in_recovery() AS en_recuperation;
SHOW transaction_read_only;

-- Sur le primaire, contrôler l’état du flux, TLS et le retard de rejeu observé.
SELECT r.application_name,
       r.state,
       r.sync_state,
       s.ssl,
       pg_wal_lsn_diff(pg_current_wal_lsn(), r.replay_lsn) AS lag_bytes
FROM pg_stat_replication AS r
JOIN pg_stat_ssl AS s ON s.pid = r.pid;

-- Sur chaque nœud, vérifier le volume de la vue sans extraire de dossier.
SELECT COUNT(*) AS dossiers_disponibles
FROM vue_dossier_urgence;
