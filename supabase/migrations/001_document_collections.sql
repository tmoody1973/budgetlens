-- Budget Explorer Database Schema
-- Supports document collections with multiple PDFs per budget

-- Enable pgvector extension for embeddings
CREATE EXTENSION IF NOT EXISTS vector;

-- ============================================================================
-- BUDGETS TABLE (Collections)
-- Each budget is a collection that can contain multiple documents
-- ============================================================================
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

-- Index for faster queries
CREATE INDEX idx_budgets_jurisdiction ON budgets(jurisdiction);
CREATE INDEX idx_budgets_year ON budgets(year);
CREATE INDEX idx_budgets_status ON budgets(status);

-- ============================================================================
-- BUDGET_DOCUMENTS TABLE (Individual PDFs within a collection)
-- ============================================================================
CREATE TABLE IF NOT EXISTS budget_documents (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  budget_id UUID NOT NULL REFERENCES budgets(id) ON DELETE CASCADE,
  file_name TEXT NOT NULL,
  file_url TEXT NOT NULL,
  file_size BIGINT,
  document_type TEXT CHECK (document_type IN ('primary', 'analysis', 'summary', 'amendment', 'report', 'other')) DEFAULT 'primary',
  source TEXT, -- e.g., "City of Milwaukee", "Wisconsin Policy Forum"
  page_count INTEGER,
  processing_status TEXT CHECK (processing_status IN ('pending', 'processing', 'completed', 'failed')) DEFAULT 'pending',
  processing_error TEXT,
  created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
  updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Indexes
CREATE INDEX idx_budget_documents_budget_id ON budget_documents(budget_id);
CREATE INDEX idx_budget_documents_type ON budget_documents(document_type);
CREATE INDEX idx_budget_documents_status ON budget_documents(processing_status);

-- ============================================================================
-- BUDGET_CHUNKS TABLE (Vector embeddings for RAG)
-- Updated to include document_id for source attribution
-- ============================================================================
CREATE TABLE IF NOT EXISTS budget_chunks (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  budget_id UUID NOT NULL REFERENCES budgets(id) ON DELETE CASCADE,
  document_id UUID NOT NULL REFERENCES budget_documents(id) ON DELETE CASCADE,
  content TEXT NOT NULL,
  embedding VECTOR(768), -- Gemini embeddings are 768 dimensions
  page_number INTEGER,
  chunk_index INTEGER,
  department TEXT,
  section_title TEXT,
  metadata JSONB,
  created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Indexes for vector search
CREATE INDEX idx_budget_chunks_budget_id ON budget_chunks(budget_id);
CREATE INDEX idx_budget_chunks_document_id ON budget_chunks(document_id);
CREATE INDEX idx_budget_chunks_embedding ON budget_chunks USING ivfflat (embedding vector_cosine_ops);

-- ============================================================================
-- VECTOR SEARCH FUNCTION
-- Updated to support multi-budget comparison
-- ============================================================================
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
  JOIN budget_documents bd ON bc.document_id = bd.id
  WHERE bc.budget_id = ANY(budget_ids)
    AND 1 - (bc.embedding <=> query_embedding) > match_threshold
  ORDER BY bc.embedding <=> query_embedding
  LIMIT match_count;
END;
$$;

-- ============================================================================
-- PODCASTS TABLE (Generated audio content)
-- ============================================================================
CREATE TABLE IF NOT EXISTS podcasts (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  budget_id UUID REFERENCES budgets(id) ON DELETE CASCADE,
  title TEXT NOT NULL,
  description TEXT,
  audio_url TEXT,
  transcript TEXT,
  duration_seconds INTEGER,
  chapters JSONB, -- Array of {title, timestamp}
  created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_podcasts_budget_id ON podcasts(budget_id);

-- ============================================================================
-- USER_PREFERENCES TABLE (User settings)
-- ============================================================================
CREATE TABLE IF NOT EXISTS user_preferences (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID, -- Will link to auth.users when auth is added
  user_type TEXT CHECK (user_type IN ('citizen', 'student', 'journalist')),
  preferences JSONB,
  created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
  updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- ============================================================================
-- ROW LEVEL SECURITY (RLS) POLICIES
-- For now, allow all operations (will tighten when auth is added)
-- ============================================================================

-- Enable RLS
ALTER TABLE budgets ENABLE ROW LEVEL SECURITY;
ALTER TABLE budget_documents ENABLE ROW LEVEL SECURITY;
ALTER TABLE budget_chunks ENABLE ROW LEVEL SECURITY;
ALTER TABLE podcasts ENABLE ROW LEVEL SECURITY;
ALTER TABLE user_preferences ENABLE ROW LEVEL SECURITY;

-- Public read access for budgets and chunks (for now)
CREATE POLICY "Public can read budgets" ON budgets FOR SELECT USING (true);
CREATE POLICY "Public can read budget_documents" ON budget_documents FOR SELECT USING (true);
CREATE POLICY "Public can read budget_chunks" ON budget_chunks FOR SELECT USING (true);
CREATE POLICY "Public can read podcasts" ON podcasts FOR SELECT USING (true);

-- Admin operations (will restrict later with auth)
CREATE POLICY "Admin can insert budgets" ON budgets FOR INSERT WITH CHECK (true);
CREATE POLICY "Admin can update budgets" ON budgets FOR UPDATE USING (true);
CREATE POLICY "Admin can delete budgets" ON budgets FOR DELETE USING (true);

CREATE POLICY "Admin can insert documents" ON budget_documents FOR INSERT WITH CHECK (true);
CREATE POLICY "Admin can update documents" ON budget_documents FOR UPDATE USING (true);
CREATE POLICY "Admin can delete documents" ON budget_documents FOR DELETE USING (true);

CREATE POLICY "Admin can insert chunks" ON budget_chunks FOR INSERT WITH CHECK (true);
CREATE POLICY "Admin can update chunks" ON budget_chunks FOR UPDATE USING (true);
CREATE POLICY "Admin can delete chunks" ON budget_chunks FOR DELETE USING (true);

CREATE POLICY "Admin can insert podcasts" ON podcasts FOR INSERT WITH CHECK (true);
CREATE POLICY "Admin can update podcasts" ON podcasts FOR UPDATE USING (true);
CREATE POLICY "Admin can delete podcasts" ON podcasts FOR DELETE USING (true);

-- ============================================================================
-- STORAGE BUCKETS
-- ============================================================================

-- Create storage bucket for budget PDFs
INSERT INTO storage.buckets (id, name, public)
VALUES ('budgets', 'budgets', true)
ON CONFLICT (id) DO NOTHING;

-- Storage policy for budget PDFs
CREATE POLICY "Public can read budget files"
  ON storage.objects FOR SELECT
  USING (bucket_id = 'budgets');

CREATE POLICY "Admin can upload budget files"
  ON storage.objects FOR INSERT
  WITH CHECK (bucket_id = 'budgets');

CREATE POLICY "Admin can update budget files"
  ON storage.objects FOR UPDATE
  USING (bucket_id = 'budgets');

CREATE POLICY "Admin can delete budget files"
  ON storage.objects FOR DELETE
  USING (bucket_id = 'budgets');

-- Create storage bucket for podcast audio
INSERT INTO storage.buckets (id, name, public)
VALUES ('podcasts', 'podcasts', true)
ON CONFLICT (id) DO NOTHING;

-- Storage policy for podcasts
CREATE POLICY "Public can read podcast files"
  ON storage.objects FOR SELECT
  USING (bucket_id = 'podcasts');

CREATE POLICY "Admin can upload podcast files"
  ON storage.objects FOR INSERT
  WITH CHECK (bucket_id = 'podcasts');

-- ============================================================================
-- UPDATED_AT TRIGGER
-- ============================================================================
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
  NEW.updated_at = NOW();
  RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER update_budgets_updated_at
  BEFORE UPDATE ON budgets
  FOR EACH ROW
  EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_budget_documents_updated_at
  BEFORE UPDATE ON budget_documents
  FOR EACH ROW
  EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_user_preferences_updated_at
  BEFORE UPDATE ON user_preferences
  FOR EACH ROW
  EXECUTE FUNCTION update_updated_at_column();
