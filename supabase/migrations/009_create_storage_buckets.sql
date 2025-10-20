-- Create storage buckets for file uploads

-- Create budgets bucket for PDF uploads
INSERT INTO storage.buckets (id, name, public)
VALUES ('budgets', 'budgets', true)
ON CONFLICT (id) DO NOTHING;

-- Create podcasts bucket for audio files
INSERT INTO storage.buckets (id, name, public)
VALUES ('podcasts', 'podcasts', true)
ON CONFLICT (id) DO NOTHING;

-- Enable RLS on storage.objects
ALTER TABLE storage.objects ENABLE ROW LEVEL SECURITY;

-- Drop existing policies to avoid conflicts
DROP POLICY IF EXISTS "Allow all operations on budgets bucket" ON storage.objects;
DROP POLICY IF EXISTS "Allow all operations on podcasts bucket" ON storage.objects;
DROP POLICY IF EXISTS "Public can read budget files" ON storage.objects;
DROP POLICY IF EXISTS "Admin can upload budget files" ON storage.objects;
DROP POLICY IF EXISTS "Admin can update budget files" ON storage.objects;
DROP POLICY IF EXISTS "Admin can delete budget files" ON storage.objects;
DROP POLICY IF EXISTS "Public can read podcast files" ON storage.objects;
DROP POLICY IF EXISTS "Admin can upload podcast files" ON storage.objects;

-- Create permissive policies for development
CREATE POLICY "Allow all operations on budgets bucket"
  ON storage.objects
  FOR ALL
  USING (bucket_id = 'budgets')
  WITH CHECK (bucket_id = 'budgets');

CREATE POLICY "Allow all operations on podcasts bucket"
  ON storage.objects
  FOR ALL
  USING (bucket_id = 'podcasts')
  WITH CHECK (bucket_id = 'podcasts');
