-- Remove or make file_name column nullable in budgets table
-- The new schema uses 'name' instead of 'file_name'

-- Option 1: Make file_name nullable (safer - keeps old data)
ALTER TABLE budgets ALTER COLUMN file_name DROP NOT NULL;

-- Option 2: Drop file_name column entirely (if you don't need it)
-- Uncomment this if you want to remove the column:
-- ALTER TABLE budgets DROP COLUMN IF EXISTS file_name;

-- Ensure name column is NOT NULL
DO $$
BEGIN
  IF EXISTS (
    SELECT 1 FROM information_schema.columns
    WHERE table_name = 'budgets' AND column_name = 'name'
  ) THEN
    ALTER TABLE budgets ALTER COLUMN name SET NOT NULL;
  END IF;
END $$;
