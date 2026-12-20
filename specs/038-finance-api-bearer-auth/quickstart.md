# Quickstart Validation Guide: Finance API Bearer Auth

1. **Configure `.env`**:
   Copy `.env.example` to `.env` and set `FINANCE_API_TOKEN`, `FINANCE_USER`, `FINANCE_PASS_HASH`, and `SECRET_KEY`.
2. **Run Unit Tests**:
   ```powershell
   C:\Users\vkson\AppData\Local\Python\pythoncore-3.15-64\python.exe -m unittest tests.test_finance_auth tests.test_prompts tests.test_alerts tests.test_system_info -v
   ```
3. **Postman / curl Example**:
   ```bash
   curl -H "Authorization: Bearer $FINANCE_API_TOKEN" http://localhost:8080/api/v1/financial-status
   ```
