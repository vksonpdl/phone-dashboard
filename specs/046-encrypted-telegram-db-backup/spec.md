# Feature Specification: Encrypted Telegram DB Backup Archive

**Feature Branch**: `046-encrypted-telegram-db-backup`

**Created**: 2026-12-20

**Status**: Draft

**Access-Control Classification**: `Login Required: No` (Public Patoli MotoHub Telegram Actions documentation tab only; no new web dashboard or financial UI added; Telegram bot DB Backup remains restricted to `ALLOWED_USER_ID` when `TELGRAM_BOT_ENABLE` is enabled)

**Input**: User description: "Enhance the Telegram DB Backup command in the Patoli MotoHub application so the generated backup ZIP archive is encrypted using the FINANCE_API_TOKEN environment variable before being sent over Telegram."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Password-Protected Backup ZIP Creation & Telegram Delivery (Priority: P1)

As the Patoli MotoHub owner triggering the Telegram DB Backup command, I want the generated database backup ZIP archive to be encrypted with the `FINANCE_API_TOKEN` environment variable before being sent to Telegram, so that sensitive database dumps are never transmitted in plaintext.

**Why this priority**: Protects sensitive financial and operational database backups in transit and in Telegram chat history.

**Independent Test**: Set `FINANCE_API_TOKEN`, trigger the Telegram DB Backup flow, verify the sent `.zip` archive cannot be extracted without `FINANCE_API_TOKEN`, verify extracting with `FINANCE_API_TOKEN` restores the intact SQL dump cleanly, and verify the Telegram caption/message states the archive is encrypted with `FINANCE_API_TOKEN` without exposing the token value.

**Acceptance Scenarios**:

1. **Given** `FINANCE_API_TOKEN` is configured to a non-empty value, **When** the Telegram DB Backup command runs, **Then** the backup ZIP archive is encrypted using `FINANCE_API_TOKEN` as its password and cannot be extracted without that exact password.
2. **Given** the encrypted backup `.zip` file is downloaded from Telegram, **When** extracted using the exact `FINANCE_API_TOKEN` value, **Then** the intact database dump file is restored cleanly.
3. **Given** the encrypted backup `.zip` is sent over Telegram, **When** inspecting the Telegram caption, confirmation text, and application logs, **Then** the caption notes encryption with `FINANCE_API_TOKEN` (without exposing the secret value) and zero plaintext token values appear in logs or Telegram messages.

---

### User Story 2 - Fail-Safe Abort When `FINANCE_API_TOKEN` Is Missing (Priority: P1)

As the Patoli MotoHub owner, I want the Telegram DB Backup command to abort safely before packaging or sending anything if `FINANCE_API_TOKEN` is unset or empty, notifying me clearly in Telegram without ever sending an unencrypted backup ZIP.

**Why this priority**: Prevents accidental unencrypted backup transmission when configuration is incomplete.

**Independent Test**: Unset or set `FINANCE_API_TOKEN` to empty/whitespace, trigger the Telegram DB Backup command, and confirm no ZIP archive is created or sent and a clear Telegram error message explains that `FINANCE_API_TOKEN` is not configured.

**Acceptance Scenarios**:

1. **Given** `FINANCE_API_TOKEN` is unset, empty, or whitespace-only, **When** the DB Backup command is triggered, **Then** the command aborts before creating or sending any ZIP archive and replies in Telegram that `FINANCE_API_TOKEN` is not configured.

---

### User Story 3 - Reliable Cleanup & Documentation Synchronization (Priority: P2)

As the Patoli MotoHub maintainer running on Termux/Android or Windows, I want all temporary unencrypted dump files and temporary encrypted ZIP archives to be securely deleted in a `try...finally` block after upload succeeds or fails, any new dependency documented, and the Telegram Actions tab updated.

**Why this priority**: Prevents leftover unencrypted SQL dumps on disk and keeps documentation synchronized per Constitution Principles VI and X.

**Independent Test**: Run the DB Backup flow under both success and simulated upload failure, verify temporary dump and ZIP files are deleted from disk, verify `requirements.txt` documents any added encryption library, and verify the Telegram Actions tab in `static/index.html` reflects encrypted DB Backup behavior.

**Acceptance Scenarios**:

1. **Given** a DB Backup execution succeeds or fails during upload, **When** execution finishes, **Then** both the temporary unencrypted dump file and temporary encrypted ZIP file are removed from disk.
2. **Given** the DB Backup command behavior is updated, **When** reviewing `static/index.html` (Telegram Actions tab) and project docs, **Then** they accurately document the encrypted backup and `FINANCE_API_TOKEN` requirement.

### Edge Cases

- What happens if `FINANCE_API_TOKEN` has leading/trailing whitespace in `.env`? Reading `os.environ.get("FINANCE_API_TOKEN", "").strip()` trims whitespace; if empty after `.strip()`, abort safely.
- What happens if Telegram upload raises an exception after creating the encrypted ZIP? The `try...finally` cleanup block still deletes both the temporary dump file and the temporary encrypted ZIP.
- What happens if the encryption tool/library fails? The backup aborts safely, cleans up temporary files, and notifies the user without sending an unencrypted archive.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The DB Backup handler MUST read `os.environ.get("FINANCE_API_TOKEN", "").strip()` at backup execution time and MUST never hardcode or log the token value.
- **FR-002**: If `FINANCE_API_TOKEN` is empty after trimming, the DB Backup command MUST abort before creating or sending any archive and send a clear Telegram message stating that `FINANCE_API_TOKEN` is not configured.
- **FR-003**: When `FINANCE_API_TOKEN` is present, the DB Backup process MUST create an encrypted `.zip` archive using `FINANCE_API_TOKEN` as the password (supporting extraction with `FINANCE_API_TOKEN` and failing extraction without it) and MUST document any added Python dependency in `requirements.txt`.
- **FR-004**: The Telegram document upload MUST send the encrypted `.zip` archive with a caption/confirmation stating that the archive is encrypted with `FINANCE_API_TOKEN`, without exposing the token value in Telegram messages or application logs.
- **FR-005**: All temporary unencrypted database dump files and temporary encrypted ZIP files MUST be deleted in a `try...finally` block immediately after Telegram delivery succeeds or fails.
- **FR-006**: The **Telegram Actions** tab in `static/index.html` (per Constitution Principle X) and relevant documentation MUST be updated to reflect encrypted DB Backup behavior.

### Key Entities *(include if feature involves data)*

- **Encrypted Backup Archive**: Temporary password-protected `.zip` file containing the PostgreSQL database dump, encrypted with `FINANCE_API_TOKEN` and deleted immediately after Telegram upload.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 100% of DB Backup archives sent over Telegram require `FINANCE_API_TOKEN` for extraction and restore the intact dump when extracted with `FINANCE_API_TOKEN`.
- **SC-002**: 100% of DB Backup attempts with missing/empty `FINANCE_API_TOKEN` abort safely without sending any archive.
- **SC-003**: Zero plaintext `FINANCE_API_TOKEN` values appear in logs or Telegram messages, and zero temporary dump/ZIP files remain on disk after backup completion or failure.
- **SC-004**: The **Telegram Actions** tab in `static/index.html` and `requirements.txt` are synchronized with the implementation.

## Assumptions

- Using a pure-Python AES-capable ZIP library (such as `pyzipper`) or verified system utility ensures cross-platform reliability across Termux/Android and Windows without relying on Python's built-in `zipfile` (which cannot create encrypted ZIPs).
- Telegram DB Backup remains gated by `TELGRAM_BOT_ENABLE` and `ALLOWED_USER_ID` per Constitution Principle VII.
