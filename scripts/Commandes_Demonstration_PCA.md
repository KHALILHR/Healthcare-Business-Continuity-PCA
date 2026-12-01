# Démonstration de la continuité

Adaptation de la fiche originale `Commandes_Demonstration_PCA.txt`. Les noms de serveur ci-dessous doivent correspondre aux VM du laboratoire. Voir [L2](../docs/deliverables/L2_PCA_procedures_P2.2.pdf) pour les critères d’activation, la coordination et la procédure complète.

## Préparer la démonstration

Depuis Windows, définir les noms résolus sur le réseau privé des VM, puis vérifier les deux applications et ouvrir la copie locale du kit. Utiliser le chemin local prévu pour l’exercice.

```powershell
$primary = 'clinic-primary'
$standby = 'clinic-standby'
$kit = 'C:\PCA-Hors-SI\kit-urgence.pdf'
curl.exe -f --max-time 5 "http://${primary}:8000/health"
curl.exe -f --max-time 5 "http://${standby}:8000/health"
Test-Path -LiteralPath $kit
Invoke-Item -LiteralPath $kit
```

Vérifier sur chaque VM le rôle PostgreSQL et les services. Sur Primary, contrôler `clinic-app` et `clinic-backup.timer`. Sur Standby, contrôler `clinic-app` et `clinic-emergency-export.timer`. Les [requêtes SQL](../database/observations.sql) décrivent les contrôles de rôle, de réplication et de disponibilité de la vue.

```bash
hostname
sudo pg_lsclusters
sudo -u postgres psql -p 5432 -c 'SELECT pg_is_in_recovery();'
systemctl is-active clinic-app.service
```

## Simuler la perte de Primary

Dans VMware, vérifier l’identité de Primary et le maintien de Standby avant d’arrêter la VM principale dans le cadre de l’exercice. Depuis Windows, vérifier que `/health` échoue sur Primary et répond sur Standby. Ouvrir la route `/urgence` de Standby dans le navigateur et vérifier le bandeau de lecture seule. Sur Standby, le contrôle `pg_is_in_recovery()` renvoie `true` et `SHOW transaction_read_only` renvoie `on`. L’exercice de consultation conserve Standby en récupération.

## Consulter hors SI

Poursuivre seulement après avoir vérifié l’ouverture de la copie locale. Après l’arrêt du réplica dans l’exercice, contrôler l’indisponibilité des deux services HTTP. Ouvrir le kit local, vérifier son horodatage et utiliser les [fiches imprimables](../docs/deliverables/L3_Outils_operationnels_P2.2.pdf) pour la traçabilité des nouveaux actes.

## Revenir au mode normal

Pour cet exercice sans promotion, démarrer Primary puis Standby. Confirmer les rôles, le fonctionnement des services et des timers attendus et la reprise du flux de réplication. Vérifier à nouveau les deux points `/health`. La réintégration après promotion suit la procédure distincte du L2.

Les temps historiques et leur périmètre figurent dans le [registre des essais](../tests/README.md).
