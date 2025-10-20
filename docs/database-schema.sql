-- Budget Explorer Database Schema
-- Run this SQL in your Supabase SQL Editor

-- Enable pgvector extension for vector similarity search
CREATE EXTENSION IF NOT EXISTS vector;

-- =============================================
-- TABLES
-- =============================================

-- Budgets table to store metadata about uploaded budget documents
CREATE TABLE IF NOT EXISTS budgets (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  file_name TEXT NOT NULL,
  file_url TEXT NOT NULL,
  jurisdiction TEXT NOT NULL,
  year INT NOT NULL,
  budget_type TEXT NOT NULL CHECK (budget_type IN ('operating', 'capital', 'proposed', 'approved')),
  total_amount BIGINT,
  department_count INT,
  page_count INT,
  status TEXT DEFAULT 'pending' CHECK (status IN ('pending', 'processing', 'ready', 'error')),
  processing_mode TEXT CHECK (processing_mode IN ('form', 'table', 'high_quality', 'native_text')),
  error_message TEXT,
  created_at TIMESTAMPTZ DEFAULT now(),
  updated_at TIMESTAMPTZ DEFAULT now(),
  created_by UUID REFERENCES auth.users(id)
);

-- Budget chunks for RAG (Retrieval-Augmented Generation)
CREATE TABLE IF NOT EXISTS budget_chunks (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  budget_id UUID REFERENCES budgets(id) ON DELETE CASCADE,
  content TEXT NOT NULL,
  page_number INT,
  department TEXT,
  category TEXT,
  embedding VECTOR(768), -- Gemini text-embedding-004 dimension
  created_at TIMESTAMPTZ DEFAULT now()
);

-- Podcasts table for generated audio content
CREATE TABLE IF NOT EXISTS podcasts (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  budget_id UUID REFERENCES budgets(id),
  title TEXT NOT NULL,
  description TEXT,
  topic TEXT,
  duration INT, -- seconds
  audio_url TEXT NOT NULL,
  transcript TEXT,
  chapters JSONB, -- [{time: 0, title: "Introduction"}, ...]
  created_at TIMESTAMPTZ DEFAULT now(),
  created_by UUID REFERENCES auth.users(id)
);

-- User preferences for personalization
CREATE TABLE IF NOT EXISTS user_preferences (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID REFERENCES auth.users(id),
  user_type TEXT CHECK (user_type IN ('citizen', 'student', 'journalist')),
  preferences JSONB,
  created_at TIMESTAMPTZ DEFAULT now(),
  updated_at TIMESTAMPTZ DEFAULT now()
);

-- =============================================
-- INDEXES
-- =============================================

-- Index for vector similarity search using IVFFlat algorithm
CREATE INDEX IF NOT EXISTS budget_chunks_embedding_idx
ON budget_chunks
USING ivfflat (embedding vector_cosine_ops)
WITH (lists = 100);

-- Index for faster budget lookups
CREATE INDEX IF NOT EXISTS budgets_jurisdiction_year_idx
ON budgets(jurisdiction, year);

-- Index for budget status filtering
CREATE INDEX IF NOT EXISTS budgets_status_idx
ON budgets(status);

-- Index for budget chunks by budget_id
CREATE INDEX IF NOT EXISTS budget_chunks_budget_id_idx
ON budget_chunks(budget_id);

-- =============================================
-- FUNCTIONS
-- =============================================

-- Function for vector similarity search
CREATE OR REPLACE FUNCTION match_budget_chunks (
  query_embedding VECTOR(768),
  budget_id_param UUID,
  match_count INT DEFAULT 5,
  similarity_threshold FLOAT DEFAULT 0.0
)
RETURNS TABLE (
  id UUID,
  content TEXT,
  page_number INT,
  department TEXT,
  category TEXT,
  similarity FLOAT
)
LANGUAGE plpgsql
AS $$
BEGIN
  RETURN QUERY
  SELECT
    bc.id,
    bc.content,
    bc.page_number,
    bc.department,
    bc.category,
    1 - (bc.embedding <=> query_embedding) AS similarity
  FROM budget_chunks AS bc
  WHERE bc.budget_id = budget_id_param
    AND 1 - (bc.embedding <=> query_embedding) > similarity_threshold
  ORDER BY bc.embedding <=> query_embedding
  LIMIT match_count;
END;
$$;

-- Function to update updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = now();
    RETURN NEW;
END;
$$ language 'plpgsql';

-- =============================================
-- TRIGGERS
-- =============================================

-- Trigger for budgets table
CREATE TRIGGER update_budgets_updated_at
BEFORE UPDATE ON budgets
FOR EACH ROW
EXECUTE FUNCTION update_updated_at_column();

-- Trigger for user_preferences table
CREATE TRIGGER update_user_preferences_updated_at
BEFORE UPDATE ON user_preferences
FOR EACH ROW
EXECUTE FUNCTION update_updated_at_column();

-- =============================================
-- ROW LEVEL SECURITY (RLS) POLICIES
-- =============================================

-- Enable RLS on all tables
ALTER TABLE budgets ENABLE ROW LEVEL SECURITY;
ALTER TABLE budget_chunks ENABLE ROW LEVEL SECURITY;
ALTER TABLE podcasts ENABLE ROW LEVEL SECURITY;
ALTER TABLE user_preferences ENABLE ROW LEVEL SECURITY;

-- Budgets policies
-- Public can read all budgets that are ready
CREATE POLICY "Public can read ready budgets" ON budgets
FOR SELECT
USING (status = 'ready');

-- Only authenticated admins can insert budgets
CREATE POLICY "Admins can insert budgets" ON budgets
FOR INSERT
TO authenticated
WITH CHECK (
  auth.uid() = created_by
  AND EXISTS (
    SELECT 1 FROM auth.users
    WHERE id = auth.uid()
    AND raw_user_meta_data->>'role' = 'admin'
  )
);

-- Only admin who created budget can update it
CREATE POLICY "Admins can update their budgets" ON budgets
FOR UPDATE
TO authenticated
USING (
  auth.uid() = created_by
  AND EXISTS (
    SELECT 1 FROM auth.users
    WHERE id = auth.uid()
    AND raw_user_meta_data->>'role' = 'admin'
  )
);

-- Budget chunks policies
-- Public can read chunks for ready budgets
CREATE POLICY "Public can read chunks for ready budgets" ON budget_chunks
FOR SELECT
USING (
  EXISTS (
    SELECT 1 FROM budgets
    WHERE budgets.id = budget_chunks.budget_id
    AND budgets.status = 'ready'
  )
);

-- Service role can insert/update chunks (for backend processing)
CREATE POLICY "Service role can manage chunks" ON budget_chunks
FOR ALL
TO service_role
USING (true);

-- Podcasts policies
-- Public can read all podcasts
CREATE POLICY "Public can read podcasts" ON podcasts
FOR SELECT
USING (true);

-- Authenticated users can create podcasts
CREATE POLICY "Authenticated users can create podcasts" ON podcasts
FOR INSERT
TO authenticated
WITH CHECK (auth.uid() = created_by);

-- User preferences policies
-- Users can only read/update their own preferences
CREATE POLICY "Users can read own preferences" ON user_preferences
FOR SELECT
TO authenticated
USING (auth.uid() = user_id);

CREATE POLICY "Users can insert own preferences" ON user_preferences
FOR INSERT
TO authenticated
WITH CHECK (auth.uid() = user_id);

CREATE POLICY "Users can update own preferences" ON user_preferences
FOR UPDATE
TO authenticated
USING (auth.uid() = user_id);

-- =============================================
-- STORAGE BUCKETS
-- =============================================

-- Note: Run this in the Supabase dashboard under Storage
-- 1. Create a bucket named 'budgets'
-- 2. Make it public (or configure appropriate policies)
-- 3. Set max file size to 50MB

-- Storage policy for budgets bucket (run this in SQL editor)
-- INSERT INTO storage.buckets (id, name, public)
-- VALUES ('budgets', 'budgets', true);

-- Allow public read access to budget files
-- CREATE POLICY "Public can read budget files" ON storage.objects
-- FOR SELECT
-- USING (bucket_id = 'budgets');

-- Allow authenticated admins to upload
-- CREATE POLICY "Admins can upload budget files" ON storage.objects
-- FOR INSERT
-- TO authenticated
-- WITH CHECK (
--   bucket_id = 'budgets'
--   AND EXISTS (
--     SELECT 1 FROM auth.users
--     WHERE id = auth.uid()
--     AND raw_user_meta_data->>'role' = 'admin'
--   )
-- );

-- =============================================
-- SAMPLE DATA (Optional - for testing)
-- =============================================

-- Insert a sample budget for testing
-- INSERT INTO budgets (file_name, file_url, jurisdiction, year, budget_type, total_amount, status)
-- VALUES (
--   'milwaukee_2026_operating.pdf',
--   'https://your-supabase-url.supabase.co/storage/v1/object/public/budgets/milwaukee_2026_operating.pdf',
--   'Milwaukee County',
--   2026,
--   'operating',
--   1200000000,
--   'ready'
-- );

-- =============================================
-- VERIFICATION QUERIES
-- =============================================

-- Check if pgvector is enabled
-- SELECT * FROM pg_extension WHERE extname = 'vector';

-- List all tables
-- SELECT tablename FROM pg_tables WHERE schemaname = 'public';

-- Check RLS policies
-- SELECT schemaname, tablename, policyname, permissive, roles, cmd, qual
-- FROM pg_policies WHERE schemaname = 'public';
