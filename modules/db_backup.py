import datetime
import os
import shutil
import subprocess
import tempfile

try:
    import pyzipper
except ImportError:  # pragma: no cover - optional fallback handled at runtime
    pyzipper = None

import modules.financial_status as fs

TELEGRAM_MAX_DOCUMENT_BYTES = 50 * 1024 * 1024


class DatabaseBackupError(Exception):
    """Raised when generating or packaging a database backup fails."""


def cleanup_backup_dir(temp_dir):
    """Remove temporary backup directory if it exists."""
    if temp_dir:
        shutil.rmtree(temp_dir, ignore_errors=True)


def _quote_ident(name):
    return '"' + str(name).replace('"', '""') + '"'


def _collect_db_metadata(conn):
    with conn.cursor() as cur:
        cur.execute("SELECT current_database(), current_schema(), version()")
        db_name, schema_name, pg_version = cur.fetchone()
        cur.execute(
            """
            SELECT table_name
            FROM information_schema.tables
            WHERE table_schema = %s AND table_type = 'BASE TABLE'
            ORDER BY table_name ASC
            """,
            (schema_name,),
        )
        tables = [row[0] for row in cur.fetchall()]
        table_counts = []
        for table in tables:
            cur.execute(f"SELECT COUNT(*) FROM {_quote_ident(schema_name)}.{_quote_ident(table)}")
            count = cur.fetchone()[0]
            table_counts.append((table, int(count)))

    return {
        "database": db_name,
        "schema": schema_name,
        "pg_version": pg_version,
        "table_counts": table_counts,
    }


def _run_pg_dump(dsn, connect_kwargs, dump_path):
    pg_dump_bin = shutil.which("pg_dump")
    if not pg_dump_bin:
        raise DatabaseBackupError("pg_dump executable was not found in PATH")

    cmd = [
        pg_dump_bin,
        "--dbname",
        dsn,
        "--format=plain",
        "--no-owner",
        "--no-privileges",
        "--clean",
        "--if-exists",
        "--file",
        dump_path,
    ]
    username = connect_kwargs.get("user")
    if username:
        cmd.extend(["--username", username])

    env = os.environ.copy()
    password = connect_kwargs.get("password")
    if password:
        env["PGPASSWORD"] = password

    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=120, env=env)
    except subprocess.TimeoutExpired as exc:
        raise DatabaseBackupError("pg_dump timed out after 120 seconds") from exc
    except OSError as exc:
        raise DatabaseBackupError(f"Failed to execute pg_dump: {exc}") from exc

    if proc.returncode != 0:
        err = (proc.stderr or "").strip() or f"exit code {proc.returncode}"
        raise DatabaseBackupError(f"pg_dump failed: {err}")


def _build_backup_summary(now, dump_filename, metadata):
    lines = [
        "PostgreSQL Database Backup Summary",
        "==================================",
        f"Backup Date & Time : {now.strftime('%Y-%m-%d %H:%M:%S')}",
        f"Database Name      : {metadata['database']}",
        f"Schema Name        : {metadata['schema']}",
        f"PostgreSQL Version : {metadata['pg_version']}",
        "Dump Format        : Plain SQL (pg_dump --format=plain --no-owner --no-privileges --clean --if-exists)",
        f"Dump Filename      : {dump_filename}",
        f"Total Tables       : {len(metadata['table_counts'])}",
        "",
        "Table Record Counts:",
    ]
    if metadata["table_counts"]:
        for table_name, count in metadata["table_counts"]:
            lines.append(f"- {table_name}: {count}")
    else:
        lines.append("- (no base tables found in schema)")
    lines.append("")
    return "\n".join(lines)


def _build_restore_guide(zip_filename, dump_filename, metadata):
    return "\n".join(
        [
            "PostgreSQL Database Restore Guide",
            "=================================",
            f"Source Database : {metadata['database']} (schema: {metadata['schema']})",
            f"Archive File    : {zip_filename}",
            f"Dump File       : {dump_filename}",
            "",
            "Prerequisites:",
            "- PostgreSQL server running and `psql` / `createdb` client tools installed.",
            "",
            "Step 1: Extract the backup archive",
            f"  unzip {zip_filename}",
            "",
            "Step 2: Create a new PostgreSQL database",
            "  createdb -h <host> -p <port> -U <pg_user> <new_database_name>",
            "  (Or in psql: CREATE DATABASE <new_database_name>;)",
            "",
            "Step 3: Restore the dump into the new database",
            f"  psql -h <host> -p <port> -U <pg_user> -d <new_database_name> -v ON_ERROR_STOP=1 -f {dump_filename}",
            "",
            "Step 4: Verify restored tables and row counts",
            "  psql -h <host> -p <port> -U <pg_user> -d <new_database_name> -c \"\\dt\"",
            "  Compare row counts against backup_summary.txt.",
            "",
            "Troubleshooting",
            "---------------",
            f"Error: psql:{dump_filename}: error: invalid command \\restrict",
            "Cause: A PostgreSQL version mismatch where pg_dump (newer version) adds \\restrict",
            "       and \\unrestrict security meta-commands that older psql clients do not recognize.",
            "",
            "Fix (Option 1 - Clean file and restore):",
            rf"  grep -vE '^\\(un)?restrict ' {dump_filename} > backup_clean.sql",
            "  psql -U <username> -d <new_database_name> -f backup_clean.sql",
            "",
            "Fix (Option 2 - One-liner pipe without creating an extra file):",
            rf"  grep -vE '^\\(un)?restrict ' {dump_filename} | psql -U <username> -d <new_database_name>",
            "",
            "Alternative:",
            "  Upgrade the local psql client to match the PostgreSQL version used to create the backup.",
            "",
        ]
    )


def _get_backup_encryption_password():
    """Read and validate FINANCE_API_TOKEN used to encrypt the backup ZIP."""
    password = os.environ.get("FINANCE_API_TOKEN", "").strip()
    if not password:
        raise DatabaseBackupError(
            "FINANCE_API_TOKEN is not configured. Set FINANCE_API_TOKEN in the environment to encrypt DB backups."
        )
    return password


def _create_encrypted_zip(zip_path, files, password):
    """Create a password-protected ZIP archive; never falls back to unencrypted output."""
    if pyzipper is not None:
        with pyzipper.AESZipFile(
            zip_path,
            "w",
            compression=pyzipper.ZIP_DEFLATED,
            encryption=pyzipper.WZ_AES,
        ) as zf:
            zf.setpassword(password.encode("utf-8"))
            for src_path, arcname in files:
                zf.write(src_path, arcname=arcname)
        return

    seven_zip = shutil.which("7z") or shutil.which("7za")
    if seven_zip:
        cmd = [seven_zip, "a", "-tzip", f"-p{password}", "-mem=AES256", zip_path] + [
            src for src, _ in files
        ]
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
        if proc.returncode != 0 or not os.path.exists(zip_path):
            raise DatabaseBackupError("Failed to create encrypted backup ZIP with 7z.")
        return

    zip_bin = shutil.which("zip")
    if zip_bin:
        cmd = [zip_bin, "-j", "-P", password, zip_path] + [src for src, _ in files]
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
        if proc.returncode != 0 or not os.path.exists(zip_path):
            raise DatabaseBackupError("Failed to create encrypted backup ZIP with zip.")
        return

    raise DatabaseBackupError(
        "ZIP encryption requires 'pyzipper' (or '7z'/'zip' in PATH). Install pyzipper and retry."
    )


def create_database_backup_zip(now=None):
    """Create an encrypted timestamped ZIP containing PostgreSQL dump, summary, and restore guide."""
    password = _get_backup_encryption_password()
    now = now or datetime.datetime.now()
    stamp = now.strftime("%Y-%m-%d-%H-%M-%S")
    zip_filename = f"{stamp}.zip"
    dump_filename = f"backup_{stamp}.sql"

    temp_dir = tempfile.mkdtemp(prefix="db_backup_")
    try:
        dsn, connect_kwargs = fs._get_db_config()
        conn = fs._open_connection()
        try:
            metadata = _collect_db_metadata(conn)
        finally:
            conn.close()

        dump_path = os.path.join(temp_dir, dump_filename)
        _run_pg_dump(dsn, connect_kwargs, dump_path)

        summary_path = os.path.join(temp_dir, "backup_summary.txt")
        with open(summary_path, "w", encoding="utf-8") as fh:
            fh.write(_build_backup_summary(now, dump_filename, metadata))

        guide_path = os.path.join(temp_dir, "restore_guide.txt")
        with open(guide_path, "w", encoding="utf-8") as fh:
            fh.write(_build_restore_guide(zip_filename, dump_filename, metadata))

        zip_path = os.path.join(temp_dir, zip_filename)
        _create_encrypted_zip(
            zip_path,
            [
                (dump_path, dump_filename),
                (summary_path, "backup_summary.txt"),
                (guide_path, "restore_guide.txt"),
            ],
            password,
        )

        size_bytes = os.path.getsize(zip_path)
        if size_bytes > TELEGRAM_MAX_DOCUMENT_BYTES:
            size_mb = size_bytes / (1024 * 1024)
            raise DatabaseBackupError(
                f"Backup archive ({size_mb:.2f} MB) exceeds Telegram's 50 MB bot attachment limit"
            )

        return {
            "temp_dir": temp_dir,
            "zip_path": zip_path,
            "zip_name": zip_filename,
            "size_bytes": size_bytes,
            "metadata": metadata,
        }
    except Exception:
        cleanup_backup_dir(temp_dir)
        raise
