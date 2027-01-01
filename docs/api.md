# API & Configuration Reference

Phone Dashboard serves a static frontend and RESTful JSON APIs on port `8080` (`0.0.0.0:8080` by default).

## HTTP Endpoints

### Dashboard UI

| Method | Path | Description | Source |
| --- | --- | --- | --- |
| `GET` | `/` | Serves `static/index.html` (Public — Login Required: No) | `app.py` |
| `GET` | `/finance-status` | Serves the Finance Status SPA (Protected — Login Required: Yes; redirects to `/login`) | `modules/finance_status_ui.py` |
| `GET`, `POST` | `/login` | Renders and processes the Finance Status Tracker login form (CSRF-protected) | `modules/auth.py` |
| `POST` | `/logout` | Invalidates the active session and redirects to `/` (CSRF-protected) | `modules/auth.py` |

### Complete `/api/v1/` API Inventory

All backend APIs are standardized under `/api/v1/`.

| Method | Path | Access Tier | Description & Usage Locations | Source |
| --- | --- | --- | --- | --- |
| `GET` | `/api/v1/system` | **Public** | Returns `ram`, `storage`, `battery`, `cpu`, and `device` (`phone_ip`). Used by Patoli MotoHub **Summary Strip**, **System Overview** tab auto-refresh polling. | `modules/system_info.py` |
| `GET` | `/api/v1/wifi` | **Public** | Returns Wi-Fi connection status and ARP neighbor devices. Used by Patoli MotoHub **Wi-Fi Dashboard** tab. | `modules/wifi.py` |
| `GET` | `/api/v1/torrents` | **Public** | Lists active/queued Transmission torrents. Used by Patoli MotoHub **Torrent Status** tab. | `modules/torrents.py` |
| `GET` | `/api/v1/torrents/<int:torrent_id>/files` | **Public** | Lists completed wanted files for `torrent_id`. Used by Patoli MotoHub **Torrent Status** tab file drawer. | `modules/torrents.py` |
| `GET` | `/api/v1/torrents/<int:torrent_id>/files/<int:file_index>` | **Public** | Downloads completed torrent file as attachment. Used by Patoli MotoHub **Torrent Status** download links. | `modules/torrents.py` |
| `GET` | `/api/v1/telegram/status` | **Public** | Returns `{"running": true/false, "enabled": true/false}`. Used by monitoring scripts & tests. | `modules/telegram_bot.py` |
| `GET` | `/api/v1/alerts` | **Public** *(optional API key/OAuth if configured)* | Paginated/sorted alerts list. Used by Patoli MotoHub **Summary Strip** (`total_count`) and **Triggered Alerts** tab. | `modules/alerts.py` |
| `POST` | `/api/v1/alerts` | **Public** *(optional API key/OAuth if configured)* | Persists an alert (`INFO`, `WARN`, `ERROR`). Used by `battery_monitor.py`, `system_monitor.py`, and external scripts. | `modules/alerts.py` |
| `DELETE` | `/api/v1/alerts/<int:alert_id>` | **Public** *(optional API key/OAuth if configured)* | Deletes a single alert (`404` if missing). Used by **Triggered Alerts** row Delete button. | `modules/alerts.py` |
| `DELETE` | `/api/v1/alerts` | **Public** *(optional API key/OAuth if configured)* | Clears all alerts. Used by **Triggered Alerts** Clear All button. | `modules/alerts.py` |
| `POST` | `/api/v1/financial-status` | **Secured** (`@finance_auth_required`: Session+CSRF or Bearer `FINANCE_API_TOKEN`) | Atomically creates monthly financial snapshots. Used by **Finance Summary Updater** tab & Postman/scripts. | `modules/financial_status.py` |
| `GET` | `/api/v1/financial-status` | **Secured** (`@finance_auth_required`) | Lists monthly snapshots with optional filters. Used by Finance **Summary** & **Updater** tabs & Postman/scripts. | `modules/financial_status.py` |
| `GET` | `/api/v1/financial-status/<int:record_id>` | **Secured** (`@finance_auth_required`) | Retrieves a single snapshot by ID. Used by Postman/scripts. | `modules/financial_status.py` |
| `PUT` | `/api/v1/financial-status/<int:record_id>` | **Secured** (`@finance_auth_required`) | Updates a snapshot by ID. Used by **Finance Summary Updater** inline Edit & Postman/scripts. | `modules/financial_status.py` |
| `DELETE` | `/api/v1/financial-status/<int:record_id>` | **Secured** (`@finance_auth_required`) | Deletes a snapshot by ID. Used by **Finance Summary Updater** Delete & Postman/scripts. | `modules/financial_status.py` |
| `GET` | `/api/v1/financial-status/lookups` | **Secured** (`@finance_auth_required`) | Lists seeded `typeOfFund` and active `assetClassType`. Used by **Finance Summary Updater** & **Config Mapping**. | `modules/financial_status.py` |
| `GET` | `/api/v1/financial-status/mappings` | **Secured** (`@finance_auth_required`) | Lists allowed `(typeOfFund, assetClassType)` mappings. Used by **Finance Summary Updater** & **Config Mapping**. | `modules/financial_status.py` |
| `POST` | `/api/v1/financial-status/mappings` | **Secured** (`@finance_auth_required`) | Creates new `assetClassType` mappings. Used by **Config Mapping** Add form & Postman/scripts. | `modules/financial_status.py` |
| `PATCH` | `/api/v1/financial-status/asset-classes/<int:asset_id>/status` | **Secured** (`@finance_auth_required`) | Soft-deletes or re-activates an `assetClassType`. Used by **Config Mapping** toggle buttons. | `modules/financial_status.py` |
| `GET` | `/api/v1/prompts` | **Secured** (`@finance_auth_required`) | Lists saved reusable prompts. Used by Finance **Prompts** tab & Postman/scripts. | `modules/prompts.py` |
| `POST` | `/api/v1/prompts` | **Secured** (`@finance_auth_required`) | Creates a new reusable prompt. Used by Finance **Prompts** tab & Postman/scripts. | `modules/prompts.py` |
| `PUT` / `PATCH` | `/api/v1/prompts/<int:prompt_id>` | **Secured** (`@finance_auth_required`) | Updates an existing prompt. Used by Finance **Prompts** tab & Postman/scripts. | `modules/prompts.py` |
| `DELETE` | `/api/v1/prompts/<int:prompt_id>` | **Secured** (`@finance_auth_required`) | Deletes a prompt by ID. Used by Finance **Prompts** tab & Postman/scripts. | `modules/prompts.py` |
| `GET` | `/api/v1/gold-purchase/scheme` | **Secured** (`@finance_auth_required`) | Retrieves the Gold Purchase Scheme Summary (`schemeId`, `storeLocation`, `schemeCode`, `startDate`). Used by **Gold Purchase** tab & Postman/scripts. | `modules/gold_purchase.py` |
| `PUT` | `/api/v1/gold-purchase/scheme` | **Secured** (`@finance_auth_required`) | Upserts the Gold Purchase Scheme Summary. Used by **Gold Purchase** Scheme Summary inline Save & Postman/scripts. | `modules/gold_purchase.py` |
| `GET` | `/api/v1/gold-purchase/entries` | **Secured** (`@finance_auth_required`) | Lists all Gold Purchase entries and totals. Used by **Gold Purchase** tab & Postman/scripts. | `modules/gold_purchase.py` |
| `POST` | `/api/v1/gold-purchase/entries` | **Secured** (`@finance_auth_required`) | Creates a Gold Purchase entry (authoritatively computes `weightGrams = round(purchaseAmount / goldRate, 4)` on the server). Used by **Gold Purchase** Add modal & Postman/scripts. | `modules/gold_purchase.py` |
| `PUT` | `/api/v1/gold-purchase/entries/<int:entry_id>` | **Secured** (`@finance_auth_required`) | Updates a Gold Purchase entry by ID and recalculates `weightGrams` on the server. Used by **Gold Purchase** inline Edit & Postman/scripts. | `modules/gold_purchase.py` |
| `DELETE` | `/api/v1/gold-purchase/entries/<int:entry_id>` | **Secured** (`@finance_auth_required`) | Deletes a Gold Purchase entry by ID. Used by **Gold Purchase** row Delete & Postman/scripts. | `modules/gold_purchase.py` |
| `GET` | `/api/v1/finance/vehicle-loan` | **Secured** (`@finance_auth_required`) | Retrieves the Vehicle Loan Summary details (decrypting sensitive fields). Used by **Vehicle Loan** tab & Postman/scripts. | `modules/vehicle_loan.py` |
| `PUT` / `POST` | `/api/v1/finance/vehicle-loan` | **Secured** (`@finance_auth_required`) | Creates or updates the Vehicle Loan Summary details (encrypting sensitive fields at rest; no DELETE endpoint). Used by **Vehicle Loan** Edit modal & Postman/scripts. | `modules/vehicle_loan.py` |
| `GET` | `/api/v1/finance/vehicle-loan/payments` | **Secured** (`@finance_auth_required`) | Lists all Vehicle Loan Payment History entries ordered by `paymentDate` ascending (decrypting sensitive fields). Used by **Vehicle Loan** tab & Postman/scripts. | `modules/vehicle_loan.py` |
| `POST` | `/api/v1/finance/vehicle-loan/payments` | **Secured** (`@finance_auth_required`) | Creates a Vehicle Loan Payment History entry (encrypting `emiAmount`, `interestPayment`, `principalPayment`, and `notes` at rest). Used by **Add Loan Payment Details** modal & Postman/scripts. | `modules/vehicle_loan.py` |
| `PUT` | `/api/v1/finance/vehicle-loan/payments/<int:payment_id>` | **Secured** (`@finance_auth_required`) | Updates a Vehicle Loan Payment History entry by ID (encrypting sensitive fields at rest). Used by **Loan Payment History** row Edit modal & Postman/scripts. | `modules/vehicle_loan.py` |
| `DELETE` | `/api/v1/finance/vehicle-loan/payments/<int:payment_id>` | **Secured** (`@finance_auth_required`) | Deletes a Vehicle Loan Payment History entry by ID. Used by **Loan Payment History** row Delete & Postman/scripts. | `modules/vehicle_loan.py` |
| `GET` | `/api/v1/finance/budget-planner` | **Secured** (`@finance_auth_required`) | Lists Budget Planner items for `period=YYYY-MM` (decrypting sensitive fields). Used by **Budget Planner** tab & Postman/scripts. | `modules/budget_planner.py` |
| `POST` | `/api/v1/finance/budget-planner` | **Secured** (`@finance_auth_required`) | Creates a Budget Planner line item (encrypting `category`, `totalAmount`, `paidAmount`, `pendingAmount`, `paymentType`, and `spendType` at rest). Used by **Budget Planner** Add modal & Postman/scripts. | `modules/budget_planner.py` |
| `PUT` | `/api/v1/finance/budget-planner/<int:item_id>` | **Secured** (`@finance_auth_required`) | Updates a Budget Planner line item by ID (encrypting sensitive fields at rest). Used by **Budget Planner** row Edit modal & Postman/scripts. | `modules/budget_planner.py` |
| `DELETE` | `/api/v1/finance/budget-planner/<int:item_id>` | **Secured** (`@finance_auth_required`) | Deletes a Budget Planner line item by ID. Used by **Budget Planner** row Delete & Postman/scripts. | `modules/budget_planner.py` |
| `POST` | `/api/v1/finance/budget-planner/clone` | **Secured** (`@finance_auth_required`) | Clones missing Budget Planner items from `sourcePeriod` into the next month (keeping `Total` when `isDefault=true`, setting `Total=0` when `isDefault=false`, `Paid=0`, skipping case-insensitive category duplicates). Used by **Clone Budget** button & Postman/scripts. | `modules/budget_planner.py` |

---

## Environment Variables

All four Telegram variables below are required at startup **only when `TELGRAM_BOT_ENABLE` is enabled** (default `true`). When `TELGRAM_BOT_ENABLE=false`, Telegram variables are not required.

| Variable | Required | Description | Example |
| --- | --- | --- | --- |
| `TELGRAM_BOT_ENABLE` | No (default `true`) | Enables (`true`) or disables (`false`, `0`, `no`, `off`) the Telegram bot listener. | `false` |
| `BOT_TOKEN` | When bot enabled | Telegram Bot API token from `@BotFather`. | `123456:ABC-DEF...` |
| `ALLOWED_USER_ID` | When bot enabled | Numeric Telegram user ID authorized to interact with the bot. | `123456789` |
| `DOWNLOAD_DIR` | When bot enabled | Directory where Telegram-triggered torrent downloads are saved. | `/data/data/com.termux/files/home/downloads` |
| `TRANSMISSION_REMOTE` | When bot enabled | Path or command name for `transmission-remote` used by the Telegram bot. | `/data/data/com.termux/files/usr/bin/transmission-remote` |
| `SPRING_DATASOURCE_SAVIGS_URL` | For Financial Status | PostgreSQL connection URL (supports `postgresql://` or `jdbc:postgresql://`; `DATABASE_URL` also supported as fallback). | `jdbc:postgresql://localhost:5432/phone_dashboard` |
| `SPRING_DATASOURCE_USERNAME` | For Financial Status | PostgreSQL username (optional if embedded in DSN). | `postgres` |
| `SPRING_DATASOURCE_PASSWORD` | For Financial Status | PostgreSQL password (optional if embedded in DSN). | *(secret)* |
| `FINANCE_USER` | For Finance Auth | Authorized username for `/login` and Finance Status Tracker routes. | `admin` |
| `FINANCE_PASS_HASH` | For Finance Auth | Werkzeug password hash (`generate_password_hash`) verified via `check_password_hash`. | `pbkdf2:sha256:...` |
| `FINANCE_API_TOKEN` | For Finance API Bearer Auth | Optional Bearer token for direct Postman/`curl`/script access to Finance APIs (`Authorization: Bearer <token>`). | *(secret)* |
| `SECRET_KEY` | For Finance Auth | Flask session signing secret (loaded from `.env` or environment). | *(secret)* |

> **Note**: `modules/torrents.py` uses the constant `/data/data/com.termux/files/usr/bin/transmission-remote` for web API torrent queries.

---

## Security & Credential Handling

- **Never commit secrets**: Do not hardcode `BOT_TOKEN` or `ALLOWED_USER_ID` in source files or commit `.env*` files to version control.
- **Network exposure**: Because `app.py` binds to `0.0.0.0:8080` without web-level authentication, run the server only on trusted local/private networks and avoid port-forwarding it to the public internet.

---

## Alerts API (`modules/alerts.py`)

Protected by Google OAuth session or `X-API-Key` header (when `API_KEY` / `ALLOWED_USER_EMAIL` / `GOOGLE_CLIENT_ID` is configured):

- `GET /api/v1/alerts?page=1&page_size=10&sort_by=created_at&sort_order=desc` — Returns `{ "alerts": [...], "total_count", "page", "page_size", "total_pages" }`.
- `POST /api/v1/alerts` — Creates an alert (`alert_type`: `INFO` | `WARN` | `ERROR`, non-empty `alert_message`).
- `DELETE /api/v1/alerts/<id>` — Deletes a single alert (`404` if not found).
- `DELETE /api/v1/alerts` — Clears all alerts.
