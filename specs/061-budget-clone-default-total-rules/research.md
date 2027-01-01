# Research: Clone Budget Default-Based Total Rules

- **Decision**: Compute `total_amt = round(float(item["totalAmount"]), 2) if item["isDefault"] else 0.0`, `paid_amt = 0.0`, and `pending_amt = total_amt` in `modules/budget_planner.py::clone_budget_items()`.
- **Rationale**: Keeps authoritative business logic on the server while preserving Fernet encryption at rest.
