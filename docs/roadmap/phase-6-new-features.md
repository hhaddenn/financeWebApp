# PHASE 6 — New Features

**Status: FUTURE — BACKLOG**

## Objective

Extend the FinanceWebApp with meaningful new functionality after improving its architecture and maintainability.

The following are agreed feature areas for future discussion, not finalized specifications.

## #27 — Budgets and Spending Limits

**Status: Planned**

Potential requirements:

- [ ] Allow users to create budgets.
- [ ] Set monthly spending limits.
- [ ] Set budgets by financial category.
- [ ] Compare actual expenses against budget targets.
- [ ] Show budget usage and remaining amounts.
- [ ] Provide relevant warnings when approaching limits.
- [ ] Integrate budgets with existing transaction data.
- [ ] Define behavior for changing or deleting categories.
- [ ] Add automated calculations and API tests.
- [ ] Support Portuguese and English.

**Design decisions still required:** budget periods, category relationships, alerts, and reporting behavior.

## #28 — Monthly Financial Reports

**Status: Planned**

Potential requirements:

- [ ] Generate monthly financial summaries.
- [ ] Report income and expenses.
- [ ] Summarize spending by category.
- [ ] Compare current and previous periods.
- [ ] Show relevant trends.
- [ ] Consider integrating budget information.
- [ ] Allow users to configure optional notifications in Settings.
- [ ] Evaluate background report generation using Celery.
- [ ] Support Portuguese and English.
- [ ] Add tests for financial calculations.

**Design decisions still required:** report format, delivery, scheduling, and notification preferences.

## #29 — CSV / Excel Import and Export

**Status: Planned**

Potential requirements:

### Export

- [ ] Export transactions to CSV.
- [ ] Export transactions to Excel/XLSX.
- [ ] Respect relevant filters and user permissions.
- [ ] Preserve appropriate monetary values and date formats.

### Import

- [ ] Accept supported CSV files.
- [ ] Accept supported Excel files.
- [ ] Validate uploaded data.
- [ ] Support appropriate column mapping.
- [ ] Normalize dates, monetary values, and categories.
- [ ] Detect or prevent duplicate transactions.
- [ ] Show clear validation errors.
- [ ] Provide an import preview or confirmation where useful.
- [ ] Preserve transaction integrity if an import fails.
- [ ] Add automated tests and security validation.

**Design decisions still required:** supported formats, bank statement mappings, duplicate handling, and import UX.

## #30 — Vehicle Expense Management

**Status: Planned**

Potential requirements:

- [ ] Register one or more vehicles.
- [ ] Record fuel expenses.
- [ ] Record maintenance expenses.
- [ ] Record insurance and tax expenses.
- [ ] Track mileage.
- [ ] Calculate fuel cost per kilometre.
- [ ] Calculate total cost per kilometre.
- [ ] Display vehicle expense history.
- [ ] Show statistics and trends.
- [ ] Link relevant expenses to existing financial transactions.
- [ ] Avoid counting the same expense twice.
- [ ] Support Portuguese and English.

### Important pending decision

Decide whether to implement:

**Option A:** A simple vehicle-cost calculator.

**Option B:** A complete vehicle management module with historical records, expenses, fuel, and maintenance.

The architecture and data model depend on this decision.

## Phase 6 Completion Criteria

These will be defined separately for each approved feature.

Each feature should have:

- Agreed functional requirements.
- A reviewed data model.
- API and frontend design.
- Input validation and authorization.
- Automated tests.
- Portuguese and English support.
- Documentation where relevant.
- Successful CI and PR integration.
- Production validation when appropriate.

No Phase 6 feature should be implemented merely because it appears on the backlog.
