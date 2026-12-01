# Compléter les sources SQL du laboratoire

Le [manifeste](inventaire-sources-vm.csv) répertorie les 21 fichiers d’origine récupérés sur les disques de PCA-Primary et PCA-Standby. Les VM étaient arrêtées. La lecture des disques a permis de vérifier les chemins et les empreintes sur les deux invités.

## Éléments à retrouver

| Élément | État et origine attendue |
| --- | --- |
| SQL d’initialisation de `clinic_db` | Rechercher les scripts qui créent les tables `patients`, `medecins`, `rendez_vous`, `traitements` et `allergies`, puis la vue `vue_dossier_urgence`. Le nom et le chemin d’un fichier SQL d’origine ne sont pas confirmés. |
| Création des rôles et droits applicatifs | Rechercher les instructions de création et d’attribution des droits de `clinic_app` et `replicator`. Relever les privilèges et les attributs utiles sans valeurs d’authentification. |
| Jeu de données reproductible | Les exercices historiques utilisaient des entrées fictives. Pour rejouer la démonstration, préparer un petit jeu synthétique explicite avec les relations nécessaires. |

Les modèles HTML figurent directement dans [`app.py`](../app/app.py). Les paquets Ubuntu relevés tiennent lieu de référence des dépendances dans le [dossier application](../app/README.md).

## Extraire un schéma en l’absence du DDL source

Démarrer les VM du laboratoire dans VMware, puis utiliser le profil SSH déjà configuré. Vérifier que le nœud visé est le primaire avant d’interroger `clinic_db`. `pg_is_in_recovery()` doit renvoyer `f`.

```bash
sudo -u postgres psql -X -p 5432 -d postgres -Atc 'SELECT pg_is_in_recovery();'
umask 077
review_dir="$(mktemp -d "$HOME/pca-export-review.XXXXXX")"
sudo -u postgres pg_dump --schema-only --no-owner --no-privileges \
  --no-comments --schema=public --dbname=clinic_db \
  > "$review_dir/clinic_db.schema.sql"
sudo -u postgres psql -X -p 5432 -d clinic_db -c '\dp public.*'
printf '%s\n' "$review_dir"
```

Relire le schéma exporté, y compris les corps de fonctions, les valeurs par défaut et les vues. Les droits utiles peuvent être résumés dans un second fichier. Garder le schéma et ce relevé sans lignes de données, mots de passe, hachages de rôle, chaînes de connexion secrètes ou identifiants personnels. Ajouter le nom de la VM, le chemin d’origine et le mode d’obtention. Identifier le fichier issu de `pg_dump` comme un export de schéma généré.

Depuis Windows, copier uniquement la version relue. Adapter le profil SSH et le chemin au résultat affiché sur Ubuntu.

```powershell
New-Item -ItemType Directory -Path '.\vm-export-review' -Force | Out-Null
scp 'pca-primary:/home/clinic/pca-export-review.ABC123/clinic_db.schema.sql' '.\vm-export-review\'
```

Les clés, fichiers `.pgpass` et d’environnement réels, exports médicaux, sauvegardes et images VMware restent dans le laboratoire. Déposer dans le dossier d’examen les seuls fichiers relus en vue de leur ajout au dépôt.
