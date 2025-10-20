-- Add section_title column to budget_chunks table
-- Run this in Supabase SQL Editor

ALTER TABLE budget_chunks
ADD COLUMN IF NOT EXISTS section_title TEXT;

-- Verify the column was added
SELECT column_name, data_type
FROM information_schema.columns
WHERE table_name = 'budget_chunks'
ORDER BY ordinal_position;
