-- Migration to add document_id to existing budget_chunks table
-- Run this if you already have the budget_chunks table

-- First, create the budget_documents table if it doesn't exist
CREATE TABLE IF NOT EXISTS budget_documents (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  budget_id UUID NOT NULL REFERENCES budgets(id) ON DELETE CASCADE,
  file_name TEXT NOT NULL,
  file_url TEXT NOT NULL,
  file_size BIGINT,
  document_type TEXT CHECK (document_type IN ('primary', 'analysis', 'summary', 'amendment', 'report', 'other')) DEFAULT 'primary',
  source TEXT,
  page_count INTEGER,
  processing_status TEXT CHECK (processing_status IN ('pending', 'processing', 'completed', 'failed')) DEFAULT 'pending',
  processing_error TEXT,
  created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
  updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Add indexes for budget_documents if they don't exist
CREATE INDEX IF NOT EXISTS idx_budget_documents_budget_id ON budget_documents(budget_id);
CREATE INDEX IF NOT EXISTS idx_budget_documents_type ON budget_documents(document_type);
CREATE INDEX IF NOT EXISTS idx_budget_documents_status ON budget_documents(processing_status);

-- Add document_id column to budget_chunks if it doesn't exist
DO $$
BEGIN
  IF NOT EXISTS (
    SELECT 1 FROM information_schema.columns
    WHERE table_name = 'budget_chunks' AND column_name = 'document_id'
  ) THEN
    ALTER TABLE budget_chunks ADD COLUMN document_id UUID;
  END IF;
END $$;

-- Add foreign key constraint if it doesn't exist
DO $$
BEGIN
  IF NOT EXISTS (
    SELECT 1 FROM information_schema.table_constraints
    WHERE constraint_name = 'budget_chunks_document_id_fkey'
  ) THEN
    ALTER TABLE budget_chunks
    ADD CONSTRAINT budget_chunks_document_id_fkey
    FOREIGN KEY (document_id) REFERENCES budget_documents(id) ON DELETE CASCADE;
  END IF;
END $$;

-- Add index for document_id if it doesn't exist
CREATE INDEX IF NOT EXISTS idx_budget_chunks_document_id ON budget_chunks(document_id);

-- Update the budgets table to add missing columns if needed
DO $$
BEGIN
  -- Add name column if it doesn't exist (was file_name before)
  IF NOT EXISTS (
    SELECT 1 FROM information_schema.columns
    WHERE table_name = 'budgets' AND column_name = 'name'
  ) THEN
    ALTER TABLE budgets ADD COLUMN name TEXT;
  END IF;

  -- Add jurisdiction_type if it doesn't exist
  IF NOT EXISTS (
    SELECT 1 FROM information_schema.columns
    WHERE table_name = 'budgets' AND column_name = 'jurisdiction_type'
  ) THEN
    ALTER TABLE budgets ADD COLUMN jurisdiction_type TEXT CHECK (jurisdiction_type IN ('city', 'county', 'state', 'federal'));
  END IF;
END $$;

-- If name column was just added, copy from file_name
UPDATE budgets SET name = file_name WHERE name IS NULL AND file_name IS NOT NULL;

-- Drop the old match_budget_chunks function if it exists
DROP FUNCTION IF EXISTS match_budget_chunks(vector, uuid[], float, int);

-- Create the new match_budget_chunks function with document support
CREATE OR REPLACE FUNCTION match_budget_chunks(
  query_embedding VECTOR(768),
  budget_ids UUID[],
  match_threshold FLOAT DEFAULT 0.7,
  match_count INT DEFAULT 10
)
RETURNS TABLE (
  id UUID,
  budget_id UUID,
  document_id UUID,
  content TEXT,
  page_number INTEGER,
  section_title TEXT,
  department TEXT,
  similarity FLOAT,
  budget_name TEXT,
  document_type TEXT,
  document_source TEXT
)
LANGUAGE plpgsql
AS $$
BEGIN
  RETURN QUERY
  SELECT
    bc.id,
    bc.budget_id,
    bc.document_id,
    bc.content,
    bc.page_number,
    bc.section_title,
    bc.department,
    1 - (bc.embedding <=> query_embedding) AS similarity,
    b.name AS budget_name,
    bd.document_type,
    bd.source AS document_source
  FROM budget_chunks bc
  JOIN budgets b ON bc.budget_id = b.id
  LEFT JOIN budget_documents bd ON bc.document_id = bd.id
  WHERE bc.budget_id = ANY(budget_ids)
    AND bc.embedding IS NOT NULL
    AND 1 - (bc.embedding <=> query_embedding) > match_threshold
  ORDER BY bc.embedding <=> query_embedding
  LIMIT match_count;
END;
$$;

-- Enable RLS on budget_documents if not already enabled
ALTER TABLE budget_documents ENABLE ROW LEVEL SECURITY;

-- Add RLS policies for budget_documents if they don't exist
DO $$
BEGIN
  IF NOT EXISTS (
    SELECT 1 FROM pg_policies WHERE tablename = 'budget_documents' AND policyname = 'Public can read budget_documents'
  ) THEN
    CREATE POLICY "Public can read budget_documents" ON budget_documents FOR SELECT USING (true);
  END IF;

  IF NOT EXISTS (
    SELECT 1 FROM pg_policies WHERE tablename = 'budget_documents' AND policyname = 'Admin can insert documents'
  ) THEN
    CREATE POLICY "Admin can insert documents" ON budget_documents FOR INSERT WITH CHECK (true);
  END IF;

  IF NOT EXISTS (
    SELECT 1 FROM pg_policies WHERE tablename = 'budget_documents' AND policyname = 'Admin can update documents'
  ) THEN
    CREATE POLICY "Admin can update documents" ON budget_documents FOR UPDATE USING (true);
  END IF;

  IF NOT EXISTS (
    SELECT 1 FROM pg_policies WHERE tablename = 'budget_documents' AND policyname = 'Admin can delete documents'
  ) THEN
    CREATE POLICY "Admin can delete documents" ON budget_documents FOR DELETE USING (true);
  END IF;
END $$;

-- Add trigger for updated_at on budget_documents if it doesn't exist
DO $$
BEGIN
  IF NOT EXISTS (
    SELECT 1 FROM pg_trigger WHERE tgname = 'update_budget_documents_updated_at'
  ) THEN
    CREATE TRIGGER update_budget_documents_updated_at
      BEFORE UPDATE ON budget_documents
      FOR EACH ROW
      EXECUTE FUNCTION update_updated_at_column();
  END IF;
END $$;
