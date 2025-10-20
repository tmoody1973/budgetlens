-- Comprehensive fix for file_name column issue

-- First, check what columns exist
SELECT column_name, is_nullable, data_type
FROM information_schema.columns
WHERE table_name = 'budgets'
ORDER BY ordinal_position;

-- Make file_name nullable if it exists
DO $$
BEGIN
  IF EXISTS (
    SELECT 1 FROM information_schema.columns
    WHERE table_name = 'budgets' AND column_name = 'file_name'
  ) THEN
    EXECUTE 'ALTER TABLE budgets ALTER COLUMN file_name DROP NOT NULL';
    RAISE NOTICE 'Made file_name nullable';
  END IF;
END $$;

-- Alternative: Set default value for file_name
DO $$
BEGIN
  IF EXISTS (
    SELECT 1 FROM information_schema.columns
    WHERE table_name = 'budgets' AND column_name = 'file_name'
  ) THEN
    EXECUTE 'ALTER TABLE budgets ALTER COLUMN file_name SET DEFAULT ''''';
    RAISE NOTICE 'Set default value for file_name';
  END IF;
END $$;
