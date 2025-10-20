-- Make all old columns in budgets table nullable
-- This allows the new schema to coexist with the old one

DO $$
BEGIN
  -- Make file_name nullable
  IF EXISTS (
    SELECT 1 FROM information_schema.columns
    WHERE table_name = 'budgets' AND column_name = 'file_name'
  ) THEN
    ALTER TABLE budgets ALTER COLUMN file_name DROP NOT NULL;
    ALTER TABLE budgets ALTER COLUMN file_name SET DEFAULT '';
    RAISE NOTICE 'Made file_name nullable';
  END IF;

  -- Make file_url nullable
  IF EXISTS (
    SELECT 1 FROM information_schema.columns
    WHERE table_name = 'budgets' AND column_name = 'file_url'
  ) THEN
    ALTER TABLE budgets ALTER COLUMN file_url DROP NOT NULL;
    ALTER TABLE budgets ALTER COLUMN file_url SET DEFAULT '';
    RAISE NOTICE 'Made file_url nullable';
  END IF;
END $$;
