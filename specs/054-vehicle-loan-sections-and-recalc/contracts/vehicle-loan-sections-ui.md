# UI Contract: Loan Summary Subsections

- **Section 1**: `#vehicle-loan-stored-section` containing `.gold-scheme-header` ("Stored Loan Details" + `#vehicle-loan-edit-btn`) and `#vehicle-loan-grid` (10 fields).
- **Divider**: `<hr class="loan-summary-divider" />` (`border: 0; border-top: 1px solid var(--border); margin: 18px 0;`).
- **Section 2**: `#vehicle-loan-calculated-section` ("Calculated Payment Breakdown") containing `#vehicle-loan-completed-grid` and `#vehicle-loan-pending-grid` with zero edit/delete buttons.
