# Quickstart Validation Guide: Finance Auth & CSRF Protection

## Prerequisites
- Install `Flask-Login` and `Flask-WTF`:
  ```powershell
  pip install Flask-Login Flask-WTF
  ```
- Generate a password hash:
  ```python
  from werkzeug.security import generate_password_hash
  print(generate_password_hash("your-password"))
  ```
- Set `SECRET_KEY`, `FINANCE_USER`, and `FINANCE_PASS_HASH` in `.env` or environment.

## Verification Steps

1. **Run Unit Tests**:
   ```powershell
   C:\Users\vkson\AppData\Local\Python\pythoncore-3.15-64\python.exe -m unittest tests.test_finance_auth tests.test_finance_status_ui tests.test_financial_status tests.test_prompts tests.test_alerts -v
   ```
2. **Verify Public vs Protected Behavior**:
   - `GET /` returns `200` without login.
   - `GET /finance-status` redirects (`302`) to `/login?next=/finance-status` when logged out.
   - `GET /api/v1/financial-status` and `GET /api/v1/prompts` return `401` JSON when logged out.
   - `POST /api/v1/financial-status` without `X-CSRFToken` returns `400` when logged in.
   - `POST /logout` invalidates session and redirects to `/`.
