#!/bin/bash
# Database backup script
# Usage: ./scripts/backup.sh
# Add to crontab: 0 2 * * * /path/to/db/scripts/backup.sh

set -e

# Configuration
BACKUP_DIR="/backups"
RETENTION_DAYS=7
DB_HOST="${DB_HOST:-mysql}"
DB_PORT="${DB_PORT:-3306}"
DB_NAME="${DB_NAME:-user_db}"
DB_USER="${DB_USER:-parsik_user}"
DB_PASSWORD="${DB_PASSWORD}"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
BACKUP_FILE="${BACKUP_DIR}/${DB_NAME}_${TIMESTAMP}.sql.gz"

# Create backup directory if not exists
mkdir -p "${BACKUP_DIR}"

# Check if password is set
if [ -z "${DB_PASSWORD}" ]; then
    echo "Error: DB_PASSWORD environment variable is not set"
    exit 1
fi

# Create backup
echo "Starting backup of ${DB_NAME}..."
docker exec "${DB_HOST}" mysqldump -u "${DB_USER}" -p"${DB_PASSWORD}" "${DB_NAME}" | gzip > "${BACKUP_FILE}"

# Verify backup
if [ -f "${BACKUP_FILE}" ] && [ -s "${BACKUP_FILE}" ]; then
    BACKUP_SIZE=$(du -h "${BACKUP_FILE}" | cut -f1)
    echo "Backup completed successfully: ${BACKUP_FILE} (${BACKUP_SIZE})"
else
    echo "Error: Backup file is empty or not created"
    exit 1
fi

# Remove old backups
echo "Removing backups older than ${RETENTION_DAYS} days..."
find "${BACKUP_DIR}" -name "${DB_NAME}_*.sql.gz" -mtime +${RETENTION_DAYS} -delete

echo "Done."
