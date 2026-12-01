
#!/bin/bash

set -euo pipefail

EXPECTED_HOST="clinic-primary"
OLD_PRIMARY="192.168.100.20"
NEW_PRIMARY="192.168.100.10"

START=$(date +%s)

sql() {
    runuser -u postgres -- psql \
        -X -p 5432 -d clinic_db \
        -v ON_ERROR_STOP=1 -At -c "$1"
}

echo "========================================"
echo "CLINIC PCA - SEMI-AUTOMATED FAILOVER"
echo "Date UTC: $(date -u)"
echo "Server: $(hostname)"
echo "========================================"

# Verification du serveur
if [ "$(hostname)" != "$EXPECTED_HOST" ]; then
    echo "ERROR: Wrong server"
    exit 1
fi

# Verification du role PostgreSQL
if [ "$(sql 'SELECT pg_is_in_recovery();')" != "t" ]; then
    echo "ERROR: Server is not a Standby"
    exit 1
fi

echo "[OK] Standby role confirmed"

# Verification de la transaction de reference
MARKER=$(sql "
SELECT COUNT(*) FROM patients
WHERE nom = 'TestRTOAvantPanne';
")

if [ "$MARKER" != "1" ]; then
    echo "ERROR: Reference transaction missing"
    exit 1
fi

echo "[OK] Reference transaction available"

# Controle reseau supplementaire
STATUS=0

pg_isready -h "$OLD_PRIMARY" -p 5432 -t 3 || STATUS=$?

if [ "$STATUS" -ne 2 ]; then
    echo "ERROR: Old Primary responds or check is invalid"
    exit 1
fi

echo "[OK] No PostgreSQL response from old Primary"

# Confirmation humaine obligatoire
echo "WARNING: Check VMware before promotion."
echo "Old Primary must be completely powered off."

read -r -p "Type PRIMARY_OFF to confirm: " CONFIRM

if [ "$CONFIRM" != "PRIMARY_OFF" ]; then
    echo "FAILOVER CANCELLED"
    exit 1
fi

echo "[OK] Shutdown confirmed by operator"

# Promotion PostgreSQL
echo "[INFO] Promoting Standby..."

RESULT=$(sql "SELECT pg_promote(true, 60);")

if [ "$RESULT" != "t" ]; then
    echo "ERROR: Promotion not confirmed"
    exit 1
fi

# Verification du nouveau role
if [ "$(sql 'SELECT pg_is_in_recovery();')" != "f" ]; then
    echo "ERROR: Promotion verification failed"
    exit 1
fi

echo "[OK] PostgreSQL promoted to PRIMARY"

# Verification des patients recuperes
BEFORE=$(sql "SELECT COUNT(*) FROM patients;")

echo "[INFO] Recovered patients: $BEFORE"

if [ "$BEFORE" != "10" ]; then
    echo "ERROR: Unexpected patient count"
    exit 1
fi

# Test d'ecriture
sql "
INSERT INTO patients (nom, prenom, date_naissance)
VALUES ('TestRTOApresPanne', 'Patient11', '2000-01-15')
RETURNING id;
"

echo "[OK] Database write successful"

# Verification du nombre final
AFTER=$(sql "SELECT COUNT(*) FROM patients;")

if [ "$AFTER" != "11" ]; then
    echo "ERROR: Unexpected final patient count"
    exit 1
fi

# Verification du service web
if ! systemctl is-active --quiet clinic-app; then
    systemctl start clinic-app
fi

HEALTH=$(curl -fsS --max-time 5 \
    "http://$NEW_PRIMARY:8000/health")

if [ "$HEALTH" != "OK" ]; then
    echo "ERROR: Application unavailable"
    exit 1
fi

echo "[OK] Web application operational"

END=$(date +%s)
DURATION=$((END - START))

echo "========================================"
echo "FAILOVER COMPLETED SUCCESSFULLY"
echo "New Primary: $NEW_PRIMARY"
echo "Recovered patients: $BEFORE"
echo "Final patients: $AFTER"
echo "Script elapsed time: $DURATION seconds"
echo "Date UTC: $(date -u)"
echo "========================================"
