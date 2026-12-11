#!/usr/bin/env sh
set -eu

timestamp="$(date -u +%Y%m%dT%H%M%SZ)"
backup_dir="${BACKUP_DIR:-./backups}"
mkdir -p "$backup_dir"

if [ -n "${DATABASE_URL:-}" ] && echo "$DATABASE_URL" | grep -q '^postgres'; then
  pg_dump "$DATABASE_URL" | gzip > "$backup_dir/database-$timestamp.sql.gz"
  database_backup="$backup_dir/database-$timestamp.sql.gz"
else
  db_path="${SQLITE_DB_PATH:-./backend/app.db}"
  database_backup="$backup_dir/database-$timestamp.db"
  cp "$db_path" "$database_backup"
fi

video_backup="$backup_dir/videos-$timestamp.tar.gz"
tar -czf "$video_backup" -C backend storage 2>/dev/null || true
printf '%s\n' "$database_backup" "$video_backup"
