
#!/bin/bash

set -euo pipefail
umask 027

BACKUP_DIR="/var/backups/clinic"
TIMESTAMP=$(date -u +%Y%m%d_%H%M%S)
FINAL_DIR="$BACKUP_DIR/clinic_$TIMESTAMP"

export PGPORT=5432
export PGHOST=/var/run/postgresql

# Verification du role PostgreSQL
RECOVERY=$(psql -X -At -d postgres \
    -c "SELECT pg_is_in_recovery();")

if [ "$RECOVERY" != "f" ]; then
    echo "ERROR: Backup requires an active Primary"
    exit 1
fi

TEMP_DIR=$(mktemp -d "$BACKUP_DIR/.tmp_XXXXXX")

trap 'rm -rf -- "$TEMP_DIR"' EXIT

echo "========================================"
echo "CLINIC PCA - BACKUP START"
echo "Server: $(hostname)"
echo "Role: PRIMARY"
echo "Date UTC: $(date -u)"
echo "========================================"

# Sauvegarde de la base
pg_dump -d clinic_db -F c \
    -f "$TEMP_DIR/clinic.dump"

# Sauvegarde des roles
pg_dumpall --globals-only --no-role-passwords \
    -f "$TEMP_DIR/globals.sql"

# Verification du catalogue
pg_restore --list "$TEMP_DIR/clinic.dump" > /dev/null

cd "$TEMP_DIR"

# Verification SHA-256
sha256sum clinic.dump globals.sql > SHA256SUMS
sha256sum -c SHA256SUMS

# Permissions et ACL
chmod 640 clinic.dump globals.sql SHA256SUMS

setfacl -m u:clinicstand:r-- \
    clinic.dump globals.sql SHA256SUMS

setfacl -m u:clinicstand:r-x "$TEMP_DIR"

# Publication de la sauvegarde
cd "$BACKUP_DIR"
mv -T "$TEMP_DIR" "$FINAL_DIR"

trap - EXIT

# Retention de 7 jours
find "$BACKUP_DIR" \
    -mindepth 1 -maxdepth 1 \
    -type d -name 'clinic_*' \
    -mmin +10080 \
    -exec rm -rf -- {} +

echo "Backup completed successfully"
echo "Location: $FINAL_DIR"

du -sh "$FINAL_DIR"
