-- Fix RLS policies to allow anonymous admin operations
-- This is temporary for development - will be restricted with proper auth later

-- Drop all existing policies on budgets
DROP POLICY IF EXISTS "Public can read budgets" ON budgets;
DROP POLICY IF EXISTS "Admin can insert budgets" ON budgets;
DROP POLICY IF EXISTS "Admin can update budgets" ON budgets;
DROP POLICY IF EXISTS "Admin can delete budgets" ON budgets;
DROP POLICY IF EXISTS "Allow public read access" ON budgets;
DROP POLICY IF EXISTS "Allow public insert access" ON budgets;
DROP POLICY IF EXISTS "Allow public update access" ON budgets;
DROP POLICY IF EXISTS "Allow public delete access" ON budgets;

-- Create permissive policies for development
-- These allow all operations without authentication
CREATE POLICY "Allow all operations on budgets"
  ON budgets
  FOR ALL
  USING (true)
  WITH CHECK (true);

-- Same for budget_documents
DROP POLICY IF EXISTS "Public can read budget_documents" ON budget_documents;
DROP POLICY IF EXISTS "Admin can insert documents" ON budget_documents;
DROP POLICY IF EXISTS "Admin can update documents" ON budget_documents;
DROP POLICY IF EXISTS "Admin can delete documents" ON budget_documents;

CREATE POLICY "Allow all operations on budget_documents"
  ON budget_documents
  FOR ALL
  USING (true)
  WITH CHECK (true);

-- Same for budget_chunks
DROP POLICY IF EXISTS "Public can read budget_chunks" ON budget_chunks;
DROP POLICY IF EXISTS "Admin can insert chunks" ON budget_chunks;
DROP POLICY IF EXISTS "Admin can update chunks" ON budget_chunks;
DROP POLICY IF EXISTS "Admin can delete chunks" ON budget_chunks;

CREATE POLICY "Allow all operations on budget_chunks"
  ON budget_chunks
  FOR ALL
  USING (true)
  WITH CHECK (true);

-- Same for podcasts
DROP POLICY IF EXISTS "Public can read podcasts" ON podcasts;
DROP POLICY IF EXISTS "Admin can insert podcasts" ON podcasts;
DROP POLICY IF EXISTS "Admin can update podcasts" ON podcasts;
DROP POLICY IF EXISTS "Admin can delete podcasts" ON podcasts;

CREATE POLICY "Allow all operations on podcasts"
  ON podcasts
  FOR ALL
  USING (true)
  WITH CHECK (true);

-- Fix storage bucket policies
-- Note: Storage policies use a different syntax

-- Budgets bucket policies
DROP POLICY IF EXISTS "Public can read budget files" ON storage.objects;
DROP POLICY IF EXISTS "Admin can upload budget files" ON storage.objects;
DROP POLICY IF EXISTS "Admin can update budget files" ON storage.objects;
DROP POLICY IF EXISTS "Admin can delete budget files" ON storage.objects;
DROP POLICY IF EXISTS "Allow all operations on budgets bucket" ON storage.objects;

CREATE POLICY "Allow all operations on budgets bucket"
  ON storage.objects
  FOR ALL
  USING (bucket_id = 'budgets')
  WITH CHECK (bucket_id = 'budgets');

-- Podcasts bucket policies
DROP POLICY IF EXISTS "Public can read podcast files" ON storage.objects;
DROP POLICY IF EXISTS "Admin can upload podcast files" ON storage.objects;
DROP POLICY IF EXISTS "Allow all operations on podcasts bucket" ON storage.objects;

CREATE POLICY "Allow all operations on podcasts bucket"
  ON storage.objects
  FOR ALL
  USING (bucket_id = 'podcasts')
  WITH CHECK (bucket_id = 'podcasts');

-- Note: When you add authentication later, replace these permissive policies with:
-- USING (auth.uid() IS NOT NULL AND auth.jwt() ->> 'role' = 'admin')
