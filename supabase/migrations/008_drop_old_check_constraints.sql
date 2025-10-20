-- Drop old check constraints that might conflict with new schema

-- Drop old budget_type check constraint
ALTER TABLE budgets DROP CONSTRAINT IF EXISTS budgets_budget_type_check;

-- Drop old jurisdiction_type check constraint (if it exists and conflicts)
ALTER TABLE budgets DROP CONSTRAINT IF EXISTS budgets_jurisdiction_type_check;

-- Drop old status check constraint (if it exists and conflicts)
ALTER TABLE budgets DROP CONSTRAINT IF EXISTS budgets_status_check;

-- Recreate them with the new values
ALTER TABLE budgets ADD CONSTRAINT budgets_budget_type_check
  CHECK (budget_type IN ('operating', 'capital', 'combined'));

ALTER TABLE budgets ADD CONSTRAINT budgets_jurisdiction_type_check
  CHECK (jurisdiction_type IN ('city', 'county', 'state', 'federal'));

ALTER TABLE budgets ADD CONSTRAINT budgets_status_check
  CHECK (status IN ('processing', 'ready', 'failed'));
