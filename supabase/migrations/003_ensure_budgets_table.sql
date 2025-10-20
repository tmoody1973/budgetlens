-- Ensure budgets table exists with all required columns

CREATE TABLE IF NOT EXISTS budgets (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  name TEXT NOT NULL,
  jurisdiction TEXT NOT NULL,
  jurisdiction_type TEXT CHECK (jurisdiction_type IN ('city', 'county', 'state', 'federal')),
  year INTEGER NOT NULL,
  budget_type TEXT CHECK (budget_type IN ('operating', 'capital', 'combined')),
  total_amount NUMERIC,
  status TEXT CHECK (status IN ('processing', 'ready', 'failed')) DEFAULT 'processing',
  created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
  updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Add missing columns if they don't exist
DO $$
BEGIN
  -- Ensure name column exists
  IF NOT EXISTS (
    SELECT 1 FROM information_schema.columns
    WHERE table_name = 'budgets' AND column_name = 'name'
  ) THEN
    ALTER TABLE budgets ADD COLUMN name TEXT;
  END IF;

  -- Ensure jurisdiction_type exists
  IF NOT EXISTS (
    SELECT 1 FROM information_schema.columns
    WHERE table_name = 'budgets' AND column_name = 'jurisdiction_type'
  ) THEN
    ALTER TABLE budgets ADD COLUMN jurisdiction_type TEXT CHECK (jurisdiction_type IN ('city', 'county', 'state', 'federal'));
  END IF;

  -- Ensure status exists
  IF NOT EXISTS (
    SELECT 1 FROM information_schema.columns
    WHERE table_name = 'budgets' AND column_name = 'status'
  ) THEN
    ALTER TABLE budgets ADD COLUMN status TEXT CHECK (status IN ('processing', 'ready', 'failed')) DEFAULT 'processing';
  END IF;
END $$;

-- Create indexes
CREATE INDEX IF NOT EXISTS idx_budgets_jurisdiction ON budgets(jurisdiction);
CREATE INDEX IF NOT EXISTS idx_budgets_year ON budgets(year);
CREATE INDEX IF NOT EXISTS idx_budgets_status ON budgets(status);

-- Enable RLS
ALTER TABLE budgets ENABLE ROW LEVEL SECURITY;

-- Drop existing policies if they exist
DROP POLICY IF EXISTS "Public can read budgets" ON budgets;
DROP POLICY IF EXISTS "Admin can insert budgets" ON budgets;
DROP POLICY IF EXISTS "Admin can update budgets" ON budgets;
DROP POLICY IF EXISTS "Admin can delete budgets" ON budgets;

-- Create RLS policies
CREATE POLICY "Public can read budgets" ON budgets FOR SELECT USING (true);
CREATE POLICY "Admin can insert budgets" ON budgets FOR INSERT WITH CHECK (true);
CREATE POLICY "Admin can update budgets" ON budgets FOR UPDATE USING (true);
CREATE POLICY "Admin can delete budgets" ON budgets FOR DELETE USING (true);

-- Create updated_at trigger function if it doesn't exist
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
  NEW.updated_at = NOW();
  RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Add trigger
DROP TRIGGER IF EXISTS update_budgets_updated_at ON budgets;
CREATE TRIGGER update_budgets_updated_at
  BEFORE UPDATE ON budgets
  FOR EACH ROW
  EXECUTE FUNCTION update_updated_at_column();
